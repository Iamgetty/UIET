import hashlib
import unittest
from dataclasses import replace

from uiet.evidence_ingestion import (
    EvidenceArtifact,
    IngestionStatus,
    ReviewDecision,
    ReviewRecord,
    ingest_evidence,
)
from uiet.evidence_registry import (
    EvidenceRegistry,
    EventType,
    verify_registry,
)


CONTENT = b"externally collected observation"


def make_artifact():
    return EvidenceArtifact(
        artifact_id="registry-artifact-1",
        content=CONTENT,
        claimed_sha256=hashlib.sha256(CONTENT).hexdigest(),
        collector_id="collector-1",
        operator_id="operator-1",
        evaluator_id="evaluator-1",
        custody_ref="custody-ref-1",
        collected_at_utc="2026-12-06T12:00:00Z",
        media_type="application/octet-stream",
    )


def make_review(decision=ReviewDecision.ACCEPT_FOR_RESEARCH):
    return ReviewRecord(
        reviewer_id="reviewer-1",
        decision=decision,
        rationale="Independent review of submitted artifact.",
        reviewed_at_utc="2026-12-06T13:00:00Z",
    )


def registered():
    artifact = make_artifact()
    result = ingest_evidence(artifact)
    return EvidenceRegistry().append_artifact(artifact, result)


class EvidenceRegistryTests(unittest.TestCase):
    def test_empty_registry_has_genesis_head_and_valid_chain(self):
        result = EvidenceRegistry().verify()
        self.assertTrue(result.valid)
        self.assertEqual(result.event_count, 0)
        self.assertFalse(result.immutable_storage_established)

    def test_append_returns_new_registry_without_mutating_previous(self):
        original = EvidenceRegistry()
        artifact = make_artifact()
        updated = original.append_artifact(artifact, ingest_evidence(artifact))
        self.assertEqual(len(original.events), 0)
        self.assertEqual(len(updated.events), 1)
        self.assertTrue(updated.verify().valid)

    def test_artifact_event_does_not_store_raw_payload(self):
        registry = registered()
        payload_text = repr(registry.events[0].payload)
        self.assertNotIn(CONTENT.decode(), payload_text)
        self.assertEqual(registry.events[0].event_type, EventType.ARTIFACT_REGISTERED)


    def test_event_payload_cannot_be_mutated_in_place(self):
        registry = registered()
        with self.assertRaises(TypeError):
            registry.events[0].payload["collector_id"] = "tampered"

    def test_duplicate_artifact_id_is_rejected(self):
        registry = registered()
        artifact = make_artifact()
        with self.assertRaises(ValueError):
            registry.append_artifact(artifact, ingest_evidence(artifact))


    def test_registry_recomputes_digest_from_artifact_bytes(self):
        artifact = make_artifact()
        result = ingest_evidence(artifact)
        forged_artifact = replace(artifact, content=b"different bytes")
        with self.assertRaises(ValueError):
            EvidenceRegistry().append_artifact(forged_artifact, result)

    def test_registry_rejects_incomplete_provenance_even_if_result_is_forged(self):
        artifact = make_artifact()
        result = replace(ingest_evidence(artifact), provenance_complete=False)
        with self.assertRaises(ValueError):
            EvidenceRegistry().append_artifact(artifact, result)

    def test_quarantined_artifact_cannot_be_registered(self):
        artifact = make_artifact()
        bad = replace(ingest_evidence(artifact), status=IngestionStatus.QUARANTINED)
        with self.assertRaises(ValueError):
            EvidenceRegistry().append_artifact(artifact, bad)

    def test_digest_mismatch_cannot_be_registered(self):
        artifact = make_artifact()
        result = replace(ingest_evidence(artifact), computed_sha256="0" * 64)
        with self.assertRaises(ValueError):
            EvidenceRegistry().append_artifact(artifact, result)

    def test_review_is_separate_event_bound_to_artifact_digest(self):
        registry = registered()
        artifact_digest = registry.events[0].payload["sha256"]
        reviewed = registry.append_review("registry-artifact-1", artifact_digest, make_review())
        self.assertEqual(len(reviewed.events), 2)
        self.assertEqual(reviewed.events[1].event_type, EventType.REVIEW_RECORDED)
        self.assertTrue(reviewed.verify().valid)

    def test_review_cannot_precede_artifact_registration(self):
        with self.assertRaises(ValueError):
            EvidenceRegistry().append_review("missing", "a" * 64, make_review())

    def test_review_must_reference_exact_artifact_digest(self):
        with self.assertRaises(ValueError):
            registered().append_review("registry-artifact-1", "0" * 64, make_review())

    def test_reviewer_must_be_distinct_from_artifact_roles(self):
        registry = registered()
        review = replace(make_review(), reviewer_id="operator-1")
        with self.assertRaises(ValueError):
            registry.append_review("registry-artifact-1", registry.events[0].payload["sha256"], review)

    def test_event_modification_is_detected(self):
        registry = registered()
        altered_payload = dict(registry.events[0].payload, collector_id="attacker")
        altered_event = replace(registry.events[0], payload=altered_payload)
        result = verify_registry((altered_event,))
        self.assertFalse(result.valid)
        self.assertTrue(any("content does not match" in issue for issue in result.issues))

    def test_event_reordering_is_detected(self):
        registry = registered()
        digest = registry.events[0].payload["sha256"]
        reviewed = registry.append_review("registry-artifact-1", digest, make_review())
        result = verify_registry(tuple(reversed(reviewed.events)))
        self.assertFalse(result.valid)

    def test_external_head_anchor_detects_truncation(self):
        registry = registered()
        digest = registry.events[0].payload["sha256"]
        full = registry.append_review("registry-artifact-1", digest, make_review())
        result = verify_registry(full.events[:1], expected_head_sha256=full.head_sha256)
        self.assertFalse(result.valid)
        self.assertTrue(any("head does not match" in issue for issue in result.issues))

    def test_without_anchor_valid_prefix_cannot_prove_tail_was_not_truncated(self):
        registry = registered()
        digest = registry.events[0].payload["sha256"]
        full = registry.append_review("registry-artifact-1", digest, make_review())
        result = verify_registry(full.events[:1])
        self.assertTrue(result.valid)
        self.assertTrue(any("truncated" in warning for warning in result.warnings))

    def test_registry_never_claims_trusted_time_or_immutability(self):
        result = registered().verify()
        self.assertFalse(result.trusted_timestamp_established)
        self.assertFalse(result.immutable_storage_established)


if __name__ == "__main__":
    unittest.main()
