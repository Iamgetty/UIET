"""STEP-052: separate cryptographic, identity, and information continuity.

This module records asserted transitions. A verified signature authenticates a
statement under configured keys; it does not prove metaphysical identity.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, replace\nfrom cryptography.hazmat.primitives import serialization
from enum import Enum
from typing import Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from .asymmetric_identity import Ed25519Credential, public_key_hex
from .trust_root_lifecycle import TrustRootHistory, RootHistoryStatus, validate_root_history


def _canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\\n").encode("utf-8")


def _valid_hex(value: str, size: int) -> bool:
    return isinstance(value, str) and len(value) == size * 2 and all(c in "0123456789abcdef" for c in value)


class TransitionKind(str, Enum):
    KEY_ROTATION = "KEY_ROTATION"
    AUTHORITY_SUCCESSION = "AUTHORITY_SUCCESSION"
    IDENTITY_REAFFIRMATION = "IDENTITY_REAFFIRMATION"
    INFORMATION_TRANSFORMATION = "INFORMATION_TRANSFORMATION"


class ContinuityStatus(str, Enum):
    VERIFIED = "VERIFIED"
    INVALID_ROOT_HISTORY = "INVALID_ROOT_HISTORY"
    UNKNOWN_ROOT_EPOCH = "UNKNOWN_ROOT_EPOCH"
    UNKNOWN_ROOT_KEY = "UNKNOWN_ROOT_KEY"
    INVALID_AUTHORITY_SIGNATURE = "INVALID_AUTHORITY_SIGNATURE"
    INVALID_PREDECESSOR_SIGNATURE = "INVALID_PREDECESSOR_SIGNATURE"
    INVALID_SUCCESSOR_CONFIRMATION = "INVALID_SUCCESSOR_CONFIRMATION"
    INVALID_TRANSITION = "INVALID_TRANSITION"
    IDENTITY_CONFLICT = "IDENTITY_CONFLICT"
    INFORMATION_LINEAGE_UNVERIFIED = "INFORMATION_LINEAGE_UNVERIFIED"


@dataclass(frozen=True, slots=True)
class IdentityTransition:
    transition_id: str
    kind: TransitionKind
    identity_id: str
    sequence: int
    previous_transition_sha256: str
    authority_id: str
    root_epoch: int
    root_key_id: str
    predecessor_peer_id: str
    predecessor_key_id: str
    predecessor_epoch: int
    predecessor_public_key_hex: str
    successor_peer_id: str
    successor_key_id: str
    successor_epoch: int
    successor_public_key_hex: str
    successor_authority_id: str | None
    successor_root_epoch: int | None
    successor_root_key_id: str | None
    information_predecessor_sha256: str | None
    information_successor_sha256: str | None
    transformation_claim: str | None
    predecessor_signature_hex: str
    successor_confirmation_hex: str
    authority_signature_hex: str
    successor_authority_signature_hex: str | None = None


@dataclass(frozen=True, slots=True)
class ContinuityRecord:
    identity_id: str
    sequence: int
    transition_sha256: str
    cryptographic_continuity: bool
    identity_continuity: bool
    information_lineage: bool
    status: ContinuityStatus


@dataclass(frozen=True, slots=True)
class ContinuityRegistry:
    events: tuple[IdentityTransition, ...] = ()
    records: tuple[ContinuityRecord, ...] = ()

    @property
    def head_sha256(self) -> str:
        return _event_digest(self.events[-1]) if self.events else "0" * 64


@dataclass(frozen=True, slots=True)
class TransitionVerification:
    status: ContinuityStatus
    cryptographic_continuity: bool = False
    identity_continuity: bool = False
    information_lineage: bool = False
    transition_sha256: str | None = None


def transition_payload(t: IdentityTransition) -> bytes:
    return _canonical({
        "schema": "uiet.identity-transition.v1",
        "transition_id": t.transition_id,
        "kind": t.kind.value,
        "identity_id": t.identity_id,
        "sequence": t.sequence,
        "previous_transition_sha256": t.previous_transition_sha256,
        "authority_id": t.authority_id,
        "root_epoch": t.root_epoch,
        "root_key_id": t.root_key_id,
        "predecessor_peer_id": t.predecessor_peer_id,
        "predecessor_key_id": t.predecessor_key_id,
        "predecessor_epoch": t.predecessor_epoch,
        "predecessor_public_key_hex": t.predecessor_public_key_hex,
        "successor_peer_id": t.successor_peer_id,
        "successor_key_id": t.successor_key_id,
        "successor_epoch": t.successor_epoch,
        "successor_public_key_hex": t.successor_public_key_hex,
        "successor_authority_id": t.successor_authority_id,
        "successor_root_epoch": t.successor_root_epoch,
        "successor_root_key_id": t.successor_root_key_id,
        "information_predecessor_sha256": t.information_predecessor_sha256,
        "information_successor_sha256": t.information_successor_sha256,
        "transformation_claim": t.transformation_claim,
    })


def _event_digest(t: IdentityTransition) -> str:
    return hashlib.sha256(_canonical({
        "payload_sha256": hashlib.sha256(transition_payload(t)).hexdigest(),
        "predecessor_signature_hex": t.predecessor_signature_hex,
        "successor_confirmation_hex": t.successor_confirmation_hex,
        "authority_signature_hex": t.authority_signature_hex,
        "successor_authority_signature_hex": t.successor_authority_signature_hex,
    })).hexdigest()


def sign_identity_transition(
    *, kind: TransitionKind, identity_id: str, sequence: int,
    previous_transition_sha256: str, authority_id: str, root_epoch: int,
    root_key_id: str, predecessor: Ed25519Credential,
    predecessor_private_key: Ed25519PrivateKey,
    successor: Ed25519Credential, successor_private_key: Ed25519PrivateKey,
    authority_private_key: Ed25519PrivateKey,
    information_predecessor_sha256: str | None = None,
    information_successor_sha256: str | None = None,
    transformation_claim: str | None = None,
    successor_authority_id: str | None = None,
    successor_root_epoch: int | None = None,
    successor_root_key_id: str | None = None,
    successor_authority_private_key: Ed25519PrivateKey | None = None,
) -> IdentityTransition:
    """Create a fully signed statement; it does not decide whether the claim is true."""
    if predecessor_private_key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex() != predecessor.public_key_hex:
        raise ValueError("Predecessor private key does not match its credential.")
    if successor_private_key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex() != successor.public_key_hex:
        raise ValueError("Successor private key does not match its credential.")
    if authority_private_key is None or not identity_id.strip():
        raise ValueError("An identity ID and authority signer are required.")
    if sequence < 1 or not _valid_hex(previous_transition_sha256, 32):
        raise ValueError("Positive sequence and predecessor digest are required.")
    if kind is TransitionKind.KEY_ROTATION:
        if predecessor.peer_id != successor.peer_id or successor.epoch != predecessor.epoch + 1:
            raise ValueError("Key rotation must preserve peer ID and advance one key epoch.")
    if kind is TransitionKind.AUTHORITY_SUCCESSION:
        if not successor_authority_id or successor_authority_private_key is None:
            raise ValueError("Authority succession requires successor authority authorization.")
        if not successor_root_key_id or successor_root_epoch is None:
            raise ValueError("Successor authority root coordinates are required.")
    if kind is TransitionKind.INFORMATION_TRANSFORMATION:
        if not information_predecessor_sha256 or not information_successor_sha256 or not transformation_claim:
            raise ValueError("Information transformation requires both digests and a declared transformation.")
    unsigned = IdentityTransition(
        transition_id=hashlib.sha256(_canonical([identity_id, sequence, kind.value, previous_transition_sha256])).hexdigest(),
        kind=kind, identity_id=identity_id, sequence=sequence,
        previous_transition_sha256=previous_transition_sha256,
        authority_id=authority_id, root_epoch=root_epoch, root_key_id=root_key_id,
        predecessor_peer_id=predecessor.peer_id, predecessor_key_id=predecessor.key_id,
        predecessor_epoch=predecessor.epoch, predecessor_public_key_hex=predecessor.public_key_hex,
        successor_peer_id=successor.peer_id, successor_key_id=successor.key_id,
        successor_epoch=successor.epoch, successor_public_key_hex=successor.public_key_hex,
        successor_authority_id=successor_authority_id, successor_root_epoch=successor_root_epoch,
        successor_root_key_id=successor_root_key_id,
        information_predecessor_sha256=information_predecessor_sha256,
        information_successor_sha256=information_successor_sha256,
        transformation_claim=transformation_claim, predecessor_signature_hex="",
        successor_confirmation_hex="", authority_signature_hex="",
    )
    payload = transition_payload(unsigned)
    successor_auth_sig = None
    if successor_authority_private_key is not None:
        successor_auth_sig = successor_authority_private_key.sign(payload).hex()
    return IdentityTransition(
        **{**unsigned.__dict__,
           "predecessor_signature_hex": predecessor_private_key.sign(payload).hex(),
           "successor_confirmation_hex": successor_private_key.sign(payload).hex(),
           "authority_signature_hex": authority_private_key.sign(payload).hex(),
           "successor_authority_signature_hex": successor_auth_sig}
    )


def verify_identity_transition(
    t: IdentityTransition, *, authority_history: TrustRootHistory,
    predecessor: Ed25519Credential, successor: Ed25519Credential,
    successor_authority_history: TrustRootHistory | None = None,
) -> TransitionVerification:
    validation = validate_root_history(authority_history)
    if validation.status is not RootHistoryStatus.VALID:
        return TransitionVerification(ContinuityStatus.INVALID_ROOT_HISTORY)
    policy = next((p for p in validation.policies if p.epoch == t.root_epoch), None)
    if policy is None:
        return TransitionVerification(ContinuityStatus.UNKNOWN_ROOT_EPOCH)
    root_hex = dict(policy.root_keys).get(t.root_key_id)
    if root_hex is None:
        return TransitionVerification(ContinuityStatus.UNKNOWN_ROOT_KEY)
    if (t.identity_id.strip() == "" or t.authority_id != policy.authority_id
        or t.predecessor_peer_id != predecessor.peer_id or t.predecessor_key_id != predecessor.key_id
        or t.predecessor_epoch != predecessor.epoch or t.predecessor_public_key_hex != predecessor.public_key_hex
        or t.successor_peer_id != successor.peer_id or t.successor_key_id != successor.key_id
        or t.successor_epoch != successor.epoch or t.successor_public_key_hex != successor.public_key_hex
        or not _valid_hex(t.predecessor_signature_hex, 64)
        or not _valid_hex(t.successor_confirmation_hex, 64)
        or not _valid_hex(t.authority_signature_hex, 64)):
        return TransitionVerification(ContinuityStatus.INVALID_TRANSITION)
    payload = transition_payload(t)
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(predecessor.public_key_hex)).verify(
            bytes.fromhex(t.predecessor_signature_hex), payload)
    except (InvalidSignature, ValueError):
        return TransitionVerification(ContinuityStatus.INVALID_PREDECESSOR_SIGNATURE)
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(root_hex)).verify(
            bytes.fromhex(t.authority_signature_hex), payload)
    except (InvalidSignature, ValueError):
        return TransitionVerification(ContinuityStatus.INVALID_AUTHORITY_SIGNATURE)
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(successor.public_key_hex)).verify(
            bytes.fromhex(t.successor_confirmation_hex), payload)
    except (InvalidSignature, ValueError):
        return TransitionVerification(ContinuityStatus.INVALID_SUCCESSOR_CONFIRMATION)
    if t.kind is TransitionKind.KEY_ROTATION and (
        predecessor.peer_id != successor.peer_id or successor.epoch != predecessor.epoch + 1
    ):
        return TransitionVerification(ContinuityStatus.IDENTITY_CONFLICT)
    if t.kind is TransitionKind.AUTHORITY_SUCCESSION:
        if (successor_authority_history is None or t.successor_authority_id is None
            or t.successor_authority_id != successor_authority_history.current_policy.authority_id\n            or successor.issuer_id != t.successor_authority_id
            or t.successor_root_epoch is None or t.successor_root_key_id is None
            or not t.successor_authority_signature_hex
        ):
            return TransitionVerification(ContinuityStatus.IDENTITY_CONFLICT)
        next_policy = next((p for p in validate_root_history(successor_authority_history).policies
                            if p.epoch == t.successor_root_epoch), None)
        next_root = dict(next_policy.root_keys).get(t.successor_root_key_id) if next_policy else None
        if next_root is None:
            return TransitionVerification(ContinuityStatus.UNKNOWN_ROOT_KEY)
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(next_root)).verify(
                bytes.fromhex(t.successor_authority_signature_hex), payload)
        except (InvalidSignature, ValueError):
            return TransitionVerification(ContinuityStatus.INVALID_AUTHORITY_SIGNATURE)
    info_ok = (
        t.information_predecessor_sha256 is not None
        and t.information_successor_sha256 is not None
        and _valid_hex(t.information_predecessor_sha256, 32)
        and _valid_hex(t.information_successor_sha256, 32)
        and bool(t.transformation_claim)
    )
    return TransitionVerification(
        ContinuityStatus.VERIFIED if info_ok or t.kind is not TransitionKind.INFORMATION_TRANSFORMATION
        else ContinuityStatus.INFORMATION_LINEAGE_UNVERIFIED,
        cryptographic_continuity=True,
        identity_continuity=True,
        information_lineage=info_ok,
        transition_sha256=_event_digest(t),
    )


def append_identity_transition(
    registry: ContinuityRegistry, t: IdentityTransition, *,
    authority_history: TrustRootHistory, predecessor: Ed25519Credential,
    successor: Ed25519Credential,
    successor_authority_history: TrustRootHistory | None = None,
) -> ContinuityRegistry:
    """Verify independently, then append; caller-supplied status flags are not trusted."""
    verification = verify_identity_transition(
        t, authority_history=authority_history, predecessor=predecessor,
        successor=successor, successor_authority_history=successor_authority_history,
    )
    if verification.status is not ContinuityStatus.VERIFIED:
        raise ValueError("Transition statement did not pass cryptographic and continuity verification.")
    if t.sequence != len(registry.events) + 1 or t.previous_transition_sha256 != registry.head_sha256:
        raise ValueError("Transition sequence or predecessor digest does not match registry head.")
    if registry.events and registry.events[-1].identity_id != t.identity_id:
        raise ValueError("A registry chain cannot silently switch identity IDs.")
    digest = verification.transition_sha256 or _event_digest(t)
    record = ContinuityRecord(t.identity_id, t.sequence, digest,
        verification.cryptographic_continuity, verification.identity_continuity,
        verification.information_lineage, verification.status)
    return ContinuityRegistry(registry.events + (t,), registry.records + (record,))
