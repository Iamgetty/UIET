import unittest

from uiet.channel_inventory_audit import (
    ChannelArtifact, ChannelStatus, audit_channel_inventory,
)


class ChannelInventoryAuditTests(unittest.TestCase):
    def test_declared_channel_is_detected(self):
        result = audit_channel_inventory(
            target_payload=b"BLUE",
            declared_channel_ids=("primary",),
            candidate_artifacts=(ChannelArtifact("primary", b"BLUE"),),
        )
        self.assertEqual(result.declared_match_count, 1)
        self.assertEqual(result.undeclared_match_count, 0)
        self.assertTrue(result.exact_recovery_possible_from_observed)
        self.assertTrue(result.bounded_inventory_complete)

    def test_injected_undeclared_channel_is_discovered(self):
        result = audit_channel_inventory(
            target_payload=b"BLUE",
            declared_channel_ids=("primary",),
            candidate_artifacts=(
                ChannelArtifact("primary", b"metadata"),
                ChannelArtifact("hidden-cache", b"BLUE"),
            ),
        )
        self.assertEqual(result.undeclared_match_count, 1)
        self.assertEqual(result.findings[1].status, ChannelStatus.UNDECLARED_DISCOVERED)
        self.assertTrue(result.exact_recovery_possible_from_observed)
        self.assertFalse(result.bounded_inventory_complete)

    def test_unobserved_undeclared_channel_is_not_claimed_absent(self):
        result = audit_channel_inventory(
            target_payload=b"BLUE",
            declared_channel_ids=("primary",),
            candidate_artifacts=(
                ChannelArtifact("primary", b"metadata"),
                ChannelArtifact("hidden-memory", b"BLUE", evaluator_can_observe=False),
            ),
        )
        self.assertEqual(result.unobserved_undeclared_count, 1)
        self.assertFalse(result.exact_recovery_possible_from_observed)
        self.assertFalse(result.bounded_inventory_complete)

    def test_nonmatching_undeclared_channel_is_not_called_conflict(self):
        result = audit_channel_inventory(
            target_payload=b"BLUE",
            declared_channel_ids=("primary",),
            candidate_artifacts=(
                ChannelArtifact("primary", b"metadata"),
                ChannelArtifact("telemetry", b"unrelated"),
            ),
        )
        self.assertEqual(result.findings[1].status, ChannelStatus.UNDECLARED_NONMATCHING)
        self.assertEqual(result.undeclared_match_count, 0)

    def test_multiple_matching_hidden_channels_are_counted(self):
        result = audit_channel_inventory(
            target_payload=b"RED",
            declared_channel_ids=("primary",),
            candidate_artifacts=(
                ChannelArtifact("replica-a", b"RED"),
                ChannelArtifact("replica-b", b"RED"),
            ),
        )
        self.assertEqual(result.undeclared_match_count, 2)
        self.assertTrue(result.exact_recovery_possible_from_observed)

    def test_missing_all_matching_channels_prevents_recovery(self):
        result = audit_channel_inventory(
            target_payload=b"RED",
            declared_channel_ids=("primary",),
            candidate_artifacts=(ChannelArtifact("primary", b"BLUE"),),
        )
        self.assertFalse(result.exact_recovery_possible_from_observed)
        self.assertEqual(result.declared_match_count, 0)

    def test_partial_payload_does_not_count_as_exact_match(self):
        result = audit_channel_inventory(
            target_payload=b"BLUE",
            declared_channel_ids=("primary",),
            candidate_artifacts=(ChannelArtifact("primary", b"BL"),),
        )
        self.assertFalse(result.exact_recovery_possible_from_observed)

    def test_empty_target_rejected(self):
        with self.assertRaises(ValueError):
            audit_channel_inventory(
                target_payload=b"", declared_channel_ids=("x",),
                candidate_artifacts=(),
            )

    def test_empty_declared_inventory_rejected(self):
        with self.assertRaises(ValueError):
            audit_channel_inventory(
                target_payload=b"X", declared_channel_ids=(),
                candidate_artifacts=(),
            )

    def test_duplicate_declared_channel_ids_rejected(self):
        with self.assertRaises(ValueError):
            audit_channel_inventory(
                target_payload=b"X", declared_channel_ids=("x", "x"),
                candidate_artifacts=(),
            )

    def test_duplicate_candidate_ids_rejected(self):
        with self.assertRaises(ValueError):
            audit_channel_inventory(
                target_payload=b"X", declared_channel_ids=("x",),
                candidate_artifacts=(
                    ChannelArtifact("x", b"X"), ChannelArtifact("x", b"X"),
                ),
            )

    def test_malformed_candidate_rejected(self):
        with self.assertRaises(ValueError):
            audit_channel_inventory(
                target_payload=b"X", declared_channel_ids=("x",),
                candidate_artifacts=(object(),),
            )

    def test_empty_channel_identifier_rejected(self):
        with self.assertRaises(ValueError):
            audit_channel_inventory(
                target_payload=b"X", declared_channel_ids=("x",),
                candidate_artifacts=(ChannelArtifact("", b"X"),),
            )

    def test_unobservable_declared_channel_does_not_prove_recovery(self):
        result = audit_channel_inventory(
            target_payload=b"X", declared_channel_ids=("x",),
            candidate_artifacts=(ChannelArtifact("x", b"X", evaluator_can_observe=False),),
        )
        self.assertEqual(result.declared_match_count, 0)
        self.assertFalse(result.exact_recovery_possible_from_observed)

    def test_artifact_must_contain_nonempty_bytes(self):
        result = audit_channel_inventory(
            target_payload=b"X", declared_channel_ids=("x",),
            candidate_artifacts=(ChannelArtifact("x", b""),),
        )
        self.assertEqual(result.findings[0].status, ChannelStatus.INVALID_ARTIFACT)

    def test_target_digest_is_stable_and_matches_sha256(self):
        import hashlib
        result = audit_channel_inventory(
            target_payload=b"BLUE", declared_channel_ids=("x",),
            candidate_artifacts=(ChannelArtifact("x", b"BLUE"),),
        )
        self.assertEqual(result.target_digest_sha256, hashlib.sha256(b"BLUE").hexdigest())

    def test_unobserved_channel_is_counted_even_when_declared(self):
        result = audit_channel_inventory(
            target_payload=b"X", declared_channel_ids=("x",),
            candidate_artifacts=(ChannelArtifact("x", b"X", evaluator_can_observe=False),),
        )
        self.assertEqual(result.unobserved_undeclared_count, 0)
        self.assertFalse(result.exact_recovery_possible_from_observed)


if __name__ == "__main__":
    unittest.main()
