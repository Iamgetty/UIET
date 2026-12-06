import unittest

from uiet.continuity_mechanism_comparison import BinaryConstraint
from uiet.recovery_state_minimization import RecoveryStateComponent, StateKind
from uiet.recovery_invariance import audit_recovery_invariance


class RecoveryInvarianceTests(unittest.TestCase):
    def test_direct_recovery_is_invariant_to_order_rename_and_candidates(self):
        items = (
            RecoveryStateComponent("a", StateKind.DIRECT, data=b"target"),
            RecoveryStateComponent("b", StateKind.DIRECT, data=b"other"),
        )
        result = audit_recovery_invariance(target_payload=b"target", components=items)
        self.assertEqual(result.permutation_mode, "EXHAUSTIVE")
        self.assertEqual(result.permutations_evaluated, 2)
        self.assertTrue(result.ordering_invariant)
        self.assertTrue(result.identifier_renaming_invariant)
        self.assertTrue(result.irrelevant_candidate_invariant)
        self.assertTrue(result.duplicate_candidate_invariant)
        self.assertTrue(result.duplicate_candidate_tested)

    def test_fragment_reconstruction_is_order_invariant(self):
        items = (
            RecoveryStateComponent("left", StateKind.FRAGMENT, b"ab", "observer", "rep", 0, 4),
            RecoveryStateComponent("right", StateKind.FRAGMENT, b"cd", "observer", "rep", 2, 4),
        )
        result = audit_recovery_invariance(target_payload=b"abcd", components=items)
        self.assertTrue(result.ordering_invariant)
        self.assertTrue(result.identifier_renaming_invariant)
        self.assertTrue(result.duplicate_candidate_invariant)

    def test_duplicate_fragment_overlap_does_not_change_recovery(self):
        fragment = RecoveryStateComponent("f", StateKind.FRAGMENT, b"abc", "o", "r", 0, 3)
        result = audit_recovery_invariance(target_payload=b"abc", components=(fragment,))
        self.assertTrue(result.duplicate_candidate_invariant)

    def test_constraint_reconstruction_is_order_invariant(self):
        value = int.from_bytes(b"A", "little")
        equations = tuple(BinaryConstraint(1 << bit, (value >> bit) & 1)
                          for bit in range(8))
        item = RecoveryStateComponent("eq", StateKind.CONSTRAINTS,
                                      observer_id="observer", equations=equations)
        result = audit_recovery_invariance(target_payload=b"A", components=(item,))
        self.assertTrue(result.ordering_invariant)
        self.assertTrue(result.identifier_renaming_invariant)

    def test_conflicting_fragments_remain_unrecoverable_under_reordering(self):
        items = (
            RecoveryStateComponent("f1", StateKind.FRAGMENT, b"ab", "o", "r", 0, 3),
            RecoveryStateComponent("f2", StateKind.FRAGMENT, b"X", "o", "r", 1, 3),
        )
        result = audit_recovery_invariance(target_payload=b"abc", components=items)
        self.assertEqual(result.baseline_routes, ())
        self.assertTrue(result.ordering_invariant)

    def test_irrelevant_candidate_does_not_create_false_recovery(self):
        result = audit_recovery_invariance(
            target_payload=b"A",
            components=(RecoveryStateComponent("wrong", StateKind.DIRECT, data=b"B"),),
        )
        self.assertEqual(result.baseline_routes, ())
        self.assertEqual(result.irrelevant_candidate_routes, ())

    def test_empty_universe_has_no_duplicate_test(self):
        result = audit_recovery_invariance(target_payload=b"A", components=())
        self.assertFalse(result.duplicate_candidate_tested)
        self.assertTrue(result.duplicate_candidate_invariant)
        self.assertEqual(result.permutations_evaluated, 1)

    def test_more_than_seven_components_uses_documented_sample(self):
        items = tuple(RecoveryStateComponent(str(i), StateKind.DIRECT, data=bytes([i + 1]))
                      for i in range(8))
        result = audit_recovery_invariance(target_payload=b"\x01", components=items)
        self.assertEqual(result.permutation_mode, "DETERMINISTIC_SAMPLE")
        self.assertLessEqual(result.permutations_evaluated, 4)

    def test_invalid_target_rejected(self):
        with self.assertRaises(ValueError):
            audit_recovery_invariance(target_payload=b"", components=())

    def test_component_bound_is_inherited(self):
        items = tuple(RecoveryStateComponent(str(i), StateKind.DIRECT, data=b"x")
                      for i in range(17))
        with self.assertRaises(ValueError):
            audit_recovery_invariance(target_payload=b"A", components=items)


if __name__ == "__main__":
    unittest.main()
