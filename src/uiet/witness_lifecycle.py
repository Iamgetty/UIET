"""STEP-044 witness key lifecycle, revocation chains, and bounded history checks.

All timestamps are declarations, not trusted timestamps. HMAC is a test
authenticator; shared-secret holders can impersonate the corresponding key.
"""
from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Sequence


def _canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True) + "\\n").encode("utf-8")


def _hex_digest(value: str) -> bool:
    return (isinstance(value, str) and len(value) == 64
            and all(c in "0123456789abcdef" for c in value))


class KeyLifecycle(str, Enum):
    ACTIVE = "ACTIVE"
    RETIRED = "RETIRED"
    REVOKED = "REVOKED"
    COMPROMISED = "COMPROMISED"


class HistoricalValidity(str, Enum):
    VALID_UNDER_CURRENT_RECORD = "VALID_UNDER_CURRENT_RECORD"
    CLAIMED_PRE_COMPROMISE = "CLAIMED_PRE_COMPROMISE"
    CLAIMED_POST_COMPROMISE = "CLAIMED_POST_COMPROMISE"
    INDETERMINATE_COMPROMISE_TIME_UNKNOWN = "INDETERMINATE_COMPROMISE_TIME_UNKNOWN"
    INVALID_KEY_STATE = "INVALID_KEY_STATE"
    INVALID_SIGNATURE = "INVALID_SIGNATURE"


class RevocationStatus(str, Enum):
    ACCEPTED_INITIAL = "ACCEPTED_INITIAL"
    ACCEPTED_ADVANCED = "ACCEPTED_ADVANCED"
    REPEATED = "REPEATED"
    FORK_DETECTED = "FORK_DETECTED"
    ROLLBACK_DETECTED = "ROLLBACK_DETECTED"
    GAP_OR_BAD_PREDECESSOR = "GAP_OR_BAD_PREDECESSOR"
    INVALID_QUORUM = "INVALID_QUORUM"


@dataclass(frozen=True, slots=True)
class KeyRecord:
    witness_id: str
    key_id: str
    epoch: int
    lifecycle: KeyLifecycle = KeyLifecycle.ACTIVE
    compromise_time_declared: str | None = None


@dataclass(frozen=True, slots=True)
class KeySignature:
    key_id: str
    signature_hex: str


class HMACKey:
    """Test-only key authenticator. This is not asymmetric identity proof."""
    def __init__(self, key_id: str, secret: bytes) -> None:
        if not key_id.strip() or not isinstance(secret, bytes) or len(secret) < 32:
            raise ValueError("A key ID and at least 32 secret bytes are required.")
        self.key_id, self._secret = key_id, secret

    def sign(self, payload: bytes) -> KeySignature:
        return KeySignature(self.key_id, hmac.new(
            self._secret, payload, hashlib.sha256).hexdigest())

    def verify(self, payload: bytes, signature: KeySignature) -> bool:
        if (not isinstance(signature, KeySignature) or signature.key_id != self.key_id
                or not _hex_digest(signature.signature_hex)):
            return False
        return hmac.compare_digest(self.sign(payload).signature_hex,
                                   signature.signature_hex)


@dataclass(frozen=True, slots=True)
class KeyTransition:
    schema: str
    witness_id: str
    old_key_id: str
    new_key_id: str
    old_epoch: int
    new_epoch: int
    old_key_signature: KeySignature
    new_key_confirmation: KeySignature


def _transition_payload(t: KeyTransition) -> bytes:
    return _canonical({"schema": t.schema, "witness_id": t.witness_id,
        "old_key_id": t.old_key_id, "new_key_id": t.new_key_id,
        "old_epoch": t.old_epoch, "new_epoch": t.new_epoch})


def create_key_transition(witness_id: str, old_key: HMACKey,
                          new_key: HMACKey, old_epoch: int) -> KeyTransition:
    unsigned = KeyTransition("uiet.key-transition.v1", witness_id,
        old_key.key_id, new_key.key_id, old_epoch, old_epoch + 1,
        KeySignature(old_key.key_id, ""), KeySignature(new_key.key_id, ""))
    payload = _transition_payload(unsigned)
    return KeyTransition(unsigned.schema, witness_id, old_key.key_id,
        new_key.key_id, old_epoch, old_epoch + 1,
        old_key.sign(payload), new_key.sign(payload))


def verify_key_transition(transition: KeyTransition, *,
                          old_key: HMACKey, new_key: HMACKey,
                          current: KeyRecord) -> bool:
    if (transition.schema != "uiet.key-transition.v1"
        or transition.witness_id != current.witness_id
        or transition.old_key_id != current.key_id
        or transition.new_key_id != new_key.key_id
        or transition.old_epoch != current.epoch
        or transition.new_epoch != current.epoch + 1
        or current.lifecycle is not KeyLifecycle.ACTIVE
        or old_key.key_id != current.key_id):
        return False
    payload = _transition_payload(transition)
    return (old_key.verify(payload, transition.old_key_signature)
            and new_key.verify(payload, transition.new_key_confirmation))


@dataclass(frozen=True, slots=True)
class RevocationStatement:
    schema: str
    authority_id: str
    sequence: int
    previous_digest: str | None
    revoked_key_ids: tuple[str, ...]
    compromised_key_ids: tuple[str, ...]
    compromise_times_declared: tuple[tuple[str, str | None], ...]
    signatures: tuple[KeySignature, ...] = ()


def _revocation_payload(s: RevocationStatement) -> bytes:
    return _canonical({"schema": s.schema, "authority_id": s.authority_id,
        "sequence": s.sequence, "previous_digest": s.previous_digest,
        "revoked_key_ids": list(s.revoked_key_ids),
        "compromised_key_ids": list(s.compromised_key_ids),
        "compromise_times_declared": [list(x) for x in s.compromise_times_declared]})


def revocation_digest(statement: RevocationStatement) -> str:
    return hashlib.sha256(_revocation_payload(statement)).hexdigest()


def sign_revocation(statement: RevocationStatement,
                    signers: Sequence[HMACKey]) -> RevocationStatement:
    payload = _revocation_payload(statement)
    signatures = tuple(s.sign(payload) for s in signers)
    return RevocationStatement(statement.schema, statement.authority_id,
        statement.sequence, statement.previous_digest, statement.revoked_key_ids,
        statement.compromised_key_ids, statement.compromise_times_declared,
        signatures)


@dataclass(frozen=True, slots=True)
class RevocationView:
    authority_id: str
    sequence: int = 0
    digest: str | None = None
    revoked_key_ids: frozenset[str] = frozenset()
    compromised_key_ids: frozenset[str] = frozenset()
    compromise_times_declared: tuple[tuple[str, str | None], ...] = ()


@dataclass(frozen=True, slots=True)
class RevocationResult:
    status: RevocationStatus
    view: RevocationView
    valid_signer_ids: tuple[str, ...]
    issues: tuple[str, ...]
    central_authority_required: bool = False
    trusted_timestamp_established: bool = False


def observe_revocation(view: RevocationView, statement: RevocationStatement, *,
                       trusted_signers: Mapping[str, HMACKey],
                       quorum: int) -> RevocationResult:
    payload = _revocation_payload(statement)
    valid = []
    seen = set()
    for signature in statement.signatures:
        key_id = signature.key_id
        if key_id in seen:
            continue
        seen.add(key_id)
        key = trusted_signers.get(key_id)
        if key and key.verify(payload, signature):
            valid.append(key_id)
    if quorum < 1 or quorum > len(trusted_signers) or len(valid) < quorum:
        return RevocationResult(RevocationStatus.INVALID_QUORUM, view,
            tuple(valid), ("Revocation signer quorum was not met.",))
    if (statement.schema != "uiet.revocation.v1" or not statement.authority_id.strip()
        or statement.sequence < 1
        or (statement.previous_digest is not None and not _hex_digest(statement.previous_digest))
        or len(set(statement.revoked_key_ids)) != len(statement.revoked_key_ids)
        or len(set(statement.compromised_key_ids)) != len(statement.compromised_key_ids)):
        return RevocationResult(RevocationStatus.GAP_OR_BAD_PREDECESSOR, view,
            tuple(valid), ("Revocation statement structure is invalid.",))
    digest = revocation_digest(statement)
    if view.sequence and statement.authority_id != view.authority_id:
        return RevocationResult(RevocationStatus.GAP_OR_BAD_PREDECESSOR, view,
            tuple(valid), ("Statement belongs to a different revocation history.",))
    if statement.sequence < view.sequence:
        status = RevocationStatus.ROLLBACK_DETECTED
    elif statement.sequence == view.sequence:
        status = (RevocationStatus.REPEATED if digest == view.digest
                  else RevocationStatus.FORK_DETECTED)
    elif statement.sequence != view.sequence + 1 or statement.previous_digest != view.digest:
        status = RevocationStatus.GAP_OR_BAD_PREDECESSOR
    else:
        updated = RevocationView(statement.authority_id, statement.sequence, digest,
            view.revoked_key_ids | frozenset(statement.revoked_key_ids),
            view.compromised_key_ids | frozenset(statement.compromised_key_ids),
            tuple(sorted(dict(view.compromise_times_declared +
                              statement.compromise_times_declared).items())))
        return RevocationResult(
            RevocationStatus.ACCEPTED_INITIAL if view.sequence == 0
            else RevocationStatus.ACCEPTED_ADVANCED,
            updated, tuple(valid), ())
    return RevocationResult(status, view, tuple(valid),
        ("Client view was not changed; conflicting, stale, or non-contiguous history.",))


def assess_historical_signature(*, key: KeyRecord, signature_valid: bool,
                                signed_at_declared: str | None,
                                revocation_view: RevocationView) -> HistoricalValidity:
    """Compare declared times only; never upgrades them to trusted time evidence."""
    if not signature_valid:
        return HistoricalValidity.INVALID_SIGNATURE
    if key.key_id in revocation_view.revoked_key_ids:
        return HistoricalValidity.INVALID_KEY_STATE
    compromised = key.key_id in revocation_view.compromised_key_ids
    if not compromised and key.lifecycle not in (KeyLifecycle.REVOKED, KeyLifecycle.COMPROMISED):
        return HistoricalValidity.VALID_UNDER_CURRENT_RECORD
    times = dict(revocation_view.compromise_times_declared)
    compromise_time = times.get(key.key_id) or key.compromise_time_declared
    if not compromise_time or not signed_at_declared:
        return HistoricalValidity.INDETERMINATE_COMPROMISE_TIME_UNKNOWN
    if signed_at_declared < compromise_time:
        return HistoricalValidity.CLAIMED_PRE_COMPROMISE
    return HistoricalValidity.CLAIMED_POST_COMPROMISE
