"""STEP-039 anchor-provider contract and authenticated checkpoint history.

The in-memory provider is a deterministic test double, not an independent
production trust boundary. HMAC authenticity depends on secret-key custody.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
from dataclasses import dataclass
from typing import Protocol, Sequence

from .evidence_transfer import CHECKPOINT_SCHEMA, HeadCheckpoint

_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")


class AnchorError(ValueError):
    """Raised when an anchor operation violates integrity or continuity rules."""


@dataclass(frozen=True, slots=True)
class SignedCheckpoint:
    checkpoint: HeadCheckpoint
    signature_algorithm: str
    key_id: str
    signature_hex: str


class CheckpointAuthenticator(Protocol):
    def sign(self, checkpoint: HeadCheckpoint) -> SignedCheckpoint: ...
    def verify(self, signed: SignedCheckpoint) -> bool: ...


class AnchorProvider(Protocol):
    """Minimal persistence contract expected of an independently operated provider."""

    def publish(self, signed: SignedCheckpoint) -> None: ...
    def latest(self, anchor_id: str) -> SignedCheckpoint | None: ...
    def history(self, anchor_id: str) -> tuple[SignedCheckpoint, ...]: ...


def _checkpoint_bytes(checkpoint: HeadCheckpoint) -> bytes:
    body = {
        "schema": checkpoint.schema,
        "anchor_id": checkpoint.anchor_id,
        "event_count": checkpoint.event_count,
        "head_sha256": checkpoint.head_sha256,
        "created_at_utc_declared": checkpoint.created_at_utc_declared,
        "registry_export_sha256": checkpoint.registry_export_sha256,
    }
    return (json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("utf-8")


class HMACCheckpointAuthenticator:
    """HMAC-SHA256 authenticator; shared-secret identity is not public-key identity."""

    def __init__(self, *, key_id: str, secret: bytes) -> None:
        if not key_id.strip() or not isinstance(secret, bytes) or len(secret) < 32:
            raise ValueError("A non-empty key ID and at least 32 secret bytes are required.")
        self._key_id = key_id
        self._secret = secret

    def sign(self, checkpoint: HeadCheckpoint) -> SignedCheckpoint:
        if not _valid_checkpoint(checkpoint):
            raise AnchorError("Cannot sign an invalid checkpoint.")
        signature = hmac.new(self._secret, _checkpoint_bytes(checkpoint), hashlib.sha256).hexdigest()
        return SignedCheckpoint(checkpoint, "HMAC-SHA256", self._key_id, signature)

    def verify(self, signed: SignedCheckpoint) -> bool:
        if not isinstance(signed, SignedCheckpoint) or not _valid_checkpoint(signed.checkpoint):
            return False
        if signed.signature_algorithm != "HMAC-SHA256" or signed.key_id != self._key_id:
            return False
        if not _DIGEST_RE.fullmatch(signed.signature_hex or ""):
            return False
        expected = hmac.new(self._secret, _checkpoint_bytes(signed.checkpoint), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signed.signature_hex)


def _valid_checkpoint(checkpoint: HeadCheckpoint) -> bool:
    return (
        isinstance(checkpoint, HeadCheckpoint)
        and checkpoint.schema == CHECKPOINT_SCHEMA
        and bool(checkpoint.anchor_id.strip())
        and isinstance(checkpoint.event_count, int)
        and not isinstance(checkpoint.event_count, bool)
        and checkpoint.event_count >= 0
        and bool(checkpoint.created_at_utc_declared.strip())
        and bool(_DIGEST_RE.fullmatch(checkpoint.head_sha256 or ""))
        and bool(_DIGEST_RE.fullmatch(checkpoint.registry_export_sha256 or ""))
    )


class InMemoryAnchorProvider:
    """Test-only provider enforcing signature checks and monotonic checkpoint history."""

    def __init__(self, authenticator: CheckpointAuthenticator) -> None:
        self._authenticator = authenticator
        self._records: dict[str, list[SignedCheckpoint]] = {}

    def publish(self, signed: SignedCheckpoint) -> None:
        if not self._authenticator.verify(signed):
            raise AnchorError("Checkpoint signature is invalid or uses an untrusted key.")
        checkpoint = signed.checkpoint
        records = self._records.setdefault(checkpoint.anchor_id, [])
        if records:
            previous = records[-1].checkpoint
            if checkpoint.event_count < previous.event_count:
                raise AnchorError("Checkpoint rollback rejected: event count decreased.")
            if checkpoint.event_count == previous.event_count:
                if checkpoint == previous:
                    return
                raise AnchorError("Conflicting checkpoint for an already anchored event count.")
        records.append(signed)

    def latest(self, anchor_id: str) -> SignedCheckpoint | None:
        records = self._records.get(anchor_id, [])
        return records[-1] if records else None

    def history(self, anchor_id: str) -> tuple[SignedCheckpoint, ...]:
        return tuple(self._records.get(anchor_id, ()))


@dataclass(frozen=True, slots=True)
class AnchorVerification:
    valid: bool
    latest_event_count: int | None
    checkpoint_count: int
    issues: tuple[str, ...]
    warnings: tuple[str, ...]
    provider_independence_established: bool = False
    trusted_timestamp_established: bool = False


def verify_anchor_history(
    provider: AnchorProvider,
    *,
    anchor_id: str,
    authenticator: CheckpointAuthenticator,
) -> AnchorVerification:
    """Validate every retained checkpoint and strict monotonicity of its history."""
    issues: list[str] = []
    if not anchor_id.strip():
        issues.append("Anchor ID is empty.")
        history: tuple[SignedCheckpoint, ...] = ()
    else:
        history = provider.history(anchor_id)

    previous_count = -1
    previous_checkpoint: HeadCheckpoint | None = None
    for index, signed in enumerate(history, start=1):
        if not authenticator.verify(signed):
            issues.append(f"Checkpoint {index} has an invalid signature.")
            continue
        cp = signed.checkpoint
        if cp.anchor_id != anchor_id:
            issues.append(f"Checkpoint {index} belongs to a different anchor.")
        if cp.event_count <= previous_count:
            issues.append(f"Checkpoint {index} does not advance the anchored event count.")
        if previous_checkpoint is not None and cp.event_count == previous_checkpoint.event_count and cp != previous_checkpoint:
            issues.append(f"Checkpoint {index} conflicts with an earlier checkpoint.")
        previous_count = cp.event_count
        previous_checkpoint = cp

    latest = provider.latest(anchor_id) if anchor_id.strip() else None
    if history and (latest is None or latest != history[-1]):
        issues.append("Provider latest checkpoint does not match the end of retained history.")
    if not history and latest is not None:
        issues.append("Provider latest checkpoint exists but history is empty.")

    return AnchorVerification(
        valid=not issues,
        latest_event_count=latest.checkpoint.event_count if latest else None,
        checkpoint_count=len(history),
        issues=tuple(issues),
        warnings=(
            "HMAC authenticates possession of a shared secret, not a unique real-world provider identity.",
            "The in-memory provider is not independent storage and loses all records when its process ends.",
            "A provider that can rewrite both history and keys can fabricate a new consistent history.",
            "Declared checkpoint times are not trusted timestamps.",
        ),
        provider_independence_established=False,
        trusted_timestamp_established=False,
    )
