import hashlib
import unittest
from dataclasses import replace

from uiet.evidence_ingestion import EvidenceArtifact, ReviewDecision, ReviewRecord, ingest_evidence
from uiet.evidence_registry import EvidenceRegistry
from uiet.evidence_transfer import create_head_checkpoint, export_registry
from uiet.anchor_provider import HMACCheckpointAuthenticator, InMemoryAnchorProvider
from uiet.registry_recovery import RecoveryStatus, recover_registry


SECRET = b"recovery-test-secret-material-at-least-32-bytes"


def make_registry(content=b"recovery fixture"):
    artifact = EvidenceArtifact(
        artifact_id="recovery-artifact",
        content=content,
        claimed_sha256=hashlib.sha256(content).hexdigest(),
        collector_id="collector",
        operator_id="operator",
        evaluator_id="evaluator",
        custody_ref="custody-recovery",
        collected_at_utc="2026-12-06T12:00:00Z",
        media_type="application/octet-stream",
    )
    result = ingest_evidence(artifact)
    registry = EvidenceRegistry().append_artifact(artifact, result)
    review = ReviewRecord(
        reviewer_id="reviewer",
        decision=ReviewDecision.ACCEPT_FOR_RESEARCH,
        rationale="Recovery test review.",
        reviewed_at_utc="2026-12-06T12:01:00Z",
    )
    return registry.append_review("recovery-artifact", result.computed_sha256, review)


def checkpoint(registry, anchor_id="recovery-anchor"):
    return create_head_checkpoint(
        registry,
        anchor_id=anchor_id,
        created_at_utc_declared="2026-12-06T12:02:00Z",
    )


class UnavailableProvider:
    def history(self, anchor_id):
        raise ConnectionError("offline")
    def latest(self, anchor_id):
        raise ConnectionError("offline")
    def publish(self, signed):
        raise ConnectionError("offline")


class RegistryRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.auth = HMACCheckpointAuthenticator(key_id="recovery-key", secret=SECRET)
        self.provider = InMemoryAnchorProvider(self.auth)
        payload = b"current evidence"
        artifact = EvidenceArtifact(
            artifact_id="recovery-artifact",
            content=payload,
            claimed_sha256=hashlib.sha256(payload).hexdigest(),
            collector_id="collector",
            operator_id="operator",
            evaluator_id="evaluator",
            custody_ref="custody-recovery",
            collected_at_utc="2026-12-06T12:00:00Z",
            media_type="application/octet-stream",
        )
        ingestion = ingest_evidence(artifact)
        self.old = EvidenceRegistry().append_artifact(artifact, ingestion)
        review = ReviewRecord(
            reviewer_id="reviewer",
            decision=ReviewDecision.ACCEPT_FOR_RESEARCH,
            rationale="Recovery test review.",
            reviewed_at_utc="2026-12-06T12:01:00Z",
        )
        self.current = self.old.append_review(
            "recovery-artifact", ingestion.computed_sha256, review
        )
        self.old_cp = checkpoint(self.old)
        self.current_cp = checkpoint(self.current)
        self.provider.publish(self.auth.sign(self.old_cp))
        self.provider.publish(self.auth.sign(self.current_cp))

    def test_recovers_transferred_copy_when_original_registry_is_unavailable(self):
        result = recover_registry(
            export_registry(self.current), anchor_id="recovery-anchor",
            provider=self.provider, authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.RECOVERED_CURRENT)
        self.assertEqual(result.recovered_event_count, len(self.current.events))

    def test_older_valid_export_is_detected_as_stale(self):
        result = recover_registry(
            export_registry(self.old), anchor_id="recovery-anchor",
            provider=self.provider, authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.STALE_SNAPSHOT)
        self.assertEqual(result.latest_event_count, len(self.current.events))

    def test_modified_bytes_are_detected_as_corrupt(self):
        data = bytearray(export_registry(self.current))
        data[-3] = ord("x") if data[-3] != ord("x") else ord("y")
        result = recover_registry(
            bytes(data), anchor_id="recovery-anchor",
            provider=self.provider, authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.CORRUPT_SNAPSHOT)

    def test_malformed_export_is_corrupt(self):
        result = recover_registry(
            b"{not-json", anchor_id="recovery-anchor",
            provider=self.provider, authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.CORRUPT_SNAPSHOT)

    def test_snapshot_with_same_count_but_different_history_is_conflicting(self):
        fork = make_registry(b"forked evidence")
        self.assertEqual(len(fork.events), len(self.current.events))
        result = recover_registry(
            export_registry(fork), anchor_id="recovery-anchor",
            provider=self.provider, authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.CONFLICTING_HISTORY)

    def test_snapshot_ahead_of_anchor_is_conflicting_not_current(self):
        # Extend the current registry with a valid second artifact event.
        payload = b"second artifact"
        artifact = EvidenceArtifact(
            artifact_id="second-artifact", content=payload,
            claimed_sha256=hashlib.sha256(payload).hexdigest(),
            collector_id="collector-2", operator_id="operator-2",
            evaluator_id="evaluator-2", custody_ref="custody-2",
            collected_at_utc="2026-12-06T13:00:00Z",
            media_type="application/octet-stream",
        )
        ingestion = ingest_evidence(artifact)
        ahead = self.current.append_artifact(artifact, ingestion)
        result = recover_registry(
            export_registry(ahead), anchor_id="recovery-anchor",
            provider=self.provider, authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.CONFLICTING_HISTORY)

    def test_unavailable_provider_returns_indeterminate(self):
        result = recover_registry(
            export_registry(self.current), anchor_id="recovery-anchor",
            provider=UnavailableProvider(), authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.INDETERMINATE)

    def test_missing_checkpoint_history_returns_indeterminate(self):
        empty = InMemoryAnchorProvider(self.auth)
        result = recover_registry(
            export_registry(self.current), anchor_id="missing-anchor",
            provider=empty, authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.INDETERMINATE)

    def test_invalid_signature_history_returns_indeterminate(self):
        signed = self.auth.sign(self.current_cp)
        self.provider._records["recovery-anchor"][-1] = replace(signed, signature_hex="0" * 64)
        result = recover_registry(
            export_registry(self.current), anchor_id="recovery-anchor",
            provider=self.provider, authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.INDETERMINATE)

    def test_provider_latest_history_disagreement_returns_indeterminate(self):
        class LatestMismatch:
            def history(inner, anchor_id):
                return self.provider.history(anchor_id)
            def latest(inner, anchor_id):
                return self.provider.history(anchor_id)[0]
            def publish(inner, signed):
                self.provider.publish(signed)
        result = recover_registry(
            export_registry(self.current), anchor_id="recovery-anchor",
            provider=LatestMismatch(), authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.INDETERMINATE)

    def test_missing_anchor_id_does_not_claim_recovery(self):
        result = recover_registry(
            export_registry(self.current), anchor_id="",
            provider=self.provider, authenticator=self.auth,
        )
        self.assertEqual(result.status, RecoveryStatus.INDETERMINATE)

    def test_recovery_never_claims_storage_independent_existence(self):
        result = recover_registry(
            export_registry(self.current), anchor_id="recovery-anchor",
            provider=self.provider, authenticator=self.auth,
        )
        self.assertFalse(result.storage_independent_existence_established)
        self.assertFalse(result.provider_independence_established)
        self.assertFalse(result.trusted_timestamp_established)


if __name__ == "__main__":
    unittest.main()
