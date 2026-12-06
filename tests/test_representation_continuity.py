import unittest

from uiet.representation_continuity import (
    ContinuityClass, RepresentationState, TransformationEvidence,
    assess_representation_transition,
)


class RepresentationContinuityTests(unittest.TestCase):
    def setUp(self):
        self.old = RepresentationState("r0", "0" * 64)
        self.new = RepresentationState("r1", "1" * 64)

    def evidence(self, **overrides):
        values = dict(
            evidence_ref="e1", predecessor_ref="r0", successor_ref="r1",
            mechanism_id="xor-chain-v1", inverse_verified=True,
            semantic_criterion_id=None, semantic_validation_passed=None,
            dependencies=("key", "nonce", "generation"), evidence_domain="lab-A",
            contradiction=False,
        )
        values.update(overrides)
        return TransformationEvidence(**values)

    def test_equal_digest_is_same_bytes_not_independent_existence(self):
        result = assess_representation_transition(
            self.old, RepresentationState("r1", self.old.sha256), None)
        self.assertEqual(result.classification, ContinuityClass.SAME_BYTES)
        self.assertTrue(result.byte_identical)
        self.assertFalse(result.reversible_lineage_verified)

    def test_changed_bytes_with_verified_inverse_is_reversible_lineage(self):
        result = assess_representation_transition(
            self.old, self.new, self.evidence())
        self.assertEqual(result.classification, ContinuityClass.REVERSIBLE_LINEAGE)
        self.assertEqual(result.dependencies, ("generation", "key", "nonce"))

    def test_reversible_lineage_can_also_have_semantic_validation(self):
        result = assess_representation_transition(self.old, self.new, self.evidence(
            semantic_criterion_id="meaning-test-v1",
            semantic_validation_passed=True))
        self.assertTrue(result.reversible_lineage_verified)
        self.assertTrue(result.semantic_correspondence_verified)

    def test_semantic_pass_without_inverse_is_not_exact_recovery(self):
        result = assess_representation_transition(self.old, self.new, self.evidence(
            mechanism_id=None, inverse_verified=False, dependencies=(),
            semantic_criterion_id="meaning-test-v1",
            semantic_validation_passed=True))
        self.assertEqual(result.classification, ContinuityClass.SEMANTIC_CORRESPONDENCE)
        self.assertFalse(result.reversible_lineage_verified)

    def test_assertion_alone_is_not_evidence_of_continuity(self):
        result = assess_representation_transition(self.old, self.new, self.evidence(
            mechanism_id=None, inverse_verified=False, dependencies=(),
            semantic_criterion_id=None, semantic_validation_passed=None))
        self.assertEqual(result.classification, ContinuityClass.ASSERTION_ONLY)

    def test_missing_evidence_is_indeterminate(self):
        result = assess_representation_transition(self.old, self.new, None)
        self.assertEqual(result.classification, ContinuityClass.INDETERMINATE)

    def test_inverse_without_mechanism_is_indeterminate(self):
        result = assess_representation_transition(self.old, self.new, self.evidence(
            mechanism_id=None))
        self.assertEqual(result.classification, ContinuityClass.INDETERMINATE)

    def test_inverse_without_declared_dependencies_is_indeterminate(self):
        result = assess_representation_transition(self.old, self.new, self.evidence(
            dependencies=()))
        self.assertEqual(result.classification, ContinuityClass.INDETERMINATE)

    def test_mechanism_without_verified_inverse_is_not_reversible(self):
        result = assess_representation_transition(self.old, self.new, self.evidence(
            inverse_verified=False))
        self.assertEqual(result.classification, ContinuityClass.INDETERMINATE)
        self.assertFalse(result.reversible_lineage_verified)

    def test_failed_semantic_validation_does_not_support_semantics(self):
        result = assess_representation_transition(self.old, self.new, self.evidence(
            mechanism_id=None, inverse_verified=False, dependencies=(),
            semantic_criterion_id="meaning-test-v1",
            semantic_validation_passed=False))
        self.assertEqual(result.classification, ContinuityClass.ASSERTION_ONLY)

    def test_contradiction_overrides_positive_claim(self):
        result = assess_representation_transition(self.old, self.new, self.evidence(
            contradiction=True))
        self.assertEqual(result.classification, ContinuityClass.CONTRADICTED)
        self.assertFalse(result.reversible_lineage_verified)

    def test_evidence_must_bind_exact_endpoints(self):
        with self.assertRaises(ValueError):
            assess_representation_transition(self.old, self.new,
                self.evidence(successor_ref="other"))

    def test_invalid_digest_rejected(self):
        with self.assertRaises(ValueError):
            assess_representation_transition(
                RepresentationState("r0", "not-a-digest"), self.new, None)

    def test_same_state_reference_rejected(self):
        with self.assertRaises(ValueError):
            assess_representation_transition(self.old,
                RepresentationState("r0", "1" * 64), None)

    def test_dependencies_are_normalized_and_deduplicated(self):
        result = assess_representation_transition(self.old, self.new, self.evidence(
            dependencies=(" key ", "key", "nonce")))
        self.assertEqual(result.dependencies, ("key", "nonce"))


if __name__ == "__main__":
    unittest.main()
