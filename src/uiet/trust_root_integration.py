"""STEP-051 bridge between governed trust roots, peer credentials, and evidence.

A credential is bound to the exact root-history epoch and root-key member that
signed it. Historical credentials are verifiable without pretending their
signing key is still an active root. Competing valid forks block new readout.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Iterable
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from .asymmetric_identity import (
    Ed25519Credential, IssuedCredential, TrustStore, credential_payload, issue_credential,
)
from .authenticated_peer_evidence import (
    AuthenticatedEvidenceRegistry, AuthenticatedEvidenceResult,
    AuthenticatedEvidenceStatus, SignedPeerObservation,
    append_authenticated_observation,
)
from .trust_root_lifecycle import (
    RootHistoryStatus, RootReconciliationStatus, TrustRootHistory,
    reconcile_root_histories, validate_root_history,
)

def _canonical(value: object) -> bytes:
    import json
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\\n").encode("utf-8")

def _root_bound_payload(credential: Ed25519Credential, root_epoch: int, root_key_id: str) -> bytes:
    import hashlib
    return _canonical({
        "schema": "uiet.root-bound-credential.v1",
        "credential_payload_sha256": hashlib.sha256(credential_payload(credential)).hexdigest(),
        "root_epoch": root_epoch,
        "root_key_id": root_key_id,
        "issuer_id": credential.issuer_id,
    })

class RootCredentialStatus(str, Enum):
    TRUSTED_CURRENT_ROOT = "TRUSTED_CURRENT_ROOT"
    TRUSTED_HISTORICAL_ROOT = "TRUSTED_HISTORICAL_ROOT"
    INVALID_ROOT_HISTORY = "INVALID_ROOT_HISTORY"
    UNKNOWN_ROOT_EPOCH = "UNKNOWN_ROOT_EPOCH"
    UNKNOWN_ROOT_KEY = "UNKNOWN_ROOT_KEY"
    WRONG_AUTHORITY = "WRONG_AUTHORITY"
    INVALID_CREDENTIAL_SIGNATURE = "INVALID_CREDENTIAL_SIGNATURE"
    CREDENTIAL_METADATA_MISMATCH = "CREDENTIAL_METADATA_MISMATCH"

class RootEvidenceStatus(str, Enum):
    ACCEPTED = "ACCEPTED"
    ROOT_HISTORY_INVALID = "ROOT_HISTORY_INVALID"
    ROOT_HISTORY_CONFLICT = "ROOT_HISTORY_CONFLICT"
    CREDENTIAL_NOT_TRUSTED = "CREDENTIAL_NOT_TRUSTED"
    PEER_BINDING_MISMATCH = "PEER_BINDING_MISMATCH"
    PEER_EVIDENCE_REJECTED = "PEER_EVIDENCE_REJECTED"

@dataclass(frozen=True, slots=True)
class RootBoundCredential:
    issued: IssuedCredential
    root_epoch: int
    root_key_id: str

@dataclass(frozen=True, slots=True)
class RootCredentialVerification:
    status: RootCredentialStatus
    credential: Ed25519Credential | None
    root_epoch: int | None
    root_key_id: str | None
    current_root_epoch: int | None
    signature_verified: bool = False

@dataclass(frozen=True, slots=True)
class RootBoundEvidenceResult:
    status: RootEvidenceStatus
    credential_verification: RootCredentialVerification
    evidence_result: AuthenticatedEvidenceResult | None
    registry: AuthenticatedEvidenceRegistry
    root_history_conflict: bool = False

def issue_root_bound_credential(
    history: TrustRootHistory, *, peer_id: str, key_id: str,
    peer_public_key_hex: str, peer_epoch: int, root_key_id: str,
    root_private_key,
) -> RootBoundCredential:
    """Issue using one active root member and record its root-history epoch."""
    validation = validate_root_history(history)
    if validation.status is not RootHistoryStatus.VALID:
        raise ValueError("Cannot issue against an invalid trust-root history.")
    policy = validation.policies[-1]
    root_keys = dict(policy.root_keys)
    if root_key_id not in root_keys:
        raise ValueError("Root key ID is not active in the current trust-root policy.")
    actual = root_private_key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
    if actual != root_keys[root_key_id]:
        raise ValueError("Root private key does not match the selected active root member.")
    issued = issue_credential(
        peer_id=peer_id, key_id=key_id, public_key_hex_value=peer_public_key_hex,
        epoch=peer_epoch, issuer_id=policy.authority_id,
        issuer_private_key=root_private_key,
    )
    # Bind provenance coordinates into the issuer signature, not just wrapper metadata.
    bound_signature = root_private_key.sign(
        _root_bound_payload(issued.credential, policy.epoch, root_key_id)
    ).hex()
    return RootBoundCredential(
        IssuedCredential(issued.credential, bound_signature), policy.epoch, root_key_id
    )

def verify_root_bound_credential(
    history: TrustRootHistory, bound: RootBoundCredential,
) -> RootCredentialVerification:
    """Verify against the root policy that was active at the recorded root epoch."""
    validation = validate_root_history(history)
    credential = bound.issued.credential
    if validation.status is not RootHistoryStatus.VALID:
        return RootCredentialVerification(RootCredentialStatus.INVALID_ROOT_HISTORY,
            None, bound.root_epoch, bound.root_key_id, None)
    current = validation.policies[-1]
    if credential.issuer_id != current.authority_id:
        return RootCredentialVerification(RootCredentialStatus.WRONG_AUTHORITY,
            None, bound.root_epoch, bound.root_key_id, current.epoch)
    policy = next((p for p in validation.policies if p.epoch == bound.root_epoch), None)
    if policy is None:
        return RootCredentialVerification(RootCredentialStatus.UNKNOWN_ROOT_EPOCH,
            None, bound.root_epoch, bound.root_key_id, current.epoch)
    public_hex = dict(policy.root_keys).get(bound.root_key_id)
    if public_hex is None:
        return RootCredentialVerification(RootCredentialStatus.UNKNOWN_ROOT_KEY,
            None, bound.root_epoch, bound.root_key_id, current.epoch)
    if (not credential.peer_id.strip() or not credential.key_id.strip()
        or credential.epoch < 1 or len(credential.public_key_hex) != 64
        or len(bound.issued.issuer_signature_hex) != 128):
        return RootCredentialVerification(RootCredentialStatus.CREDENTIAL_METADATA_MISMATCH,
            None, bound.root_epoch, bound.root_key_id, current.epoch)
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_hex)).verify(
            bytes.fromhex(bound.issued.issuer_signature_hex),
            _root_bound_payload(credential, bound.root_epoch, bound.root_key_id),
        )
    except (InvalidSignature, ValueError):
        return RootCredentialVerification(RootCredentialStatus.INVALID_CREDENTIAL_SIGNATURE,
            None, bound.root_epoch, bound.root_key_id, current.epoch)
    status = (RootCredentialStatus.TRUSTED_CURRENT_ROOT
        if bound.root_epoch == current.epoch and bound.root_key_id in dict(current.root_keys)
        else RootCredentialStatus.TRUSTED_HISTORICAL_ROOT)
    return RootCredentialVerification(status, credential, bound.root_epoch,
        bound.root_key_id, current.epoch, True)

def append_root_verified_observation(
    registry: AuthenticatedEvidenceRegistry, signed: SignedPeerObservation, *,
    history: TrustRootHistory, bound_credential: RootBoundCredential,
    known_histories: Iterable[TrustRootHistory] = (),
    revoked_peer_key_ids: frozenset[str] = frozenset(),
) -> RootBoundEvidenceResult:
    """Verify authority history and credential before accepting peer evidence.

    Any known valid competing fork or incompatible genesis blocks acceptance.
    A shorter/longer prefix relationship is not a fork; the supplied history
    remains the explicit trust input selected by the caller.
    """
    credential_check = verify_root_bound_credential(history, bound_credential)
    if credential_check.status is RootCredentialStatus.INVALID_ROOT_HISTORY:
        return RootBoundEvidenceResult(RootEvidenceStatus.ROOT_HISTORY_INVALID,
            credential_check, None, registry)
    for other in known_histories:
        relation = reconcile_root_histories(history, other)
        if relation.status in (
            RootReconciliationStatus.FORK_CONFIRMED,
            RootReconciliationStatus.DIFFERENT_AUTHORITY,
            RootReconciliationStatus.DIFFERENT_GENESIS,
            RootReconciliationStatus.INVALID_LOCAL_HISTORY,
            RootReconciliationStatus.INVALID_REMOTE_HISTORY,
        ):
            return RootBoundEvidenceResult(RootEvidenceStatus.ROOT_HISTORY_CONFLICT,
                credential_check, None, registry, True)
    if credential_check.status not in (
        RootCredentialStatus.TRUSTED_CURRENT_ROOT,
        RootCredentialStatus.TRUSTED_HISTORICAL_ROOT,
    ):
        return RootBoundEvidenceResult(RootEvidenceStatus.CREDENTIAL_NOT_TRUSTED,
            credential_check, None, registry)
    credential = credential_check.credential
    observation = signed.observation
    if (credential is None or observation.peer_id != credential.peer_id
        or signed.key_id != credential.key_id or signed.epoch != credential.epoch):
        return RootBoundEvidenceResult(RootEvidenceStatus.PEER_BINDING_MISMATCH,
            credential_check, None, registry)
    if credential.key_id in revoked_peer_key_ids:
        return RootBoundEvidenceResult(RootEvidenceStatus.PEER_EVIDENCE_REJECTED,
            credential_check, None, registry)
    root_policy = next(p for p in validate_root_history(history).policies
                       if p.epoch == bound_credential.root_epoch)
    root_public = dict(root_policy.root_keys)[bound_credential.root_key_id]
    store = TrustStore(
        roots=((credential.issuer_id, root_public),),
        credentials=(credential,),
        revoked_key_ids=revoked_peer_key_ids,
        current_epochs=((credential.peer_id, credential.epoch),),
    )
    result = append_authenticated_observation(registry, signed, trust_store=store)
    if result.status is not AuthenticatedEvidenceStatus.ACCEPTED:
        return RootBoundEvidenceResult(RootEvidenceStatus.PEER_EVIDENCE_REJECTED,
            credential_check, result, result.registry)
    return RootBoundEvidenceResult(RootEvidenceStatus.ACCEPTED,
        credential_check, result, result.registry)
