import hashlib
import unittest

from uiet.transparency_gossip import TransparencyLog, WitnessAuthenticator
from uiet.witness_governance import (
    WitnessDiversityPolicy, WitnessQuorumStatus, WitnessTrustRecord,
    assess_witness_quorum,
)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


class WitnessGovernanceTests(unittest.TestCase):
    def setUp(self):
        self.authenticators = {
            name: WitnessAuthenticator(
                witness_id=name,
                secret=(name + "-secret-material-long-enough-for-hmac").encode(),
            )
            for name in ("a", "b", "c", "d")
        }
        self.log = TransparencyLog("governance-log").append(digest("first"))
        self.witnessed = self.log.witnessed(tuple(self.authenticators.values()))
        self.records = [
            WitnessTrustRecord(
                witness_id=name,
                administrator_domain=f"admin-{name}",
                key_custody_domain=f"custody-{name}",
                infrastructure_domain=f"infra-{name}",
                key_fingerprint=digest("fingerprint-" + name),
            )
            for name in self.authenticators
        ]
        self.policy = WitnessDiversityPolicy(3, 3, 3, 3)

    def assess(self, **kwargs):
        return assess_witness_quorum(
            self.witnessed,
            authenticators=self.authenticators,
            trust_records=self.records,
            policy=self.policy,
            **kwargs,
        )

    def test_quorum_requires_distinct_declared_control_domains(self):
        result = self.assess()
        self.assertEqual(result.status, WitnessQuorumStatus.ACCEPTED_INDEPENDENT_QUORUM)
        self.assertEqual(result.administrative_domain_count, 4)
        self.assertEqual(result.key_custody_domain_count, 4)
        self.assertEqual(result.infrastructure_domain_count, 4)

    def test_three_witness_ids_under_one_administrator_do_not_qualify(self):
        records = [
            WitnessTrustRecord(r.witness_id, "one-admin", r.key_custody_domain,
                               r.infrastructure_domain, r.key_fingerprint)
            for r in self.records
        ]
        result = assess_witness_quorum(
            self.witnessed, authenticators=self.authenticators,
            trust_records=records, policy=self.policy,
        )
        self.assertEqual(result.status, WitnessQuorumStatus.INSUFFICIENT_ADMINISTRATIVE_DIVERSITY)

    def test_shared_key_fingerprint_collapses_key_diversity(self):
        records = [
            WitnessTrustRecord(r.witness_id, r.administrator_domain,
                               r.key_custody_domain, r.infrastructure_domain,
                               "shared-key-fingerprint")
            for r in self.records
        ]
        result = assess_witness_quorum(
            self.witnessed, authenticators=self.authenticators,
            trust_records=records, policy=self.policy,
        )
        self.assertEqual(result.status, WitnessQuorumStatus.INSUFFICIENT_KEY_CUSTODY_DIVERSITY)
        self.assertEqual(result.key_custody_domain_count, 1)

    def test_shared_infrastructure_blocks_declared_independence(self):
        records = [
            WitnessTrustRecord(r.witness_id, r.administrator_domain,
                               r.key_custody_domain, "same-cloud-account",
                               r.key_fingerprint)
            for r in self.records
        ]
        result = assess_witness_quorum(
            self.witnessed, authenticators=self.authenticators,
            trust_records=records, policy=self.policy,
        )
        self.assertEqual(result.status, WitnessQuorumStatus.INSUFFICIENT_INFRASTRUCTURE_DIVERSITY)

    def test_compromised_administrator_domain_is_removed_from_quorum(self):
        result = self.assess(compromised_administrator_domains=frozenset({"admin-a", "admin-b"}))
        self.assertEqual(result.status, WitnessQuorumStatus.INSUFFICIENT_SIGNATURE_QUORUM)
        self.assertEqual(len(result.eligible_witness_ids), 2)

    def test_compromise_of_one_domain_preserves_quorum_if_thresholds_remain(self):
        result = self.assess(compromised_infrastructure_domains=frozenset({"infra-a"}))
        self.assertEqual(result.status, WitnessQuorumStatus.ACCEPTED_INDEPENDENT_QUORUM)
        self.assertEqual(len(result.eligible_witness_ids), 3)

    def test_revoked_witness_is_not_counted(self):
        records = list(self.records)
        first = records[0]
        records[0] = WitnessTrustRecord(
            first.witness_id, first.administrator_domain, first.key_custody_domain,
            first.infrastructure_domain, first.key_fingerprint, revoked=True,
        )
        result = assess_witness_quorum(
            self.witnessed, authenticators=self.authenticators,
            trust_records=records, policy=self.policy,
        )
        self.assertEqual(result.status, WitnessQuorumStatus.ACCEPTED_INDEPENDENT_QUORUM)
        self.assertNotIn("a", result.valid_witness_ids)

    def test_tampered_signature_does_not_count(self):
        from dataclasses import replace
        signatures = list(self.witnessed.signatures)
        signatures[0] = replace(signatures[0], signature_hex="0" * 64)
        witnessed = replace(self.witnessed, signatures=tuple(signatures))
        result = assess_witness_quorum(
            witnessed, authenticators=self.authenticators,
            trust_records=self.records, policy=self.policy,
        )
        self.assertEqual(result.status, WitnessQuorumStatus.ACCEPTED_INDEPENDENT_QUORUM)
        self.assertNotIn("a", result.valid_witness_ids)

    def test_duplicate_signatures_do_not_inflate_quorum(self):
        from dataclasses import replace
        witnessed = replace(self.witnessed, signatures=(self.witnessed.signatures[0],) * 4)
        result = assess_witness_quorum(
            witnessed, authenticators=self.authenticators,
            trust_records=self.records, policy=self.policy,
        )
        self.assertEqual(result.status, WitnessQuorumStatus.INSUFFICIENT_SIGNATURE_QUORUM)

    def test_invalid_zero_threshold_is_rejected(self):
        policy = WitnessDiversityPolicy(0, 1, 1, 1)
        result = assess_witness_quorum(
            self.witnessed, authenticators=self.authenticators,
            trust_records=self.records, policy=policy,
        )
        self.assertEqual(result.status, WitnessQuorumStatus.INVALID_POLICY)

    def test_accepted_result_does_not_claim_actual_independence(self):
        result = self.assess()
        self.assertTrue(result.declared_independence_only)
        self.assertFalse(result.cryptographic_independence_established)
        self.assertFalse(result.organizational_independence_established)
        self.assertFalse(result.storage_independent_existence_established)

    def test_duplicate_witness_trust_record_is_not_accepted_as_extra_identity(self):
        result = assess_witness_quorum(
            self.witnessed, authenticators=self.authenticators,
            trust_records=self.records + [self.records[0]], policy=self.policy,
        )
        self.assertEqual(result.status, WitnessQuorumStatus.ACCEPTED_INDEPENDENT_QUORUM)
        self.assertEqual(len(result.valid_witness_ids), 4)


if __name__ == "__main__":
    unittest.main()
