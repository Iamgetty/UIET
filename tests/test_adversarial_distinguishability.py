import unittest

from uiet.adversarial_distinguishability import (
    AssignedValue, DistinguishabilityClass, ReadoutValue,
    TrialAssignment, TrialReadout, WorldSnapshot, assess_paired_worlds,
)


class AdversarialDistinguishabilityTests(unittest.TestCase):
    def world(self, ref, assignments, readouts, state=b"same-state", **overrides):
        values = dict(
            world_ref=ref,
            assignments=tuple(TrialAssignment(token, value) for token, value in assignments),
            readouts=tuple(TrialReadout(token, value) for token, value in readouts),
            observable_state=state,
            dependency_refs=("relation-graph",),
            dependency_inventory_complete=True,
            leakage_audit_passed=True,
            audit_evidence_ref=f"audit-{ref}",
            assignment_controller_ref="controller",
            system_operator_ref="operator",
            independent_reviewer_ref="reviewer",
        )
        values.update(overrides)
        return WorldSnapshot(**values)

    def paired(self, first_assignments, second_assignments,
               first_readouts, second_readouts, **kwargs):
        return assess_paired_worlds(
            self.world("world-A", first_assignments, first_readouts, **kwargs),
            self.world("world-B", second_assignments, second_readouts, **kwargs),
        )

    def test_same_state_same_readout_cannot_distinguish_swapped_assignment(self):
        result = self.paired(
            [("opaque-1", AssignedValue.BLUE), ("opaque-2", AssignedValue.RED)],
            [("opaque-1", AssignedValue.RED), ("opaque-2", AssignedValue.BLUE)],
            [("opaque-1", ReadoutValue.BLUE), ("opaque-2", ReadoutValue.RED)],
            [("opaque-1", ReadoutValue.BLUE), ("opaque-2", ReadoutValue.RED)],
        )
        self.assertEqual(result.classification, DistinguishabilityClass.SAME_STATE_SAME_READOUT)
        self.assertEqual(result.first_world_correct, 2)
        self.assertEqual(result.second_world_correct, 0)
        self.assertFalse(result.supports_independent_correspondence)

    def test_different_observable_state_is_an_information_difference(self):
        first = self.world(
            "A", [("opaque", AssignedValue.BLUE)], [("opaque", ReadoutValue.BLUE)],
            state=b"state-blue")
        second = self.world(
            "B", [("opaque", AssignedValue.RED)], [("opaque", ReadoutValue.RED)],
            state=b"state-red")
        result = assess_paired_worlds(first, second)
        self.assertEqual(result.classification,
                         DistinguishabilityClass.DISTINGUISHABLE_BY_DECLARED_STATE)
        self.assertFalse(result.supports_independent_correspondence)

    def test_same_state_different_readout_is_unaccounted_variation(self):
        result = self.paired(
            [("opaque", AssignedValue.BLUE)],
            [("opaque", AssignedValue.RED)],
            [("opaque", ReadoutValue.BLUE)],
            [("opaque", ReadoutValue.RED)],
        )
        self.assertEqual(result.classification,
                         DistinguishabilityClass.SAME_STATE_DIFFERENT_READOUT)
        self.assertEqual(result.first_world_correct, 1)
        self.assertEqual(result.second_world_correct, 1)
        self.assertFalse(result.supports_independent_correspondence)

    def test_incomplete_dependency_inventory_blocks_interpretation(self):
        result = self.paired(
            [("opaque", AssignedValue.BLUE)], [("opaque", AssignedValue.RED)],
            [("opaque", ReadoutValue.BLUE)], [("opaque", ReadoutValue.RED)],
            dependency_inventory_complete=False)
        self.assertEqual(result.classification, DistinguishabilityClass.INELIGIBLE_AUDIT)

    def test_failed_leakage_audit_blocks_interpretation(self):
        result = self.paired(
            [("opaque", AssignedValue.BLUE)], [("opaque", AssignedValue.RED)],
            [("opaque", ReadoutValue.BLUE)], [("opaque", ReadoutValue.RED)],
            leakage_audit_passed=False)
        self.assertEqual(result.classification, DistinguishabilityClass.INELIGIBLE_AUDIT)

    def test_abstention_is_incorrect_not_excluded(self):
        result = self.paired(
            [("opaque", AssignedValue.BLUE)], [("opaque", AssignedValue.RED)],
            [("opaque", ReadoutValue.ABSTAIN)], [("opaque", ReadoutValue.ABSTAIN)])
        self.assertEqual(result.first_world_correct, 0)
        self.assertEqual(result.second_world_correct, 0)
        self.assertEqual(result.trial_count, 1)

    def test_dependency_union_is_reported(self):
        first = self.world(
            "A", [("opaque", AssignedValue.BLUE)], [("opaque", ReadoutValue.BLUE)],
            dependency_refs=("relation", "key"))
        second = self.world(
            "B", [("opaque", AssignedValue.RED)], [("opaque", ReadoutValue.RED)],
            dependency_refs=("resolver", "relation"))
        result = assess_paired_worlds(first, second)
        self.assertEqual(result.dependencies, ("key", "relation", "resolver"))

    def test_assignment_order_does_not_change_comparison(self):
        result = self.paired(
            [("a", AssignedValue.BLUE), ("b", AssignedValue.RED)],
            [("b", AssignedValue.BLUE), ("a", AssignedValue.RED)],
            [("a", ReadoutValue.BLUE), ("b", ReadoutValue.RED)],
            [("b", ReadoutValue.BLUE), ("a", ReadoutValue.RED)])
        self.assertEqual(result.classification, DistinguishabilityClass.SAME_STATE_SAME_READOUT)
        self.assertEqual(result.differing_assignment_tokens, ("a", "b"))

    def test_identical_assignment_worlds_rejected(self):
        first = self.world("A", [("opaque", AssignedValue.BLUE)],
                           [("opaque", ReadoutValue.BLUE)])
        second = self.world("B", [("opaque", AssignedValue.BLUE)],
                            [("opaque", ReadoutValue.BLUE)])
        with self.assertRaises(ValueError):
            assess_paired_worlds(first, second)

    def test_different_token_sets_rejected(self):
        first = self.world("A", [("opaque-A", AssignedValue.BLUE)],
                           [("opaque-A", ReadoutValue.BLUE)])
        second = self.world("B", [("opaque-B", AssignedValue.RED)],
                            [("opaque-B", ReadoutValue.RED)])
        with self.assertRaises(ValueError):
            assess_paired_worlds(first, second)

    def test_duplicate_assignment_tokens_rejected(self):
        first = self.world("A", [("x", AssignedValue.BLUE), ("x", AssignedValue.RED)],
                           [("x", ReadoutValue.BLUE)])
        second = self.world("B", [("x", AssignedValue.RED)],
                            [("x", ReadoutValue.RED)])
        with self.assertRaises(ValueError):
            assess_paired_worlds(first, second)

    def test_missing_readout_rejected(self):
        first = self.world("A", [("x", AssignedValue.BLUE)],
                           [("other", ReadoutValue.BLUE)])
        second = self.world("B", [("x", AssignedValue.RED)],
                            [("x", ReadoutValue.RED)])
        with self.assertRaises(ValueError):
            assess_paired_worlds(first, second)

    def test_role_separation_required(self):
        first = self.world("A", [("x", AssignedValue.BLUE)],
                           [("x", ReadoutValue.BLUE)],
                           independent_reviewer_ref="operator")
        second = self.world("B", [("x", AssignedValue.RED)],
                            [("x", ReadoutValue.RED)])
        with self.assertRaises(ValueError):
            assess_paired_worlds(first, second)

    def test_empty_observable_state_is_valid_but_not_distinctive(self):
        result = self.paired(
            [("x", AssignedValue.BLUE)], [("x", AssignedValue.RED)],
            [("x", ReadoutValue.BLUE)], [("x", ReadoutValue.BLUE)],
            state=b"")
        self.assertEqual(result.classification, DistinguishabilityClass.SAME_STATE_SAME_READOUT)

    def test_world_references_must_differ(self):
        first = self.world("same", [("x", AssignedValue.BLUE)],
                           [("x", ReadoutValue.BLUE)])
        second = self.world("same", [("x", AssignedValue.RED)],
                            [("x", ReadoutValue.RED)])
        with self.assertRaises(ValueError):
            assess_paired_worlds(first, second)

    def test_audit_evidence_reference_required(self):
        first = self.world("A", [("x", AssignedValue.BLUE)],
                           [("x", ReadoutValue.BLUE)], audit_evidence_ref="")
        second = self.world("B", [("x", AssignedValue.RED)],
                            [("x", ReadoutValue.RED)])
        with self.assertRaises(ValueError):
            assess_paired_worlds(first, second)

    def test_duplicate_dependency_references_rejected(self):
        first = self.world("A", [("x", AssignedValue.BLUE)],
                           [("x", ReadoutValue.BLUE)],
                           dependency_refs=("relation", "relation"))
        second = self.world("B", [("x", AssignedValue.RED)],
                            [("x", ReadoutValue.RED)])
        with self.assertRaises(ValueError):
            assess_paired_worlds(first, second)

    def test_no_result_class_claims_independent_correspondence(self):
        for state_a, state_b, output_a, output_b in (
            (b"same", b"same", ReadoutValue.BLUE, ReadoutValue.BLUE),
            (b"a", b"b", ReadoutValue.BLUE, ReadoutValue.RED),
            (b"same", b"same", ReadoutValue.BLUE, ReadoutValue.RED),
        ):
            result = assess_paired_worlds(
                self.world("A", [("x", AssignedValue.BLUE)],
                           [("x", output_a)], state=state_a),
                self.world("B", [("x", AssignedValue.RED)],
                           [("x", output_b)], state=state_b))
            self.assertFalse(result.supports_independent_correspondence)


if __name__ == "__main__":
    unittest.main()
