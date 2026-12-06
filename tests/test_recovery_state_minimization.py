import unittest

from uiet.continuity_mechanism_comparison import BinaryConstraint
from uiet.recovery_state_minimization import (
    MinimumRecoveryRoute, RecoveryStateComponent, StateKind,
    find_minimum_recovery_state,
)


def _equations(observer: str, payload: bytes):
    value = int.from_bytes(payload, "little")
    return RecoveryStateComponent(
        component_id=f"eq-{observer}", kind=StateKind.CONSTRAINTS,
        observer_id=observer,
        equations=tuple(BinaryConstraint(1 << bit, (value >> bit) & 1)
                        for bit in range(len(payload) * 8)),
    )


class RecoveryStateMinimizationTests(unittest.TestCase):
    def test_direct_representation_is_minimum_when_cheapest(self):
        result = find_minimum_recovery_state(
            target_payload=b"A",
            components=(
                RecoveryStateComponent("direct", StateKind.DIRECT, data=b"A"),
                RecoveryStateComponent("noise", StateKind.DIRECT, data=b"unrelated"),
            ),
        )
        self.assertEqual(result.minimum.component_ids, ("direct",))
        self.assertEqual(result.minimum.routes, (MinimumRecoveryRoute.DIRECT,))

    def test_fragments_require_complete_coverage(self):
        result = find_minimum_recovery_state(
            target_payload=b"BLUE",
            components=(
                RecoveryStateComponent("left", StateKind.FRAGMENT, b"BL", "o1", "r1", 0, 4),
                RecoveryStateComponent("right", StateKind.FRAGMENT, b"UE", "o2", "r1", 2, 4),
            ),
        )
        self.assertEqual(result.minimum.component_ids, ("left", "right"))
        self.assertIn(MinimumRecoveryRoute.FRAGMENTED, result.minimum.routes)

    def test_incomplete_fragments_do_not_recover(self):
        result = find_minimum_recovery_state(
            target_payload=b"BLUE",
            components=(RecoveryStateComponent("left", StateKind.FRAGMENT, b"BL", "o1", "r1", 0, 4),),
        )
        self.assertIsNone(result.minimum)

    def test_constraints_can_be_minimum_recovery_route(self):
        result = find_minimum_recovery_state(
            target_payload=b"A", components=(_equations("one", b"A"),),
        )
        self.assertIn(MinimumRecoveryRoute.CONSTRAINT_RECONSTRUCTION, result.minimum.routes)

    def test_multiple_observers_must_each_reconstruct_same_target(self):
        result = find_minimum_recovery_state(
            target_payload=b"A",
            components=(_equations("one", b"A"), _equations("two", b"A")),
        )
        self.assertIn(MinimumRecoveryRoute.CONSTRAINT_RECONSTRUCTION, result.minimum.routes)

    def test_wrong_constraint_solution_does_not_recover_target(self):
        result = find_minimum_recovery_state(
            target_payload=b"A", components=(_equations("one", b"B"),),
        )
        self.assertIsNone(result.minimum)

    def test_cheaper_direct_route_wins_over_constraint_route(self):
        result = find_minimum_recovery_state(
            target_payload=b"A",
            components=(
                RecoveryStateComponent("d", StateKind.DIRECT, data=b"A"),
                _equations("one", b"A"),
            ),
        )
        self.assertEqual(result.minimum.component_ids, ("d",))

    def test_reports_equal_cost_minima(self):
        result = find_minimum_recovery_state(
            target_payload=b"A",
            components=(
                RecoveryStateComponent("a", StateKind.DIRECT, data=b"A"),
                RecoveryStateComponent("b", StateKind.DIRECT, data=b"A"),
            ),
        )
        self.assertEqual(len(result.all_minimum_subsets), 2)

    def test_redundant_component_is_not_required_by_minimum(self):
        result = find_minimum_recovery_state(
            target_payload=b"A",
            components=(
                RecoveryStateComponent("a", StateKind.DIRECT, data=b"A"),
                RecoveryStateComponent("b", StateKind.DIRECT, data=b"A"),
                RecoveryStateComponent("noise", StateKind.DIRECT, data=b"X"),
            ),
        )
        self.assertEqual(result.minimum.component_ids, ("a",))
        self.assertEqual(result.candidate_component_count, 3)

    def test_conflicting_fragment_overlap_is_not_recovery(self):
        result = find_minimum_recovery_state(
            target_payload=b"ABC",
            components=(
                RecoveryStateComponent("a", StateKind.FRAGMENT, b"AB", "o1", "r", 0, 3),
                RecoveryStateComponent("b", StateKind.FRAGMENT, b"XC", "o2", "r", 1, 3),
            ),
        )
        self.assertIsNone(result.minimum)

    def test_different_representation_ids_are_not_combined(self):
        result = find_minimum_recovery_state(
            target_payload=b"AB",
            components=(
                RecoveryStateComponent("a", StateKind.FRAGMENT, b"A", "o1", "r1", 0, 2),
                RecoveryStateComponent("b", StateKind.FRAGMENT, b"B", "o2", "r2", 1, 2),
            ),
        )
        self.assertIsNone(result.minimum)

    def test_empty_target_rejected(self):
        with self.assertRaises(ValueError):
            find_minimum_recovery_state(target_payload=b"", components=())

    def test_more_than_sixteen_components_rejected(self):
        items = tuple(RecoveryStateComponent(str(i), StateKind.DIRECT, data=b"X") for i in range(17))
        with self.assertRaises(ValueError):
            find_minimum_recovery_state(target_payload=b"A", components=items)

    def test_constraint_payload_size_bound_is_explicit(self):
        with self.assertRaises(ValueError):
            find_minimum_recovery_state(
                target_payload=b"A" * 513, components=(_equations("one", b"A"),),
            )

    def test_duplicate_component_ids_rejected(self):
        with self.assertRaises(ValueError):
            find_minimum_recovery_state(
                target_payload=b"A",
                components=(
                    RecoveryStateComponent("same", StateKind.DIRECT, data=b"A"),
                    RecoveryStateComponent("same", StateKind.DIRECT, data=b"A"),
                ),
            )


    def test_invalid_constraint_record_is_rejected(self):
        malformed = RecoveryStateComponent(
            component_id="bad", kind=StateKind.CONSTRAINTS, observer_id="one",
            equations=(object(),),
        )
        with self.assertRaises(ValueError):
            find_minimum_recovery_state(target_payload=b"A", components=(malformed,))

    def test_direct_component_rejects_unmodeled_metadata(self):
        malformed = RecoveryStateComponent(
            component_id="bad", kind=StateKind.DIRECT, data=b"A",
            observer_id="hidden-side-state",
        )
        with self.assertRaises(ValueError):
            find_minimum_recovery_state(target_payload=b"A", components=(malformed,))

    def test_subset_count_is_exhaustive(self):
        result = find_minimum_recovery_state(
            target_payload=b"A",
            components=(
                RecoveryStateComponent("a", StateKind.DIRECT, data=b"A"),
                RecoveryStateComponent("b", StateKind.DIRECT, data=b"X"),
                RecoveryStateComponent("c", StateKind.DIRECT, data=b"Y"),
            ),
        )
        self.assertEqual(result.subsets_evaluated, 7)


if __name__ == "__main__":
    unittest.main()
