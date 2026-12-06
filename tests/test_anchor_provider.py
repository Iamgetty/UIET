import unittest
from dataclasses import replace

from uiet.evidence_registry import EvidenceRegistry
from uiet.evidence_transfer import create_head_checkpoint
from uiet.anchor_provider import (
    AnchorError,
    HMACCheckpointAuthenticator,
    InMemoryAnchorProvider,
    verify_anchor_history,
)


SECRET = b"test-only-secret-material-32-bytes-minimum"


def make_checkpoint(event_count, head_char, export_char):
    from uiet.evidence_transfer import HeadCheckpoint, CHECKPOINT_SCHEMA
    return HeadCheckpoint(
        schema=CHECKPOINT_SCHEMA,
        anchor_id="anchor-A",
        event_count=event_count,
        head_sha256=head_char * 64,
        created_at_utc_declared=f"2026-12-06T15:{event_count:02d}:00Z",
        registry_export_sha256=export_char * 64,
    )


class AnchorProviderTests(unittest.TestCase):
    def setUp(self):
        self.auth = HMACCheckpointAuthenticator(key_id="test-key-1", secret=SECRET)
        self.provider = InMemoryAnchorProvider(self.auth)

    def test_sign_and_verify_checkpoint(self):
        signed = self.auth.sign(make_checkpoint(1, "a", "b"))
        self.assertTrue(self.auth.verify(signed))

    def test_tampered_checkpoint_is_rejected(self):
        signed = self.auth.sign(make_checkpoint(1, "a", "b"))
        tampered = replace(signed, checkpoint=replace(signed.checkpoint, head_sha256="c" * 64))
        self.assertFalse(self.auth.verify(tampered))
        with self.assertRaises(AnchorError):
            self.provider.publish(tampered)

    def test_wrong_key_id_is_rejected(self):
        signed = self.auth.sign(make_checkpoint(1, "a", "b"))
        self.assertFalse(self.auth.verify(replace(signed, key_id="other-key")))

    def test_wrong_secret_cannot_verify(self):
        signed = self.auth.sign(make_checkpoint(1, "a", "b"))
        other = HMACCheckpointAuthenticator(key_id="test-key-1", secret=b"another-secret-material-32-bytes-long")
        self.assertFalse(other.verify(signed))

    def test_short_secret_rejected(self):
        with self.assertRaises(ValueError):
            HMACCheckpointAuthenticator(key_id="short", secret=b"tiny")

    def test_provider_publishes_and_retrieves_checkpoint_history(self):
        first = self.auth.sign(make_checkpoint(1, "a", "b"))
        second = self.auth.sign(make_checkpoint(2, "c", "d"))
        self.provider.publish(first)
        self.provider.publish(second)
        self.assertEqual(self.provider.latest("anchor-A"), second)
        self.assertEqual(self.provider.history("anchor-A"), (first, second))

    def test_provider_rejects_rollback(self):
        self.provider.publish(self.auth.sign(make_checkpoint(5, "a", "b")))
        with self.assertRaises(AnchorError):
            self.provider.publish(self.auth.sign(make_checkpoint(4, "c", "d")))

    def test_provider_rejects_conflicting_same_count_checkpoint(self):
        self.provider.publish(self.auth.sign(make_checkpoint(5, "a", "b")))
        with self.assertRaises(AnchorError):
            self.provider.publish(self.auth.sign(make_checkpoint(5, "c", "d")))

    def test_identical_checkpoint_publish_is_idempotent(self):
        signed = self.auth.sign(make_checkpoint(5, "a", "b"))
        self.provider.publish(signed)
        self.provider.publish(signed)
        self.assertEqual(len(self.provider.history("anchor-A")), 1)

    def test_invalid_signature_cannot_be_published(self):
        signed = self.auth.sign(make_checkpoint(1, "a", "b"))
        with self.assertRaises(AnchorError):
            self.provider.publish(replace(signed, signature_hex="0" * 64))

    def test_history_verifies_after_multiple_checkpoints(self):
        first = self.auth.sign(make_checkpoint(1, "a", "b"))
        second = self.auth.sign(make_checkpoint(2, "c", "d"))
        self.provider.publish(first)
        self.provider.publish(second)
        result = verify_anchor_history(self.provider, anchor_id="anchor-A", authenticator=self.auth)
        self.assertTrue(result.valid)
        self.assertEqual(result.latest_event_count, 2)
        self.assertEqual(result.checkpoint_count, 2)

    def test_history_verification_fails_if_provider_history_is_tampered(self):
        signed = self.auth.sign(make_checkpoint(1, "a", "b"))
        self.provider.publish(signed)
        self.provider._records["anchor-A"][0] = replace(signed, signature_hex="0" * 64)
        result = verify_anchor_history(self.provider, anchor_id="anchor-A", authenticator=self.auth)
        self.assertFalse(result.valid)

    def test_history_verification_checks_latest_consistency(self):
        signed = self.auth.sign(make_checkpoint(1, "a", "b"))
        self.provider.publish(signed)

        class InconsistentLatestProvider:
            def publish(self, item):
                self.provider.publish(item)
            def latest(self, anchor_id):
                return None
            def history(self, anchor_id):
                return self.provider.history(anchor_id)

        broken = InconsistentLatestProvider()
        broken.provider = self.provider
        result = verify_anchor_history(broken, anchor_id="anchor-A", authenticator=self.auth)
        self.assertFalse(result.valid)

    def test_empty_provider_is_valid_but_proves_no_independence(self):
        result = verify_anchor_history(self.provider, anchor_id="anchor-A", authenticator=self.auth)
        self.assertTrue(result.valid)
        self.assertFalse(result.provider_independence_established)

    def test_provider_rejects_invalid_checkpoint_schema(self):
        cp = replace(make_checkpoint(1, "a", "b"), schema="wrong")
        with self.assertRaises(AnchorError):
            self.provider.publish(self.auth.sign(cp))

    def test_anchor_history_does_not_claim_trusted_timestamp(self):
        signed = self.auth.sign(make_checkpoint(1, "a", "b"))
        self.provider.publish(signed)
        result = verify_anchor_history(self.provider, anchor_id="anchor-A", authenticator=self.auth)
        self.assertFalse(result.trusted_timestamp_established)


if __name__ == "__main__":
    unittest.main()
