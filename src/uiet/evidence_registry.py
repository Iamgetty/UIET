"""STEP-037 append-only evidence registry with a tamper-evident hash chain.

The ledger is immutable at the API level: appending returns a new registry.
Hash chaining detects altered/reordered interior events when the chain is
checked against its head. It does not prevent rewrites or tail truncation
without an independently retained head anchor.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Any, Iterable, Mapping

from .evidence_ingestion import (
    EvidenceArtifact,
    IngestionResult,
    IngestionStatus,
    ReviewDecision,
    ReviewRecord,
)

GENESIS_DIGEST = "0" * 64
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")


class EventType(str, Enum):
    ARTIFACT_REGISTERED = "ARTIFACT_REGISTERED"
    REVIEW_RECORDED = "REVIEW_RECORDED"


@dataclass(frozen=True, slots=True)
class RegistryEvent:
    sequence: int
    event_id: str
    event_type: EventType
    payload: Mapping[str, Any]
    previous_sha256: str
    event_sha256: str


@dataclass(frozen=True, slots=True)
class RegistryVerification:
    valid: bool
    event_count: int
    head_sha256: str
    issues: tuple[str, ...]
    warnings: tuple[str, ...]
    trusted_timestamp_established: bool = False
    immutable_storage_established: bool = False


@dataclass(frozen=True, slots=True)
class EvidenceRegistry:
    events: tuple[RegistryEvent, ...] = ()

    @property
    def head_sha256(self) -> str:
        return self.events[-1].event_sha256 if self.events else GENESIS_DIGEST

    def append_artifact(
        self,
        artifact: EvidenceArtifact,
        result: IngestionResult,
    ) -> "EvidenceRegistry":
        """Append verified artifact metadata, never its raw payload bytes."""
        if result.artifact_id != artifact.artifact_id:
            raise ValueError("Ingestion result does not refer to this artifact.")
        if result.status not in {IngestionStatus.INTEGRITY_VERIFIED, IngestionStatus.AUTHENTICATED}:
            raise ValueError("Only integrity-verified, non-quarantined artifacts can enter the registry.")
        if not result.integrity_verified:
            raise ValueError("Artifact integrity has not been verified.")
        actual_digest = hashlib.sha256(artifact.content).hexdigest()
        if result.computed_sha256 != artifact.claimed_sha256 or actual_digest != artifact.claimed_sha256:
            raise ValueError("Artifact bytes, ingestion digest, and claimed digest must all match.")
        if not result.provenance_complete:
            raise ValueError("Artifact provenance is incomplete.")
        if not all((artifact.collector_id.strip(), artifact.operator_id.strip(), artifact.evaluator_id.strip(), artifact.custody_ref.strip(), artifact.collected_at_utc.strip(), artifact.media_type.strip())):
            raise ValueError("Required artifact provenance metadata is incomplete.")
        if any(
            event.event_type is EventType.ARTIFACT_REGISTERED
            and event.payload.get("artifact_id") == artifact.artifact_id
            for event in self.events
        ):
            raise ValueError("Artifact identifier is already registered.")

        payload = {
            "artifact_id": artifact.artifact_id,
            "sha256": result.computed_sha256,
            "media_type": artifact.media_type,
            "collector_id": artifact.collector_id,
            "operator_id": artifact.operator_id,
            "evaluator_id": artifact.evaluator_id,
            "custody_ref": artifact.custody_ref,
            "collected_at_utc_declared": artifact.collected_at_utc,
            "signer_id": artifact.signer_id,
            "signer_authenticated": result.signer_authenticated,
            "ingestion_status": result.status.value,
        }
        return self._append(EventType.ARTIFACT_REGISTERED, payload)

    def append_review(
        self,
        artifact_id: str,
        artifact_sha256: str,
        review: ReviewRecord,
    ) -> "EvidenceRegistry":
        """Append a review as a distinct event bound to the exact artifact digest."""
        artifact_event = next(
            (
                event for event in self.events
                if event.event_type is EventType.ARTIFACT_REGISTERED
                and event.payload.get("artifact_id") == artifact_id
            ),
            None,
        )
        if artifact_event is None:
            raise ValueError("Cannot review an artifact that is not registered.")
        if artifact_event.payload.get("sha256") != artifact_sha256:
            raise ValueError("Review digest does not match the registered artifact.")
        if not _DIGEST_RE.fullmatch(artifact_sha256 or ""):
            raise ValueError("Review must reference a valid SHA-256 digest.")
        roles = {
            artifact_event.payload.get("collector_id"),
            artifact_event.payload.get("operator_id"),
            artifact_event.payload.get("evaluator_id"),
        }
        if not review.reviewer_id.strip() or review.reviewer_id in roles:
            raise ValueError("Reviewer must be non-empty and distinct from declared artifact roles.")
        if not isinstance(review.decision, ReviewDecision):
            raise ValueError("Review decision is not a supported decision value.")
        if not review.rationale.strip() or not review.reviewed_at_utc.strip():
            raise ValueError("Review rationale and timestamp declaration are required.")

        payload = {
            "artifact_id": artifact_id,
            "artifact_sha256": artifact_sha256,
            "reviewer_id": review.reviewer_id,
            "decision": review.decision.value,
            "rationale": review.rationale,
            "reviewed_at_utc_declared": review.reviewed_at_utc,
        }
        return self._append(EventType.REVIEW_RECORDED, payload)

    def _append(self, event_type: EventType, payload: dict[str, Any]) -> "EvidenceRegistry":
        sequence = len(self.events) + 1
        event_id = f"event-{sequence:08d}"
        previous = self.head_sha256
        digest = _event_digest(sequence, event_id, event_type, payload, previous)
        event = RegistryEvent(sequence, event_id, event_type, MappingProxyType(dict(payload)), previous, digest)
        return EvidenceRegistry(self.events + (event,))

    def verify(self, *, expected_head_sha256: str | None = None) -> RegistryVerification:
        return verify_registry(self.events, expected_head_sha256=expected_head_sha256)


def _canonical_event_body(
    sequence: int,
    event_id: str,
    event_type: EventType,
    payload: Mapping[str, Any],
    previous_sha256: str,
) -> bytes:
    body = {
        "sequence": sequence,
        "event_id": event_id,
        "event_type": event_type.value,
        "payload": dict(payload),
        "previous_sha256": previous_sha256,
    }
    return (json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("utf-8")


def _event_digest(sequence, event_id, event_type, payload, previous_sha256) -> str:
    return hashlib.sha256(
        _canonical_event_body(sequence, event_id, event_type, payload, previous_sha256)
    ).hexdigest()


def verify_registry(
    events: Iterable[RegistryEvent],
    *,
    expected_head_sha256: str | None = None,
) -> RegistryVerification:
    """Verify ordering, event hashes, references, and optional externally anchored head."""
    sequence_events = tuple(events)
    issues: list[str] = []
    previous = GENESIS_DIGEST
    artifact_digests: dict[str, str] = {}
    artifact_roles: dict[str, set[str | None]] = {}

    for expected_sequence, event in enumerate(sequence_events, start=1):
        if event.sequence != expected_sequence:
            issues.append(f"Event at position {expected_sequence} has incorrect sequence number.")
        if event.event_id != f"event-{expected_sequence:08d}":
            issues.append(f"Event at position {expected_sequence} has incorrect event identifier.")
        if event.previous_sha256 != previous:
            issues.append(f"Event {event.event_id} has an invalid previous-event digest.")
        if not _DIGEST_RE.fullmatch(event.event_sha256 or ""):
            issues.append(f"Event {event.event_id} has a malformed event digest.")
        else:
            expected_digest = _event_digest(
                event.sequence, event.event_id, event.event_type, event.payload, event.previous_sha256
            )
            if not hmac.compare_digest(event.event_sha256, expected_digest):
                issues.append(f"Event {event.event_id} content does not match its digest.")

        if event.event_type is EventType.ARTIFACT_REGISTERED:
            artifact_id = event.payload.get("artifact_id")
            digest = event.payload.get("sha256")
            if not artifact_id or artifact_id in artifact_digests:
                issues.append(f"Event {event.event_id} has an empty or duplicate artifact identifier.")
            elif not _DIGEST_RE.fullmatch(digest or ""):
                issues.append(f"Event {event.event_id} has an invalid artifact digest.")
            else:
                artifact_digests[artifact_id] = digest
                artifact_roles[artifact_id] = {
                    event.payload.get("collector_id"),
                    event.payload.get("operator_id"),
                    event.payload.get("evaluator_id"),
                }
        elif event.event_type is EventType.REVIEW_RECORDED:
            artifact_id = event.payload.get("artifact_id")
            if artifact_id not in artifact_digests:
                issues.append(f"Review event {event.event_id} references an unregistered artifact.")
            elif artifact_digests[artifact_id] != event.payload.get("artifact_sha256"):
                issues.append(f"Review event {event.event_id} references the wrong artifact digest.")
            reviewer = event.payload.get("reviewer_id")
            if not reviewer or reviewer in artifact_roles.get(artifact_id, set()):
                issues.append(f"Review event {event.event_id} does not have a distinct reviewer.")
            if not event.payload.get("rationale") or not event.payload.get("reviewed_at_utc_declared"):
                issues.append(f"Review event {event.event_id} is missing rationale or timestamp declaration.")
        else:
            issues.append(f"Event {event.event_id} has an unsupported event type.")

        previous = event.event_sha256

    head = sequence_events[-1].event_sha256 if sequence_events else GENESIS_DIGEST
    if expected_head_sha256 is not None:
        if not _DIGEST_RE.fullmatch(expected_head_sha256 or ""):
            issues.append("Externally anchored head digest is malformed.")
        elif not hmac.compare_digest(head, expected_head_sha256):
            issues.append("Registry head does not match the externally anchored digest.")

    return RegistryVerification(
        valid=not issues,
        event_count=len(sequence_events),
        head_sha256=head,
        issues=tuple(issues),
        warnings=(
            "The hash chain detects content alteration and reordering when checked against a trusted head digest.",
            "Without an independently retained head anchor, a valid prefix cannot reveal that later events were truncated.",
            "The ledger is append-only by this API convention; repository/database administrators can still rewrite it.",
            "Hash chaining does not provide trusted timestamps, signer identity, physical immutability, or scientific truth.",
        ),
        trusted_timestamp_established=False,
        immutable_storage_established=False,
    )
