import unittest
from dataclasses import replace

from uiet.anchor_provider import HMACCheckpointAuthenticator, InMemoryAnchorProvider
from uiet.evidence_transfer import HeadCheckpoint, CHECKPOINT_SCHEMA
from uiet.provider_consensus import (
    ConsensusStatus, KeyPolicy, compare_checkpoint_providers,
)


SECRET_A = b"provider-a-secret-material-at-least-32-bytes"
SECRET_B = b"provider-b-secret-material-at-least-32-bytes"


def make_checkpoint(count, head, export, anchor="multi-anchor"):
    return HeadCheckpoint(
        schema=CHECKPOINT_SCHEMA,
        anchor_id=anchor,
        event_count=count,
        head_sha256=head * 64,
        created_at_utc_declared=f"2026-12-06T14:{count:02d}:00Z",
        registry_export_sha256=export * 64,
    )


class ProviderConsensusTests(unittest.TestCase):
    def setUp(self):
        self.auth_a = HMACCheckpointAuthenticator(key_id="key-a", secret=SECRET_A)
        self.auth_b = HMACCheckpointAuthenticator(key_id="key-b", secret=SECRET_B)
        self.keys = {
            "key-a": KeyPolicy(self.auth_a),
            "key-b": KeyPolicy(self.auth_b),
        }
        self.a = InMemoryAnchorProvider(self.auth_a)
        self.b = InMemoryAnchorProvider(self.auth_b)
        self.c = InMemoryAnchorProvider(self.auth_a)
        self.signed_a = self.auth_a.sign(make_checkpoint(1, "a", "b"))
        self.signed_b = self.auth_b.sign(make_checkpoint(1, "a", "b"))
        for provider, signed in (
            (self.a, self.signed_a), (self.b, self.signed_b), (self.c, self.signed_a)
        ):
            provider.publish(signed)

    def compare(self, providers=None, keys=None, quorum=2):
        return compare_checkpoint_providers(
            providers or {"A": self.a, "B": self.b, "C": self.c},
            anchor_id="multi-anchor", trusted_keys=keys or self.keys, quorum=quorum,
        )

    def test_two_independently_keyed_reports_reach_configured_quorum(self):
        result = self.compare()
        self.assertEqual(result.status, ConsensusStatus.QUORUM_AGREEMENT)
        self.assertEqual(result.latest_event_count, 1)
        self.assertEqual(set(result.agreeing_provider_ids), {"A", "B", "C"})

    def test_same_count_different_checkpoint_is_equivocation(self):
        fork = InMemoryAnchorProvider(self.auth_b)
        fork.publish(self.auth_b.sign(make_checkpoint(1, "f", "e")))
        result = self.compare({"A": self.a, "Fork": fork}, quorum=2)
        self.assertEqual(result.status, ConsensusStatus.EQUIVOCATION)

    def test_lagging_provider_does_not_create_false_equivocation(self):
        old = InMemoryAnchorProvider(self.auth_b)
        old.publish(self.auth_b.sign(make_checkpoint(0, "0", "0")))
        result = self.compare({"Current": self.a, "Lagging": old}, quorum=1)
        self.assertEqual(result.status, ConsensusStatus.QUORUM_AGREEMENT)
        self.assertEqual(result.latest_event_count, 1)

    def test_insufficient_quorum_is_not_promoted_to_success(self):
        result = self.compare({"A": self.a, "B": self.b}, quorum=3)
        self.assertEqual(result.status, ConsensusStatus.INSUFFICIENT_QUORUM)

    def test_unavailable_provider_is_reported_and_quorum_can_still_hold(self):
        class Offline:
            def history(self, anchor_id): raise ConnectionError()
            def latest(self, anchor_id): raise ConnectionError()
            def publish(self, signed): raise ConnectionError()
        result = self.compare({"A": self.a, "B": self.b, "offline": Offline()}, quorum=2)
        self.assertEqual(result.status, ConsensusStatus.QUORUM_AGREEMENT)
        self.assertEqual(result.unavailable_provider_ids, ("offline",))

    def test_unavailable_provider_with_insufficient_valid_reports_is_indeterminate(self):
        class Offline:
            def history(self, anchor_id): raise TimeoutError()
            def latest(self, anchor_id): raise TimeoutError()
            def publish(self, signed): raise TimeoutError()
        result = self.compare({"A": self.a, "offline": Offline()}, quorum=2)
        self.assertEqual(result.status, ConsensusStatus.INSUFFICIENT_QUORUM)

    def test_revoked_key_is_rejected(self):
        keys = {"key-a": KeyPolicy(self.auth_a, revoked=True), "key-b": self.keys["key-b"]}
        result = self.compare({"A": self.a, "B": self.b}, keys=keys, quorum=2)
        self.assertEqual(result.status, ConsensusStatus.KEY_REVOKED)

    def test_rotated_key_can_coexist_with_prior_active_key(self):
        rotated = InMemoryAnchorProvider(self.auth_b)
        rotated.publish(self.auth_b.sign(make_checkpoint(2, "c", "d")))
        result = self.compare({"A": self.a, "B": rotated}, quorum=1)
        self.assertEqual(result.status, ConsensusStatus.QUORUM_AGREEMENT)
        self.assertEqual(result.latest_event_count, 2)

    def test_invalid_signature_makes_provider_invalid(self):
        bad = InMemoryAnchorProvider(self.auth_a)
        bad.publish(self.signed_a)
        bad._records["multi-anchor"][0] = replace(self.signed_a, signature_hex="0" * 64)
        result = self.compare({"Good": self.b, "Bad": bad}, quorum=1)
        self.assertEqual(result.status, ConsensusStatus.QUORUM_AGREEMENT)
        self.assertEqual(result.invalid_provider_ids, ("Bad",))

    def test_provider_internal_equivocation_is_detected(self):
        class Equivocator:
            def history(inner, anchor_id):
                return (self.signed_a, self.auth_a.sign(make_checkpoint(1, "z", "y")))
            def latest(inner, anchor_id):
                return inner.history(anchor_id)[-1]
            def publish(inner, signed): pass
        result = self.compare({"equivocator": Equivocator()}, quorum=1)
        self.assertEqual(result.status, ConsensusStatus.EQUIVOCATION)

    def test_duplicate_or_blank_provider_ids_rejected(self):
        result = self.compare({"": self.a}, quorum=1)
        self.assertEqual(result.status, ConsensusStatus.INDETERMINATE)

    def test_quorum_bounds_are_checked(self):
        result = self.compare({"A": self.a}, quorum=2)
        self.assertEqual(result.status, ConsensusStatus.INDETERMINATE)

    def test_no_result_claims_provider_independence_or_storage_free_existence(self):
        result = self.compare()
        self.assertFalse(result.provider_independence_established)
        self.assertFalse(result.trusted_timestamp_established)
        self.assertFalse(result.storage_independent_existence_established)


if __name__ == "__main__":
    unittest.main()
