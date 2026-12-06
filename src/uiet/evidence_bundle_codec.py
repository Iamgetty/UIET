"""STEP-062 canonical serialization and independent verification for evidence bundles.

The verifier recomputes the digest from supplied bytes and re-runs the STEP-061
metadata audit. It does not authenticate the origin, timestamp, external anchor,
or truth of the bytes.
"""
from __future__ import annotations

from dataclasses import fields
from hashlib import sha256
from enum import Enum
import json
from typing import Any

from .experiment_evidence import (
    ArtifactKind, CustodyEvent, CustodyEventKind, DependencyRecord,
    EvidenceArtifact, EvidenceRole, ExperimentEvidenceBundle,
    TrialEvidenceRecord, assess_experiment_evidence,
)

SCHEMA = "uiet.experiment-evidence.v1"
MAX_BUNDLE_BYTES = 16 * 1024 * 1024


class EvidenceBundleFormatError(ValueError):
    """Raised when an evidence bundle is malformed or non-canonical."""


def _encode(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if hasattr(value, "__dataclass_fields__"):
        return {field.name: _encode(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, tuple):
        return [_encode(item) for item in value]
    if isinstance(value, list):
        return [_encode(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _encode(item) for key, item in value.items()}
    return value


def _canonical_json(value: Any) -> bytes:
    try:
        return json.dumps(
            value, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeError) as exc:
        raise EvidenceBundleFormatError(f"Cannot encode canonical JSON: {exc}") from exc


def serialize_evidence_bundle(bundle: ExperimentEvidenceBundle) -> bytes:
    """Serialize a bundle using a versioned, deterministic UTF-8 JSON envelope."""
    envelope = {"schema": SCHEMA, "bundle": _encode(bundle)}
    payload = _canonical_json(envelope)
    if len(payload) > MAX_BUNDLE_BYTES:
        raise EvidenceBundleFormatError("Evidence bundle exceeds the maximum size.")
    return payload


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceBundleFormatError(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _expect_keys(value: Any, expected: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise EvidenceBundleFormatError(f"{label} must be a JSON object.")
    actual = set(value)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise EvidenceBundleFormatError(
            f"{label} fields mismatch; missing={missing}, extra={extra}."
        )
    return value


def _str(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise EvidenceBundleFormatError(f"{label} must be a string.")
    return value


def _strings(value: Any, label: str) -> tuple[str, ...]:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise EvidenceBundleFormatError(f"{label} must be an array of strings.")
    return tuple(value)


def _enum(enum_type: type[Enum], value: Any, label: str) -> Any:
    try:
        return enum_type(_str(value, label))
    except ValueError as exc:
        raise EvidenceBundleFormatError(f"Unknown {label}: {value!r}.") from exc


def _record_list(value: Any, label: str) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise EvidenceBundleFormatError(f"{label} must be an array.")
    if any(not isinstance(item, dict) for item in value):
        raise EvidenceBundleFormatError(f"Every {label} item must be an object.")
    return value


def deserialize_evidence_bundle(payload: bytes) -> ExperimentEvidenceBundle:
    """Parse only the exact canonical schema; reject duplicate keys and coercions."""
    if not isinstance(payload, bytes):
        raise EvidenceBundleFormatError("Payload must be bytes.")
    if not payload or len(payload) > MAX_BUNDLE_BYTES:
        raise EvidenceBundleFormatError("Payload is empty or exceeds the maximum size.")
    try:
        text = payload.decode("utf-8", errors="strict")
        envelope = json.loads(
            text, object_pairs_hook=_unique_object,
            parse_constant=lambda token: (_ for _ in ()).throw(
                EvidenceBundleFormatError(f"Invalid JSON numeric constant: {token}")
            ),
        )
    except EvidenceBundleFormatError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceBundleFormatError(f"Invalid UTF-8 JSON payload: {exc}") from exc
    envelope = _expect_keys(envelope, {"schema", "bundle"}, "Envelope")
    if envelope["schema"] != SCHEMA:
        raise EvidenceBundleFormatError("Unsupported evidence-bundle schema version.")
    raw = _expect_keys(envelope["bundle"], {field.name for field in fields(ExperimentEvidenceBundle)}, "Bundle")
    trial_fields = {field.name for field in fields(TrialEvidenceRecord)}
    artifact_fields = {field.name for field in fields(EvidenceArtifact)}
    event_fields = {field.name for field in fields(CustodyEvent)}
    dependency_fields = {field.name for field in fields(DependencyRecord)}
    bundle_fields = {field.name for field in fields(ExperimentEvidenceBundle)}
    trials = []
    for item in _record_list(raw.get("trials"), "trials"):
        item = _expect_keys(item, trial_fields, "Trial")
        trials.append(TrialEvidenceRecord(
            trial_ref=_str(item["trial_ref"], "trial_ref"),
            identity_token_ref=_str(item["identity_token_ref"], "identity_token_ref"),
            query_ref=_str(item["query_ref"], "query_ref"),
            assignment_commitment_ref=_str(item["assignment_commitment_ref"], "assignment_commitment_ref"),
            response=_str(item["response"], "response"),
            output_artifact_ref=_str(item["output_artifact_ref"], "output_artifact_ref"),
            output_sha256=_str(item["output_sha256"], "output_sha256"),
            recorded_at_utc=_str(item["recorded_at_utc"], "recorded_at_utc"),
            provenance_refs=_strings(item["provenance_refs"], "provenance_refs"),
            deviations=_strings(item["deviations"], "deviations"),
        ))
    artifacts = []
    for item in _record_list(raw.get("artifacts"), "artifacts"):
        item = _expect_keys(item, artifact_fields, "Artifact")
        if not isinstance(item["created_sequence"], int) or isinstance(item["created_sequence"], bool):
            raise EvidenceBundleFormatError("created_sequence must be an integer.")
        if not isinstance(item["declared_sealed"], bool):
            raise EvidenceBundleFormatError("declared_sealed must be a boolean.")
        artifacts.append(EvidenceArtifact(
            artifact_ref=_str(item["artifact_ref"], "artifact_ref"),
            trial_ref=_str(item["trial_ref"], "trial_ref"),
            kind=_enum(ArtifactKind, item["kind"], "artifact kind"),
            sha256=_str(item["sha256"], "artifact sha256"),
            created_sequence=item["created_sequence"],
            created_at_utc=_str(item["created_at_utc"], "created_at_utc"),
            producer_role=_enum(EvidenceRole, item["producer_role"], "producer role"),
            evidence_refs=_strings(item["evidence_refs"], "artifact evidence_refs"),
            declared_sealed=item["declared_sealed"],
        ))
    events = []
    for item in _record_list(raw.get("custody_events"), "custody_events"):
        item = _expect_keys(item, event_fields, "Custody event")
        if not isinstance(item["sequence"], int) or isinstance(item["sequence"], bool):
            raise EvidenceBundleFormatError("Custody event sequence must be an integer.")
        events.append(CustodyEvent(
            event_ref=_str(item["event_ref"], "event_ref"),
            artifact_ref=_str(item["artifact_ref"], "artifact_ref"),
            sequence=item["sequence"],
            actor_ref=_str(item["actor_ref"], "actor_ref"),
            actor_role=_enum(EvidenceRole, item["actor_role"], "actor role"),
            kind=_enum(CustodyEventKind, item["kind"], "custody event kind"),
            occurred_at_utc=_str(item["occurred_at_utc"], "occurred_at_utc"),
            clock_source_ref=_str(item["clock_source_ref"], "clock_source_ref"),
            predecessor_event_ref=_str(item["predecessor_event_ref"], "predecessor_event_ref"),
            evidence_ref=_str(item["evidence_ref"], "evidence_ref"),
            sha256=_str(item["sha256"], "event sha256"),
        ))
    dependencies = []
    for item in _record_list(raw.get("dependencies"), "dependencies"):
        item = _expect_keys(item, dependency_fields, "Dependency")
        dependencies.append(DependencyRecord(
            dependency_ref=_str(item["dependency_ref"], "dependency_ref"),
            description=_str(item["description"], "description"),
            dependencies=_strings(item["dependencies"], "dependencies"),
            evidence_refs=_strings(item["evidence_refs"], "dependency evidence_refs"),
        ))
    role_assignments = raw["role_assignments"]
    if not isinstance(role_assignments, list):
        raise EvidenceBundleFormatError("role_assignments must be an array.")
    roles = []
    for pair in role_assignments:
        if not isinstance(pair, list) or len(pair) != 2:
            raise EvidenceBundleFormatError("Each role assignment must be a two-item array.")
        roles.append((_enum(EvidenceRole, pair[0], "role assignment"), _str(pair[1], "role actor")))
    if not isinstance(raw["channel_inventory_complete_claimed"], bool):
        raise EvidenceBundleFormatError("channel_inventory_complete_claimed must be a boolean.")
    return ExperimentEvidenceBundle(
        bundle_ref=_str(raw["bundle_ref"], "bundle_ref"),
        trials=tuple(trials), artifacts=tuple(artifacts),
        custody_events=tuple(events), dependencies=tuple(dependencies),
        role_assignments=tuple(roles),
        assignment_key_custodian_ref=_str(raw["assignment_key_custodian_ref"], "assignment_key_custodian_ref"),
        key_reveal_at_utc=_str(raw["key_reveal_at_utc"], "key_reveal_at_utc"),
        protocol_ref=_str(raw["protocol_ref"], "protocol_ref"),
        frozen_analysis_ref=_str(raw["frozen_analysis_ref"], "frozen_analysis_ref"),
        randomization_protocol_ref=_str(raw["randomization_protocol_ref"], "randomization_protocol_ref"),
        independent_reviewer_ref=_str(raw["independent_reviewer_ref"], "independent_reviewer_ref"),
        leakage_audit_ref=_str(raw["leakage_audit_ref"], "leakage_audit_ref"),
        clock_source_refs=_strings(raw["clock_source_refs"], "clock_source_refs"),
        channel_inventory_complete_claimed=raw["channel_inventory_complete_claimed"],
        external_anchor_refs=_strings(raw["external_anchor_refs"], "external_anchor_refs"),
        external_evidence_refs=_strings(raw["external_evidence_refs"], "external_evidence_refs"),
    )


def verify_evidence_bundle(payload: bytes) -> "EvidenceBundleVerification":
    """Independently recompute payload digest, enforce canonical form, and audit metadata."""
    payload_digest = sha256(payload).hexdigest() if isinstance(payload, bytes) else ""
    try:
        bundle = deserialize_evidence_bundle(payload)
        canonical = serialize_evidence_bundle(bundle)
        if canonical != payload:
            raise EvidenceBundleFormatError("Payload is valid JSON but not in canonical byte form.")
        assessment = assess_experiment_evidence(bundle)
        return EvidenceBundleVerification(
            valid=True, payload_sha256=payload_digest,
            schema_version=SCHEMA, blockers=assessment.blockers,
            warnings=assessment.warnings,
            scientific_truth_established=False,
            primary_trial_authorized=False,
        )
    except (EvidenceBundleFormatError, TypeError, ValueError) as exc:
        return EvidenceBundleVerification(
            valid=False, payload_sha256=payload_digest,
            schema_version="", blockers=(str(exc),), warnings=(),
            scientific_truth_established=False,
            primary_trial_authorized=False,
        )


from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class EvidenceBundleVerification:
    valid: bool
    payload_sha256: str
    schema_version: str
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    scientific_truth_established: bool = False
    primary_trial_authorized: bool = False
