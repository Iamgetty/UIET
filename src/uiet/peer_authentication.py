"""STEP-047 authenticated peer attestations and transport-bound provenance.

HMAC is deliberately retained as a test authenticator. The channel-binding
value must be supplied by a real transport adapter; this module does not
implement networking, TLS, asymmetric identity, or legal-entity verification.
"""
from __future__ import annotations
import hashlib, hmac, json
from dataclasses import dataclass
from enum import Enum
from typing import Mapping
from .multi_peer_evidence import _history_evidence_digest
from .revocation_gossip import PeerHistoryEnvelope
from .witness_lifecycle import HMACKey

def _canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\\n").encode("utf-8")

def _is_sha256(value: str) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)

@dataclass(frozen=True, slots=True)
class PeerCredential:
    peer_id: str
    key_id: str
    declared_admin_domain: str | None = None

@dataclass(frozen=True, slots=True)
class PeerChallenge:
    challenge_id: str
    requester_id: str
    responder_id: str
    nonce_hex: str
    channel_binding_sha256: str

@dataclass(frozen=True, slots=True)
class PeerAttestation:
    peer_id: str
    key_id: str
    challenge_id: str
    requester_id: str
    nonce_hex: str
    channel_binding_sha256: str
    history_sha256: str
    signature_hex: str

class AttestationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    INVALID_CREDENTIAL = "INVALID_CREDENTIAL"
    WRONG_RESPONDER = "WRONG_RESPONDER"
    CHALLENGE_MISMATCH = "CHALLENGE_MISMATCH"
    CHANNEL_BINDING_MISMATCH = "CHANNEL_BINDING_MISMATCH"
    HISTORY_MISMATCH = "HISTORY_MISMATCH"
    INVALID_SIGNATURE = "INVALID_SIGNATURE"
    REPLAY_DETECTED = "REPLAY_DETECTED"

@dataclass(frozen=True, slots=True)
class ReplayGuard:
    consumed_challenge_ids: tuple[str, ...] = ()

@dataclass(frozen=True, slots=True)
class AttestationVerification:
    status: AttestationStatus
    history_sha256: str | None
    replay_guard: ReplayGuard
    peer_key_possession_verified: bool
    real_world_identity_verified: bool = False
    organizational_independence_verified: bool = False
    transport_security_verified: bool = False

def create_peer_challenge(*, requester_id: str, responder_id: str,
                          nonce: bytes, channel_binding_sha256: str) -> PeerChallenge:
    if not requester_id.strip() or not responder_id.strip():
        raise ValueError("Requester and responder IDs must be non-empty.")
    if len(nonce) < 32:
        raise ValueError("Challenge nonce must contain at least 32 bytes.")
    if not _is_sha256(channel_binding_sha256):
        raise ValueError("A lowercase SHA-256 channel-binding digest is required.")
    fields = {"requester_id": requester_id, "responder_id": responder_id,
              "nonce_hex": nonce.hex(), "channel_binding_sha256": channel_binding_sha256}
    challenge_id = hashlib.sha256(_canonical(fields)).hexdigest()
    return PeerChallenge(challenge_id, requester_id, responder_id,
                         nonce.hex(), channel_binding_sha256)

def _attestation_payload(peer_id: str, key_id: str, challenge: PeerChallenge,
                         history_sha256: str) -> bytes:
    return _canonical({"schema": "uiet.peer-attestation.v1", "peer_id": peer_id,
        "key_id": key_id, "challenge_id": challenge.challenge_id,
        "requester_id": challenge.requester_id, "responder_id": challenge.responder_id,
        "nonce_hex": challenge.nonce_hex,
        "channel_binding_sha256": challenge.channel_binding_sha256,
        "history_sha256": history_sha256})

def create_peer_attestation(*, credential: PeerCredential, key: HMACKey,
                            challenge: PeerChallenge,
                            envelope: PeerHistoryEnvelope) -> PeerAttestation:
    if credential.peer_id != key.key_id and credential.key_id != key.key_id:
        raise ValueError("Credential key ID must match the signing key.")
    if credential.peer_id != challenge.responder_id or envelope.peer_id != credential.peer_id:
        raise ValueError("Credential, challenge responder, and envelope peer must match.")
    history_digest = _history_evidence_digest(envelope.history)
    payload = _attestation_payload(credential.peer_id, credential.key_id, challenge, history_digest)
    signature = key.sign(payload).signature_hex
    return PeerAttestation(credential.peer_id, credential.key_id, challenge.challenge_id,
        challenge.requester_id, challenge.nonce_hex, challenge.channel_binding_sha256,
        history_digest, signature)

def verify_peer_attestation(*, attestation: PeerAttestation,
                            credential: PeerCredential,
                            trusted_keys: Mapping[str, HMACKey],
                            challenge: PeerChallenge,
                            envelope: PeerHistoryEnvelope,
                            current_channel_binding_sha256: str,
                            replay_guard: ReplayGuard = ReplayGuard()) -> AttestationVerification:
    def result(status: AttestationStatus, digest: str | None = None,
               guard: ReplayGuard = replay_guard, possessed: bool = False):
        return AttestationVerification(status, digest, guard, possessed)
    if credential.key_id not in trusted_keys or trusted_keys[credential.key_id].key_id != credential.key_id:
        return result(AttestationStatus.INVALID_CREDENTIAL)
    if attestation.peer_id != credential.peer_id or attestation.key_id != credential.key_id:
        return result(AttestationStatus.INVALID_CREDENTIAL)
    if attestation.peer_id != challenge.responder_id or envelope.peer_id != challenge.responder_id:
        return result(AttestationStatus.WRONG_RESPONDER)
    if (attestation.challenge_id != challenge.challenge_id
        or attestation.requester_id != challenge.requester_id
        or attestation.nonce_hex != challenge.nonce_hex):
        return result(AttestationStatus.CHALLENGE_MISMATCH)
    if (attestation.channel_binding_sha256 != challenge.channel_binding_sha256
        or current_channel_binding_sha256 != challenge.channel_binding_sha256):
        return result(AttestationStatus.CHANNEL_BINDING_MISMATCH)
    history_digest = _history_evidence_digest(envelope.history)
    if attestation.history_sha256 != history_digest:
        return result(AttestationStatus.HISTORY_MISMATCH)
    payload = _attestation_payload(attestation.peer_id, attestation.key_id, challenge, history_digest)
    signature = trusted_keys[credential.key_id].sign(payload)
    if not hmac.compare_digest(signature.signature_hex, attestation.signature_hex):
        return result(AttestationStatus.INVALID_SIGNATURE)
    if challenge.challenge_id in replay_guard.consumed_challenge_ids:
        return result(AttestationStatus.REPLAY_DETECTED, history_digest,
                      replay_guard, True)
    updated = ReplayGuard(replay_guard.consumed_challenge_ids + (challenge.challenge_id,))
    return result(AttestationStatus.VERIFIED, history_digest, updated, True)
