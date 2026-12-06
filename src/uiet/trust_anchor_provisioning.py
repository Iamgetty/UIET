"""STEP-064 externally pinned trust-anchor exports and manifest trust-store derivation.

This module serializes the governed STEP-050 trust-root history, verifies it
against an independently supplied genesis digest, and only then derives the
STEP-063 manifest verifier's active trust pins. It deliberately has no TOFU.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
from typing import Any

from .detached_evidence_manifest import ManifestTrustStore, TrustedSigningKey
from .trust_root_lifecycle import (
    RootHistoryStatus, RootSignature, RootTransitionKind, TrustRootHistory,
    TrustRootPolicy, TrustRootTransition, reconcile_root_histories,
    validate_root_history,
)

SCHEMA = "uiet.governed-trust-history.v1"
MAX_EXPORT_BYTES = 4 * 1024 * 1024


class TrustExportError(ValueError):
    """Malformed, noncanonical, or unsupported trust-history export."""


class TrustProvisioningStatus(str, Enum):
    TRUSTED = "TRUSTED"
    PIN_MISMATCH = "PIN_MISMATCH"
    INVALID_HISTORY = "INVALID_HISTORY"
    INVALID_ENCODING = "INVALID_ENCODING"
    INVALID_SCHEMA = "INVALID_SCHEMA"


@dataclass(frozen=True, slots=True)
class TrustProvisioningResult:
    status: TrustProvisioningStatus
    history: TrustRootHistory | None
    genesis_sha256: str | None
    history_head_sha256: str | None
    issues: tuple[str, ...] = ()


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=True, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, UnicodeError) as exc:
        raise TrustExportError(f"Cannot encode trust history: {exc}") from exc


def _policy_dict(policy: TrustRootPolicy) -> dict[str, Any]:
    return {
        "authority_id": policy.authority_id,
        "epoch": policy.epoch,
        "root_keys": [list(item) for item in policy.root_keys],
        "root_threshold": policy.root_threshold,
        "recovery_keys": [list(item) for item in policy.recovery_keys],
        "recovery_threshold": policy.recovery_threshold,
    }


def _transition_dict(item: TrustRootTransition) -> dict[str, Any]:
    return {
        "schema": item.schema,
        "kind": item.kind.value,
        "authority_id": item.authority_id,
        "sequence": item.sequence,
        "previous_digest": item.previous_digest,
        "old_epoch": item.old_epoch,
        "new_epoch": item.new_epoch,
        "new_root_keys": [list(pair) for pair in item.new_root_keys],
        "new_root_threshold": item.new_root_threshold,
        "new_recovery_keys": [list(pair) for pair in item.new_recovery_keys],
        "new_recovery_threshold": item.new_recovery_threshold,
        "signatures": [
            {"signer_id": sig.signer_id, "signature_hex": sig.signature_hex}
            for sig in item.signatures
        ],
    }


def genesis_digest(policy: TrustRootPolicy) -> str:
    """Digest the canonical genesis policy; distribute this pin out of band."""
    return sha256(_canonical(_policy_dict(policy))).hexdigest()


def serialize_trust_history(history: TrustRootHistory) -> bytes:
    """Export a validated complete history in deterministic canonical JSON."""
    validation = validate_root_history(history)
    if validation.status is not RootHistoryStatus.VALID:
        raise TrustExportError("Cannot export an invalid trust-root history.")
    raw = {
        "schema": SCHEMA,
        "genesis": _policy_dict(history.genesis),
        "transitions": [_transition_dict(item) for item in history.transitions],
    }
    encoded = _canonical(raw)
    if len(encoded) > MAX_EXPORT_BYTES:
        raise TrustExportError("Trust-history export exceeds size limit.")
    return encoded


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise TrustExportError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _policy_from(raw: Any) -> TrustRootPolicy:
    fields = {"authority_id", "epoch", "root_keys", "root_threshold",
              "recovery_keys", "recovery_threshold"}
    if not isinstance(raw, dict) or set(raw) != fields:
        raise TrustExportError("Genesis policy fields mismatch.")
    for name in ("root_keys", "recovery_keys"):
        if not isinstance(raw[name], list) or any(
            not isinstance(pair, list) or len(pair) != 2
            or not all(isinstance(value, str) for value in pair)
            for pair in raw[name]
        ):
            raise TrustExportError(f"{name} must be a list of string pairs.")
    for name in ("epoch", "root_threshold", "recovery_threshold"):
        if not isinstance(raw[name], int) or isinstance(raw[name], bool):
            raise TrustExportError(f"{name} must be an integer.")
    if not isinstance(raw["authority_id"], str):
        raise TrustExportError("authority_id must be a string.")
    try:
        return TrustRootPolicy(
            raw["authority_id"], raw["epoch"],
            tuple(tuple(pair) for pair in raw["root_keys"]),
            raw["root_threshold"],
            tuple(tuple(pair) for pair in raw["recovery_keys"]),
            raw["recovery_threshold"],
        )
    except (TypeError, ValueError) as exc:
        raise TrustExportError(f"Invalid genesis policy: {exc}") from exc


def _transition_from(raw: Any) -> TrustRootTransition:
    fields = {
        "schema", "kind", "authority_id", "sequence", "previous_digest",
        "old_epoch", "new_epoch", "new_root_keys", "new_root_threshold",
        "new_recovery_keys", "new_recovery_threshold", "signatures",
    }
    if not isinstance(raw, dict) or set(raw) != fields:
        raise TrustExportError("Transition fields mismatch.")
    for name in ("new_root_keys", "new_recovery_keys"):
        if not isinstance(raw[name], list) or any(
            not isinstance(pair, list) or len(pair) != 2
            or not all(isinstance(value, str) for value in pair)
            for pair in raw[name]
        ):
            raise TrustExportError(f"{name} must be a list of string pairs.")
    for name in ("sequence", "old_epoch", "new_epoch",
                 "new_root_threshold", "new_recovery_threshold"):
        if not isinstance(raw[name], int) or isinstance(raw[name], bool):
            raise TrustExportError(f"{name} must be an integer.")
    if not isinstance(raw["signatures"], list):
        raise TrustExportError("signatures must be a list.")
    signatures = []
    for sig in raw["signatures"]:
        if not isinstance(sig, dict) or set(sig) != {"signer_id", "signature_hex"}:
            raise TrustExportError("Signature fields mismatch.")
        if not all(isinstance(sig[k], str) for k in ("signer_id", "signature_hex")):
            raise TrustExportError("Signature values must be strings.")
        signatures.append(RootSignature(sig["signer_id"], sig["signature_hex"]))
    if not isinstance(raw["schema"], str) or not isinstance(raw["authority_id"], str):
        raise TrustExportError("Transition schema and authority must be strings.")
    if not isinstance(raw["previous_digest"], str):
        raise TrustExportError("previous_digest must be a string.")
    try:
        kind = RootTransitionKind(raw["kind"])
    except (TypeError, ValueError) as exc:
        raise TrustExportError("Unknown transition kind.") from exc
    return TrustRootTransition(
        raw["schema"], kind, raw["authority_id"], raw["sequence"],
        raw["previous_digest"], raw["old_epoch"], raw["new_epoch"],
        tuple(tuple(pair) for pair in raw["new_root_keys"]),
        raw["new_root_threshold"],
        tuple(tuple(pair) for pair in raw["new_recovery_keys"]),
        raw["new_recovery_threshold"], tuple(signatures),
    )


def deserialize_trust_history(data: bytes) -> TrustRootHistory:
    if not isinstance(data, bytes) or not data or len(data) > MAX_EXPORT_BYTES:
        raise TrustExportError("Trust export must be non-empty bounded bytes.")
    try:
        raw = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_pairs,
                         parse_constant=lambda value: (_ for _ in ()).throw(
                             TrustExportError(f"Invalid JSON constant: {value}")))
    except TrustExportError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TrustExportError(f"Invalid trust export encoding: {exc}") from exc
    if not isinstance(raw, dict) or set(raw) != {"schema", "genesis", "transitions"}:
        raise TrustExportError("Trust export envelope fields mismatch.")
    if raw["schema"] != SCHEMA:
        raise TrustExportError("Unsupported trust export schema.")
    if not isinstance(raw["transitions"], list):
        raise TrustExportError("transitions must be a list.")
    # Canonicality is a property of the received envelope bytes, not of
    # whether its cryptographic history is valid. Keep these failure classes
    # separate so a canonical but tampered chain reaches the replay validator.
    if _canonical(raw) != data:
        raise TrustExportError("Trust export is not canonical.")
    return TrustRootHistory(
        _policy_from(raw["genesis"]),
        tuple(_transition_from(item) for item in raw["transitions"]),
    )


def provision_trust_history(
    data: bytes, *, externally_pinned_genesis_sha256: str | None,
) -> TrustProvisioningResult:
    """Verify an export against an independently supplied pin; never TOFU."""
    if not isinstance(externally_pinned_genesis_sha256, str) or len(
        externally_pinned_genesis_sha256
    ) != 64 or any(c not in "0123456789abcdef" for c in externally_pinned_genesis_sha256):
        return TrustProvisioningResult(
            TrustProvisioningStatus.PIN_MISMATCH, None, None, None,
            ("A valid out-of-band genesis SHA-256 pin is required; trust-on-first-use is disabled.",),
        )
    try:
        history = deserialize_trust_history(data)
    except TrustExportError as exc:
        message = str(exc)
        status = (TrustProvisioningStatus.INVALID_SCHEMA
                  if "schema" in message.lower() else TrustProvisioningStatus.INVALID_ENCODING)
        return TrustProvisioningResult(status, None, None, None, (message,))
    actual = genesis_digest(history.genesis)
    if actual != externally_pinned_genesis_sha256:
        return TrustProvisioningResult(
            TrustProvisioningStatus.PIN_MISMATCH, None, actual, None,
            ("Export genesis does not match the externally provisioned pin.",),
        )
    validation = validate_root_history(history)
    if validation.status is not RootHistoryStatus.VALID:
        return TrustProvisioningResult(
            TrustProvisioningStatus.INVALID_HISTORY, None, actual, None,
            validation.issues,
        )
    head = validation.transition_digests[-1] if validation.transition_digests else actual
    return TrustProvisioningResult(
        TrustProvisioningStatus.TRUSTED, history, actual, head, (),
    )


def manifest_trust_store_from_provisioned_history(
    provisioned: TrustProvisioningResult,
) -> ManifestTrustStore:
    """Derive STEP-063 pins only from a successfully pinned and replayed history."""
    if provisioned.status is not TrustProvisioningStatus.TRUSTED or provisioned.history is None:
        raise ValueError("A successfully provisioned trust history is required.")
    policy = provisioned.history.current_policy
    keys = tuple(
        TrustedSigningKey(policy.authority_id, key_id, public_hex, policy.epoch)
        for key_id, public_hex in policy.root_keys
    )
    return ManifestTrustStore(keys=keys, current_epochs=((policy.authority_id, policy.epoch),))


def compare_provisioned_histories(left: TrustProvisioningResult,
                                  right: TrustProvisioningResult):
    """Compare only two independently pinned, valid histories; preserve forks."""
    if left.status is not TrustProvisioningStatus.TRUSTED or left.history is None:
        raise ValueError("Left history is not independently provisioned.")
    if right.status is not TrustProvisioningStatus.TRUSTED or right.history is None:
        raise ValueError("Right history is not independently provisioned.")
    return reconcile_root_histories(left.history, right.history)
