"""STEP-038 portable registry export/import and independent head checkpoints.

A checkpoint is useful only when its digest is retained independently of the
registry being checked. This module creates checkpoint records but does not
claim to publish, authenticate, or timestamp them through an external service.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Any, Mapping

from .evidence_registry import (
    EventType,
    EvidenceRegistry,
    RegistryEvent,
    RegistryVerification,
    verify_registry,
)

EXPORT_SCHEMA = "uiet.registry.export.v1"
CHECKPOINT_SCHEMA = "uiet.registry.checkpoint.v1"
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")


class ExportError(ValueError):
    """Raised when a portable registry export is malformed or invalid."""


@dataclass(frozen=True, slots=True)
class HeadCheckpoint:
    schema: str
    anchor_id: str
    event_count: int
    head_sha256: str
    created_at_utc_declared: str
    registry_export_sha256: str


@dataclass(frozen=True, slots=True)
class TransferVerification:
    valid: bool
    registry_verification: RegistryVerification
    checkpoint_match: bool
    export_digest_match: bool
    issues: tuple[str, ...]
    warnings: tuple[str, ...]
    external_anchor_authenticated: bool = False
    trusted_timestamp_established: bool = False


def _canonical_json(value: Mapping[str, Any]) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("utf-8")


def export_registry(registry: EvidenceRegistry) -> bytes:
    """Serialize a verified registry into deterministic UTF-8 JSON bytes."""
    verification = registry.verify()
    if not verification.valid:
        raise ExportError("Cannot export an invalid registry: " + "; ".join(verification.issues))
    body = {
        "schema": EXPORT_SCHEMA,
        "event_count": len(registry.events),
        "head_sha256": registry.head_sha256,
        "events": [
            {
                "sequence": event.sequence,
                "event_id": event.event_id,
                "event_type": event.event_type.value,
                "payload": dict(event.payload),
                "previous_sha256": event.previous_sha256,
                "event_sha256": event.event_sha256,
            }
            for event in registry.events
        ],
    }
    return _canonical_json(body)


def import_registry(data: bytes) -> EvidenceRegistry:
    """Parse and fully validate a portable export; never execute embedded data."""
    if not isinstance(data, bytes):
        raise ExportError("Registry export must be bytes.")
    try:
        decoded = data.decode("utf-8")
        body = json.loads(decoded)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ExportError("Registry export is not valid UTF-8 JSON.") from exc
    if not isinstance(body, dict) or set(body) != {"schema", "event_count", "head_sha256", "events"}:
        raise ExportError("Registry export has an invalid top-level structure.")
    if body["schema"] != EXPORT_SCHEMA:
        raise ExportError("Unsupported registry export schema.")
    if not isinstance(body["event_count"], int) or isinstance(body["event_count"], bool):
        raise ExportError("Export event_count must be an integer.")
    if not isinstance(body["events"], list) or body["event_count"] != len(body["events"]):
        raise ExportError("Export event_count does not match the events array.")
    if not isinstance(body["head_sha256"], str) or not _DIGEST_RE.fullmatch(body["head_sha256"]):
        raise ExportError("Export head digest is malformed.")

    events: list[RegistryEvent] = []
    required = {"sequence", "event_id", "event_type", "payload", "previous_sha256", "event_sha256"}
    for index, item in enumerate(body["events"], start=1):
        if not isinstance(item, dict) or set(item) != required:
            raise ExportError(f"Event {index} has an invalid structure.")
        if not isinstance(item["sequence"], int) or isinstance(item["sequence"], bool):
            raise ExportError(f"Event {index} sequence must be an integer.")
        if not isinstance(item["event_id"], str) or not isinstance(item["payload"], dict):
            raise ExportError(f"Event {index} identifier or payload has an invalid type.")
        if not isinstance(item["previous_sha256"], str) or not isinstance(item["event_sha256"], str):
            raise ExportError(f"Event {index} digest fields must be strings.")
        try:
            event_type = EventType(item["event_type"])
        except (ValueError, TypeError) as exc:
            raise ExportError(f"Event {index} has an unsupported event type.") from exc
        events.append(
            RegistryEvent(
                sequence=item["sequence"],
                event_id=item["event_id"],
                event_type=event_type,
                payload=MappingProxyType(dict(item["payload"])),
                previous_sha256=item["previous_sha256"],
                event_sha256=item["event_sha256"],
            )
        )

    verification = verify_registry(events, expected_head_sha256=body["head_sha256"])
    if not verification.valid:
        raise ExportError("Imported registry failed verification: " + "; ".join(verification.issues))
    return EvidenceRegistry(tuple(events))


def create_head_checkpoint(
    registry: EvidenceRegistry,
    *,
    anchor_id: str,
    created_at_utc_declared: str,
) -> HeadCheckpoint:
    """Prepare checkpoint metadata for independent retention by an external custodian."""
    if not anchor_id.strip() or not created_at_utc_declared.strip():
        raise ValueError("Anchor ID and declared checkpoint timestamp are required.")
    verification = registry.verify()
    if not verification.valid:
        raise ValueError("Cannot checkpoint an invalid registry.")
    exported = export_registry(registry)
    return HeadCheckpoint(
        schema=CHECKPOINT_SCHEMA,
        anchor_id=anchor_id,
        event_count=len(registry.events),
        head_sha256=registry.head_sha256,
        created_at_utc_declared=created_at_utc_declared,
        registry_export_sha256=hashlib.sha256(exported).hexdigest(),
    )


def verify_transferred_registry(
    exported_registry: bytes,
    checkpoint: HeadCheckpoint,
) -> TransferVerification:
    """Verify a transferred export against a separately retained checkpoint record."""
    issues: list[str] = []
    try:
        registry = import_registry(exported_registry)
        registry_verification = registry.verify(expected_head_sha256=checkpoint.head_sha256)
    except (ExportError, ValueError) as exc:
        registry_verification = RegistryVerification(
            valid=False,
            event_count=0,
            head_sha256="0" * 64,
            issues=(str(exc),),
            warnings=(),
        )

    if checkpoint.schema != CHECKPOINT_SCHEMA:
        issues.append("Unsupported checkpoint schema.")
    if not checkpoint.anchor_id.strip():
        issues.append("Checkpoint anchor ID is empty.")
    if not checkpoint.created_at_utc_declared.strip():
        issues.append("Checkpoint declared timestamp is empty.")
    if not _DIGEST_RE.fullmatch(checkpoint.head_sha256 or ""):
        issues.append("Checkpoint head digest is malformed.")
    if not _DIGEST_RE.fullmatch(checkpoint.registry_export_sha256 or ""):
        issues.append("Checkpoint export digest is malformed.")

    export_digest = hashlib.sha256(exported_registry).hexdigest()
    export_digest_match = hmac.compare_digest(export_digest, checkpoint.registry_export_sha256)
    if not export_digest_match:
        issues.append("Transferred export digest does not match the checkpoint.")
    checkpoint_match = (
        registry_verification.event_count == checkpoint.event_count
        and hmac.compare_digest(registry_verification.head_sha256, checkpoint.head_sha256)
    )
    if not checkpoint_match:
        issues.append("Transferred registry does not match checkpoint event count and head digest.")
    issues.extend(registry_verification.issues)

    return TransferVerification(
        valid=not issues and registry_verification.valid,
        registry_verification=registry_verification,
        checkpoint_match=checkpoint_match,
        export_digest_match=export_digest_match,
        issues=tuple(dict.fromkeys(issues)),
        warnings=(
            "The checkpoint must be retained independently; storing it beside the export provides no independent anchor.",
            "This module creates and verifies checkpoint records but does not publish or authenticate them.",
            "Declared checkpoint time is not a trusted timestamp.",
            "A digest match does not establish scientific truth, author identity, or immutable storage.",
        ),
        external_anchor_authenticated=False,
        trusted_timestamp_established=False,
    )
