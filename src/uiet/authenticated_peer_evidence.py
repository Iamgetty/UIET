"""STEP-049 authenticated peer evidence and identity-continuity records.

Binds STEP-046 history observations to STEP-048 Ed25519 credentials.
No timestamp or organizational-independence claims are inferred.
"""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass
from enum import Enum
from typing import Mapping
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from .asymmetric_identity import TrustStore, CredentialStatus, RotationStatement, verify_peer_signature, verify_rotation
from .multi_peer_evidence import PeerObservation, _history_evidence_digest
from .witness_lifecycle import RevocationView

def _canonical(value: object) -> bytes:
    return (json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True)+"\\n").encode()

def peer_evidence_payload(observation: PeerObservation, *, key_id: str, epoch: int) -> bytes:
    return _canonical({"schema":"uiet.authenticated-peer-evidence.v1",
        "peer_id":observation.peer_id,"key_id":key_id,"epoch":epoch,
        "authority_id":observation.envelope.history.authority_id,
        "history_sha256":_history_evidence_digest(observation.envelope.history),
        "peer_declared_at":observation.peer_declared_at,
        "locally_observed_at":observation.locally_observed_at,
        "declared_admin_domain":observation.declared_admin_domain})

@dataclass(frozen=True,slots=True)
class SignedPeerObservation:
    observation: PeerObservation
    key_id: str
    epoch: int
    signature_hex: str

class AuthenticatedEvidenceStatus(str,Enum):
    ACCEPTED="ACCEPTED"
    INVALID_SIGNATURE="INVALID_SIGNATURE"
    UNKNOWN_OR_STALE_CREDENTIAL="UNKNOWN_OR_STALE_CREDENTIAL"
    REVOKED_KEY="REVOKED_KEY"
    PEER_MISMATCH="PEER_MISMATCH"
    IDENTITY_CONFLICT="IDENTITY_CONFLICT"

@dataclass(frozen=True,slots=True)
class IdentityContinuityRecord:
    peer_id: str
    key_id: str
    epoch: int
    predecessor_key_id: str|None
    transition_digest: str|None

@dataclass(frozen=True,slots=True)
class AuthenticatedEvidenceEvent:
    sequence: int
    signed_observation: SignedPeerObservation
    status: AuthenticatedEvidenceStatus
    payload_sha256: str
    previous_sha256: str
    event_sha256: str

@dataclass(frozen=True,slots=True)
class AuthenticatedEvidenceRegistry:
    events: tuple[AuthenticatedEvidenceEvent,...]=()
    identities: tuple[IdentityContinuityRecord,...]=()
    @property
    def head_sha256(self)->str:
        return self.events[-1].event_sha256 if self.events else "0"*64

@dataclass(frozen=True,slots=True)
class AuthenticatedEvidenceResult:
    registry: AuthenticatedEvidenceRegistry
    status: AuthenticatedEvidenceStatus
    credential_status: CredentialStatus|None
    signature_verified: bool
    identity_continuity_verified: bool
    real_world_identity_verified: bool=False
    peer_independence_verified: bool=False

def apply_revocation_view(store:TrustStore, view:RevocationView)->TrustStore:
    """Apply already-validated revocations; this function does not validate gossip."""
    known={c.key_id for c in store.credentials}
    return TrustStore(store.roots,store.credentials,
        store.revoked_key_ids | (view.revoked_key_ids & known),store.current_epochs)

def _event_hash(sequence:int,signed:SignedPeerObservation,status:AuthenticatedEvidenceStatus,
                payload_hash:str,previous:str)->str:
    return hashlib.sha256(_canonical({"sequence":sequence,"peer_id":signed.observation.peer_id,
        "key_id":signed.key_id,"epoch":signed.epoch,"signature_hex":signed.signature_hex,
        "status":status.value,"payload_sha256":payload_hash,"previous_sha256":previous})).hexdigest()

def append_authenticated_observation(registry:AuthenticatedEvidenceRegistry,
    signed:SignedPeerObservation, *, trust_store:TrustStore,
    rotation_statements:Mapping[tuple[str,str],RotationStatement]|None=None)->AuthenticatedEvidenceResult:
    observation=signed.observation
    if not observation.peer_id.strip() or observation.envelope.peer_id!=observation.peer_id:
        return AuthenticatedEvidenceResult(registry,AuthenticatedEvidenceStatus.PEER_MISMATCH,None,False,False)
    payload=peer_evidence_payload(observation,key_id=signed.key_id,epoch=signed.epoch)
    payload_hash=hashlib.sha256(payload).hexdigest()
    credential=next((c for c in trust_store.credentials if c.peer_id==observation.peer_id and c.key_id==signed.key_id),None)
    if credential is None or credential.epoch!=signed.epoch or dict(trust_store.current_epochs).get(observation.peer_id)!=signed.epoch:
        status=AuthenticatedEvidenceStatus.UNKNOWN_OR_STALE_CREDENTIAL
        cred_status=CredentialStatus.INVALID_CREDENTIAL
        verified=False
    elif signed.key_id in trust_store.revoked_key_ids:
        status=AuthenticatedEvidenceStatus.REVOKED_KEY
        cred_status=CredentialStatus.KEY_REVOKED
        verified=False
    else:
        cred_status=verify_peer_signature(trust_store,peer_id=observation.peer_id,
            key_id=signed.key_id,message=payload,signature_hex=signed.signature_hex)
        verified=cred_status is CredentialStatus.TRUSTED
        status=AuthenticatedEvidenceStatus.ACCEPTED if verified else AuthenticatedEvidenceStatus.INVALID_SIGNATURE
    prior=[x for x in registry.identities if x.peer_id==observation.peer_id]
    continuity=False
    predecessor=None; transition_digest=None
    if verified:
        if not prior:
            if signed.epoch==1:
                continuity=True
            else:
                status=AuthenticatedEvidenceStatus.IDENTITY_CONFLICT
                verified=False
        else:
            current=max(prior,key=lambda x:x.epoch)
            if current.key_id==signed.key_id and current.epoch==signed.epoch:
                continuity=True
                predecessor=current.predecessor_key_id
                transition_digest=current.transition_digest
            elif signed.epoch==current.epoch+1:
                transition=(rotation_statements or {}).get((current.key_id,signed.key_id))
                old_credential=next((x for x in trust_store.credentials if x.peer_id==observation.peer_id and x.key_id==current.key_id),None)
                if (transition is not None and old_credential is not None
                    and verify_rotation(transition,old_credential=old_credential,trust_store=trust_store)
                    and transition.new_key_id==signed.key_id and transition.new_epoch==signed.epoch):
                    transition_digest=hashlib.sha256(_canonical({"peer_id":transition.peer_id,
                        "old_key_id":transition.old_key_id,"new_key_id":transition.new_key_id,
                        "old_epoch":transition.old_epoch,"new_epoch":transition.new_epoch,
                        "new_public_key_hex":transition.new_public_key_hex,
                        "old_signature_hex":transition.old_signature_hex,
                        "new_confirmation_hex":transition.new_confirmation_hex,
                        "issuer_signature_hex":transition.issuer_signature_hex})).hexdigest()
                    continuity=True; predecessor=current.key_id
            else:
                status=AuthenticatedEvidenceStatus.IDENTITY_CONFLICT
                verified=False
    if verified and not continuity:
        status=AuthenticatedEvidenceStatus.IDENTITY_CONFLICT
        verified=False
    sequence=len(registry.events)+1
    previous=registry.head_sha256
    event_hash=_event_hash(sequence,signed,status,payload_hash,previous)
    event=AuthenticatedEvidenceEvent(sequence,signed,status,payload_hash,previous,event_hash)
    identities=registry.identities
    if verified and not any(x.peer_id==observation.peer_id and x.key_id==signed.key_id for x in identities):
        identities=identities+(IdentityContinuityRecord(observation.peer_id,signed.key_id,
            signed.epoch,predecessor,transition_digest),)
    updated=AuthenticatedEvidenceRegistry(registry.events+(event,),identities)
    return AuthenticatedEvidenceResult(updated,status,cred_status,verified,continuity)

def verify_authenticated_registry(registry:AuthenticatedEvidenceRegistry)->tuple[bool,tuple[str,...]]:
    issues=[]; previous="0"*64
    for index,event in enumerate(registry.events,1):
        signed=event.signed_observation
        payload=peer_evidence_payload(signed.observation,key_id=signed.key_id,epoch=signed.epoch)
        digest=hashlib.sha256(payload).hexdigest()
        if event.sequence!=index: issues.append(f"Sequence mismatch at {index}.")
        if event.payload_sha256!=digest: issues.append(f"Payload mismatch at {index}.")
        if event.previous_sha256!=previous: issues.append(f"Predecessor mismatch at {index}.")
        expected=_event_hash(event.sequence,signed,event.status,event.payload_sha256,event.previous_sha256)
        if event.event_sha256!=expected: issues.append(f"Event digest mismatch at {index}.")
        previous=event.event_sha256
    seen=set()
    for identity in registry.identities:
        key=(identity.peer_id,identity.epoch)
        if key in seen: issues.append("Duplicate peer identity epoch.")
        seen.add(key)
        if identity.epoch>1 and (not identity.predecessor_key_id or not identity.transition_digest):
            issues.append("Rotated identity is missing predecessor transition evidence.")
    return not issues,tuple(issues)
