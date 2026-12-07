import unittest
from dataclasses import replace
from hashlib import sha256

from uiet.mechanism_diversity_audit import (
    DiversityStatus,
    MechanismEvidence,
    MechanismKind,
    ablate_each_mechanism,
    audit_mechanism_diversity,
    evidence_digest,
    make_mechanism_evidence,
)


class MechanismDiversityAuditTests(unittest.TestCase):
    def setUp(self):
        self.identity = b"identity-A"
        self.payload = b"changing-information-state"
        self.crypto = make_mechanism_evidence(
            evidence_id="crypto-1", mechanism=MechanismKind.CRYPTOGRAPHIC,
            identity=self.identity, payload=self.payload,
            dependency_ids=("signing-key", "signed-chain"),
        )
        self.relation = make_mechanism_evidence(
            evidence_id="relation-1", mechanism=MechanismKind.DISTRIBUTED_RELATIONAL,
            identity=self.identity, payload=self.payload,
            dependency_ids=("relation-ledger", "resolver"),
        )
        self.observation = make_mechanism_evidence(
            evidence_id="observation-1", mechanism=MechanismKind.INDEPENDENT_OBSERVATION,
            identity=self.identity, payload=self.payload,
            dependency_ids=("observer-capture", "independent-record"),
        )

    def test_three_disjoint_mechanisms_are_classified_as_independent(self):
        result = audit_mechanism_diversity((self.crypto, self.relation, self.observation))
        self.assertEqual(result.status, DiversityStatus.MULTI_MECHANISM_INDEPENDENT)
        self.assertEqual(len(result.mechanisms), 3)
        self.assertEqual(result.shared_dependencies, ())

    def test_two_disjoint_mechanisms_are_sufficient_for_multi_mechanism_status(self):
        result = audit_mechanism_diversity((self.crypto, self.relation))
        self.assertEqual(result.status, DiversityStatus.MULTI_MECHANISM_INDEPENDENT)

    def test_shared_dependency_marks_mechanisms_as_dependent(self):
        shared = make_mechanism_evidence(
            evidence_id="relation-shared", mechanism=MechanismKind.DISTRIBUTED_RELATIONAL,
            identity=self.identity, payload=self.payload,
            dependency_ids=("signing-key", "relation-ledger"),
        )
        result = audit_mechanism_diversity((self.crypto, shared))
        self.assertEqual(result.status, DiversityStatus.MULTI_MECHANISM_DEPENDENT)
        self.assertEqual(result.shared_dependencies, ("signing-key",))

    def test_same_mechanism_label_does_not_count_as_multiple_mechanisms(self):
        second = make_mechanism_evidence(
            evidence_id="crypto-2", mechanism=MechanismKind.CRYPTOGRAPHIC,
            identity=self.identity, payload=self.payload,
            dependency_ids=("other-key",),
        )
        result = audit_mechanism_diversity((self.crypto, second))
        self.assertEqual(result.status, DiversityStatus.INSUFFICIENT_MECHANISMS)

    def test_identity_conflict_is_detected(self):
        other = make_mechanism_evidence(
            evidence_id="other-identity", mechanism=MechanismKind.DISTRIBUTED_RELATIONAL,
            identity=b"identity-B", payload=self.payload,
            dependency_ids=("other",),
        )
        result = audit_mechanism_diversity((self.crypto, other))
        self.assertEqual(result.status, DiversityStatus.IDENTITY_CONFLICT)

    def test_payload_conflict_is_detected(self):
        other = make_mechanism_evidence(
            evidence_id="other-payload", mechanism=MechanismKind.DISTRIBUTED_RELATIONAL,
            identity=self.identity, payload=b"different-payload",
            dependency_ids=("other",),
        )
        result = audit_mechanism_diversity((self.crypto, other))
        self.assertEqual(result.status, DiversityStatus.PAYLOAD_CONFLICT)

    def test_empty_inventory_is_insufficient(self):
        result = audit_mechanism_diversity(())
        self.assertEqual(result.status, DiversityStatus.INSUFFICIENT_MECHANISMS)

    def test_non_evidence_entry_is_invalid(self):
        result = audit_mechanism_diversity((self.crypto, "not evidence"))
        self.assertEqual(result.status, DiversityStatus.INVALID_EVIDENCE)

    def test_duplicate_evidence_ids_are_invalid(self):
        duplicate = replace(self.relation, evidence_id=self.crypto.evidence_id)
        result = audit_mechanism_diversity((self.crypto, duplicate))
        self.assertEqual(result.status, DiversityStatus.INVALID_EVIDENCE)

    def test_tampered_evidence_digest_is_invalid(self):
        altered = replace(self.crypto, evidence_digest_sha256="0" * 64)
        result = audit_mechanism_diversity((altered, self.relation))
        self.assertEqual(result.status, DiversityStatus.INVALID_EVIDENCE)

    def test_malformed_identity_digest_is_invalid(self):
        altered = replace(self.crypto, identity_digest_sha256="bad")
        result = audit_mechanism_diversity((altered, self.relation))
        self.assertEqual(result.status, DiversityStatus.INVALID_EVIDENCE)

    def test_duplicate_dependency_ids_are_invalid(self):
        altered = replace(self.crypto, dependency_ids=("same", "same"))
        result = audit_mechanism_diversity((altered, self.relation))
        self.assertEqual(result.status, DiversityStatus.INVALID_EVIDENCE)

    def test_dependency_intersections_are_pairwise_reported(self):
        a = make_mechanism_evidence(
            evidence_id="a", mechanism=MechanismKind.CRYPTOGRAPHIC,
            identity=self.identity, payload=self.payload, dependency_ids=("x", "y"),
        )
        b = make_mechanism_evidence(
            evidence_id="b", mechanism=MechanismKind.DISTRIBUTED_RELATIONAL,
            identity=self.identity, payload=self.payload, dependency_ids=("x", "z"),
        )
        c = make_mechanism_evidence(
            evidence_id="c", mechanism=MechanismKind.INDEPENDENT_OBSERVATION,
            identity=self.identity, payload=self.payload, dependency_ids=("y", "z"),
        )
        result = audit_mechanism_diversity((a, b, c))
        self.assertEqual(result.shared_dependencies, ("x", "y", "z"))
        self.assertEqual(len(result.dependency_intersections), 3)

    def test_ablation_reports_loss_of_multi_mechanism_independence(self):
        baseline = (self.crypto, self.relation, self.observation)
        result = ablate_each_mechanism(baseline)
        self.assertEqual(len(result), 3)
        self.assertTrue(all(item.lost_multi_mechanism_independence for item in result))

    def test_ablation_can_preserve_independence_when_redundant_evidence_remains(self):
        duplicate_class = make_mechanism_evidence(
            evidence_id="crypto-extra", mechanism=MechanismKind.CRYPTOGRAPHIC,
            identity=self.identity, payload=self.payload,
            dependency_ids=("alternate-key", "alternate-chain"),
        )
        result = ablate_each_mechanism((self.crypto, duplicate_class, self.relation))
        crypto_ablation = next(item for item in result if item.removed_evidence_id == "crypto-1")
        self.assertFalse(crypto_ablation.lost_multi_mechanism_independence)
        self.assertEqual(crypto_ablation.remaining_status, DiversityStatus.MULTI_MECHANISM_INDEPENDENT)

    def test_factory_requires_nonempty_identity(self):
        with self.assertRaises(ValueError):
            make_mechanism_evidence(
                evidence_id="x", mechanism=MechanismKind.CRYPTOGRAPHIC,
                identity=b"", payload=self.payload, dependency_ids=(),
            )

    def test_factory_requires_nonempty_payload(self):
        with self.assertRaises(ValueError):
            make_mechanism_evidence(
                evidence_id="x", mechanism=MechanismKind.CRYPTOGRAPHIC,
                identity=self.identity, payload=b"", dependency_ids=(),
            )

    def test_digest_binds_mechanism_and_dependencies(self):
        original = evidence_digest(
            evidence_id="x", mechanism=MechanismKind.CRYPTOGRAPHIC,
            identity_digest_sha256=sha256(self.identity).hexdigest(),
            payload_digest_sha256=sha256(self.payload).hexdigest(),
            dependency_ids=("a", "b"),
        )
        changed = evidence_digest(
            evidence_id="x", mechanism=MechanismKind.DISTRIBUTED_RELATIONAL,
            identity_digest_sha256=sha256(self.identity).hexdigest(),
            payload_digest_sha256=sha256(self.payload).hexdigest(),
            dependency_ids=("a", "b"),
        )
        self.assertNotEqual(original, changed)

    def test_dependencies_are_disclosed_as_declared_not_proven(self):
        result = audit_mechanism_diversity((self.crypto, self.relation))
        self.assertTrue(any("caller-declared" in item for item in result.limitations))
        self.assertTrue(any("hidden common dependencies" in item for item in result.limitations))

    def test_missing_mechanisms_are_reported(self):
        result = audit_mechanism_diversity((self.crypto, self.relation))
        self.assertEqual(result.missing_mechanisms, (MechanismKind.INDEPENDENT_OBSERVATION,))


if __name__ == "__main__":
    unittest.main()
