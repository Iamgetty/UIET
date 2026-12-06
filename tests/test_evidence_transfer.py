import hashlib
import json
import unittest
from dataclasses import replace

from uiet.evidence_registry import EvidenceRegistry
from uiet.evidence_transfer import (
    EXPORT_SCHEMA,
    ExportError,
    create_head_checkpoint,
    export_registry,
    import_registry,
    verify_transferred_registry,
)
from uiet.evidence_ingestion import (
    EvidenceArtifact,
    ReviewDecision,
    ReviewRecord,
    ingest_evidence,
)


CONTENT = b"transfer fixture evidence"


def build_registry():
    artifact = EvidenceArtifact(
        artifact_id="transfer-artifact",
        content=CONTENT,
        claimed_sha256=hashlib.sha256(CONTENT).hexdigest(),
        collector_id="collector",
        operator_id="operator",
        evaluator_id="evaluator",
        custody_ref="custody-1",
        collected_at_utc="2026-12-06T14:00:00Z",
        media_type="application/octet-stream",
    )
    result = ingest_evidence(artifact)
    registry = EvidenceRegistry().append_artifact(artifact, result)
    review = ReviewRecord(
        reviewer_id="reviewer",
        decision=ReviewDecision.ACCEPT_FOR_RESEARCH,
        rationale="Reviewed transferred artifact.",
        reviewed_at_utc="2026-12-06T15:00:00Z",
    )
    return registry.append_review("transfer-artifact", result.computed_sha256, review)


def checkpoint(registry):
    return create_head_checkpoint(
        registry,
        anchor_id="external-custodian-01",
        created_at_utc_declared="2026-12-06T15:01:00Z",
    )


class EvidenceTransferTests(unittest.TestCase):
    def test_export_is_deterministic(self):
        registry = build_registry()
        self.assertEqual(export_registry(registry), export_registry(registry))

    def test_export_import_round_trip_preserves_head_and_events(self):
        registry = build_registry()
        restored = import_registry(export_registry(registry))
        self.assertEqual(restored.head_sha256, registry.head_sha256)
        self.assertEqual(len(restored.events), len(registry.events))
        self.assertTrue(restored.verify().valid)

    def test_import_rejects_invalid_json(self):
        with self.assertRaises(ExportError):
            import_registry(b"{not-json")

    def test_import_rejects_wrong_schema(self):
        data = json.dumps({"schema": "wrong", "event_count": 0, "head_sha256": "0" * 64, "events": []}).encode()
        with self.assertRaises(ExportError):
            import_registry(data)

    def test_import_rejects_event_tampering(self):
        body = json.loads(export_registry(build_registry()))
        body["events"][0]["payload"]["collector_id"] = "modified"
        with self.assertRaises(ExportError):
            import_registry((json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode())

    def test_import_rejects_reordered_events(self):
        body = json.loads(export_registry(build_registry()))
        body["events"].reverse()
        with self.assertRaises(ExportError):
            import_registry((json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode())

    def test_import_rejects_wrong_event_count(self):
        body = json.loads(export_registry(build_registry()))
        body["event_count"] += 1
        with self.assertRaises(ExportError):
            import_registry((json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode())

    def test_import_rejects_wrong_export_head(self):
        body = json.loads(export_registry(build_registry()))
        body["head_sha256"] = "f" * 64
        with self.assertRaises(ExportError):
            import_registry((json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode())

    def test_checkpoint_matches_unchanged_transferred_registry(self):
        registry = build_registry()
        exported = export_registry(registry)
        result = verify_transferred_registry(exported, checkpoint(registry))
        self.assertTrue(result.valid)
        self.assertTrue(result.checkpoint_match)
        self.assertTrue(result.export_digest_match)

    def test_checkpoint_detects_removed_tail(self):
        registry = build_registry()
        exported = export_registry(registry)
        body = json.loads(exported)
        body["events"] = body["events"][:1]
        body["event_count"] = 1
        body["head_sha256"] = body["events"][-1]["event_sha256"]
        truncated = (json.dumps(body, sort_keys=True, separators=(",", ":")) + "\n").encode()
        result = verify_transferred_registry(truncated, checkpoint(registry))
        self.assertFalse(result.valid)
        self.assertFalse(result.export_digest_match)
        self.assertFalse(result.checkpoint_match)

    def test_checkpoint_detects_export_byte_changes(self):
        registry = build_registry()
        exported = export_registry(registry) + b" "
        result = verify_transferred_registry(exported, checkpoint(registry))
        self.assertFalse(result.valid)

    def test_modified_checkpoint_head_is_detected(self):
        registry = build_registry()
        cp = replace(checkpoint(registry), head_sha256="0" * 64)
        result = verify_transferred_registry(export_registry(registry), cp)
        self.assertFalse(result.valid)

    def test_empty_registry_can_be_exported_and_transferred(self):
        registry = EvidenceRegistry()
        exported = export_registry(registry)
        restored = import_registry(exported)
        self.assertEqual(restored.head_sha256, registry.head_sha256)
        self.assertTrue(verify_transferred_registry(exported, checkpoint(registry)).valid)

    def test_checkpoint_requires_anchor_and_declared_time(self):
        with self.assertRaises(ValueError):
            create_head_checkpoint(EvidenceRegistry(), anchor_id="", created_at_utc_declared="")

    def test_checkpoint_does_not_claim_authentication_or_trusted_time(self):
        registry = build_registry()
        result = verify_transferred_registry(export_registry(registry), checkpoint(registry))
        self.assertFalse(result.external_anchor_authenticated)
        self.assertFalse(result.trusted_timestamp_established)


if __name__ == "__main__":
    unittest.main()
