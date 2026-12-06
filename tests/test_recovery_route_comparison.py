import unittest

from uiet.channel_inventory_audit import ChannelArtifact
from uiet.continuity_mechanism_comparison import BinaryConstraint, ObserverConstraintSet
from uiet.recovery_route_comparison import RecoveryRoute, compare_recovery_routes


def _constraints(observer_id: str, payload: bytes) -> ObserverConstraintSet:
    value = int.from_bytes(payload, "little")
    equations = tuple(
        BinaryConstraint(1 << bit, (value >> bit) & 1)
        for bit in range(len(payload) * 8)
    )
    return ObserverConstraintSet(observer_id, equations)


class RecoveryRouteComparisonTests(unittest.TestCase):
    def test_declared_direct_representation_is_identified(self):
        result = compare_recovery_routes(
            target_payload=b"BLUE", declared_channel_ids=("primary",),
            candidate_artifacts=(ChannelArtifact("primary", b"BLUE"),),
        )
        self.assertIn(RecoveryRoute.DIRECT_DECLARED_REPRESENTATION, result.exact_recovery_routes)

    def test_undeclared_direct_channel_is_identified(self):
        result = compare_recovery_routes(
            target_payload=b"BLUE", declared_channel_ids=("primary",),
            candidate_artifacts=(ChannelArtifact("cache", b"BLUE"),),
        )
        self.assertIn(RecoveryRoute.DIRECT_UNDECLARED_CHANNEL, result.exact_recovery_routes)

    def test_wrong_candidate_bytes_do_not_count_as_recovery(self):
        result = compare_recovery_routes(
            target_payload=b"BLUE", declared_channel_ids=("primary",),
            candidate_artifacts=(ChannelArtifact("primary", b"RED"),),
        )
        self.assertEqual(result.exact_recovery_routes, ())
        self.assertTrue(any(x.route is RecoveryRoute.NO_EXACT_RECOVERY for x in result.findings))

    def test_unobservable_exact_artifact_does_not_count_as_observed_recovery(self):
        result = compare_recovery_routes(
            target_payload=b"BLUE", declared_channel_ids=("primary",),
            candidate_artifacts=(ChannelArtifact("hidden", b"BLUE", False),),
        )
        self.assertEqual(result.exact_recovery_routes, ())

    def test_constraints_can_reconstruct_exact_target(self):
        result = compare_recovery_routes(
            target_payload=b"A", declared_channel_ids=("primary",),
            candidate_artifacts=(),
            observer_constraints=(_constraints("observer-1", b"A"),),
        )
        self.assertIn(RecoveryRoute.CONSTRAINT_RECONSTRUCTION, result.exact_recovery_routes)
        self.assertEqual(result.constraint_recovered_payload, b"A")

    def test_two_observers_independently_reconstruct_same_target(self):
        result = compare_recovery_routes(
            target_payload=b"Z", declared_channel_ids=("primary",),
            candidate_artifacts=(),
            observer_constraints=(
                _constraints("observer-1", b"Z"),
                _constraints("observer-2", b"Z"),
            ),
        )
        self.assertIn(RecoveryRoute.CONSTRAINT_RECONSTRUCTION, result.exact_recovery_routes)

    def test_constraints_reconstructing_wrong_payload_are_not_exact_recovery(self):
        result = compare_recovery_routes(
            target_payload=b"A", declared_channel_ids=("primary",),
            candidate_artifacts=(),
            observer_constraints=(_constraints("observer-1", b"B"),),
        )
        self.assertEqual(result.exact_recovery_routes, ())
        self.assertTrue(any(x.route is RecoveryRoute.NO_EXACT_RECOVERY for x in result.findings))

    def test_underdetermined_constraints_do_not_count_as_recovery(self):
        result = compare_recovery_routes(
            target_payload=b"A", declared_channel_ids=("primary",),
            candidate_artifacts=(),
            observer_constraints=(ObserverConstraintSet(
                "observer-1", (BinaryConstraint(1, 1),)
            ),),
        )
        self.assertEqual(result.exact_recovery_routes, ())

    def test_both_direct_and_constraint_routes_are_reported(self):
        result = compare_recovery_routes(
            target_payload=b"A", declared_channel_ids=("primary",),
            candidate_artifacts=(ChannelArtifact("primary", b"A"),),
            observer_constraints=(_constraints("observer-1", b"A"),),
        )
        self.assertIn(RecoveryRoute.DIRECT_DECLARED_REPRESENTATION, result.exact_recovery_routes)
        self.assertIn(RecoveryRoute.CONSTRAINT_RECONSTRUCTION, result.exact_recovery_routes)

    def test_empty_target_is_rejected(self):
        with self.assertRaises(ValueError):
            compare_recovery_routes(
                target_payload=b"", declared_channel_ids=("primary",),
                candidate_artifacts=(),
            )

    def test_no_candidates_or_constraints_is_no_recovery(self):
        result = compare_recovery_routes(
            target_payload=b"A", declared_channel_ids=("primary",),
            candidate_artifacts=(),
        )
        self.assertEqual(result.exact_recovery_routes, ())
        self.assertEqual(result.findings[0].route, RecoveryRoute.NO_EXACT_RECOVERY)

    def test_unlisted_information_channel_is_explicit_limitation(self):
        result = compare_recovery_routes(
            target_payload=b"A", declared_channel_ids=("primary",),
            candidate_artifacts=(),
        )
        self.assertTrue(any("finite artifacts" in item for item in result.limitations))


if __name__ == "__main__":
    unittest.main()
