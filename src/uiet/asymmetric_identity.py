"""STEP-048 Ed25519 peer credentials, key epochs, rotation, and revocation."""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass
from enum import Enum
from typing import Mapping
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

def _canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\\n").encode("utf-8")

def _hex(value: str, size: int) -> bool:
    return isinstance(value, str) and len(value) == size * 2 and all(c in "0123456789abcdef" for c in value)

def public_key_bytes(key: Ed25519PublicKey) -> bytes:
    return key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)

@dataclass(frozen=True, slots=True)
class Ed25519Credential:
    peer_id: str
    key_id: str
    public_key_hex: str
    epoch: int
    issuer_id: str

class CredentialStatus(str, Enum):
    TRUSTED = "TRUSTED"
    UNKNOWN_ISSUER = "UNKNOWN_ISSUER"
    INVALID_ISSUER_SIGNATURE = "INVALID_ISSUER_SIGNATURE"
    INVALID_CREDENTIAL = "INVALID_CREDENTIAL"
    KEY_REVOKED = "KEY_REVOKED"
    STALE_EPOCH = "STALE_EPOCH"
    FUTURE_EPOCH = "FUTURE_EPOCH"

@dataclass(frozen=True, slots=True)
class IssuedCredential:
    credential: Ed25519Credential
    issuer_signature_hex: str

@dataclass(frozen=True, slots=True)
class TrustStore:
    roots: tuple[tuple[str, str], ...]
    credentials: tuple[Ed25519Credential, ...] = ()
    revoked_key_ids: frozenset[str] = frozenset()
    current_epochs: tuple[tuple[str, int], ...] = ()

@dataclass(frozen=True, slots=True)
class RotationStatement:
    peer_id: str
    old_key_id: str
    new_key_id: str
    old_epoch: int
    new_epoch: int
    new_public_key_hex: str
    issuer_id: str
    old_signature_hex: str
    new_confirmation_hex: str
    issuer_signature_hex: str

@dataclass(frozen=True, slots=True)
class CredentialVerification:
    status: CredentialStatus
    credential: Ed25519Credential | None
    key_possession_verified: bool = False
    trust_root_verified: bool = False

def generate_private_key() -> Ed25519PrivateKey:
    return Ed25519PrivateKey.generate()

def private_key_from_raw(raw: bytes) -> Ed25519PrivateKey:
    if len(raw) != 32:
        raise ValueError("Ed25519 private seed must be exactly 32 bytes.")
    return Ed25519PrivateKey.from_private_bytes(raw)

def public_key_hex(private_key: Ed25519PrivateKey) -> str:
    return public_key_bytes(private_key.public_key()).hex()

def credential_payload(credential: Ed25519Credential) -> bytes:
    return _canonical({"schema":"uiet.ed25519-credential.v1","peer_id":credential.peer_id,
        "key_id":credential.key_id,"public_key_hex":credential.public_key_hex,
        "epoch":credential.epoch,"issuer_id":credential.issuer_id})

def issue_credential(*, peer_id: str, key_id: str, public_key_hex_value: str,
                     epoch: int, issuer_id: str, issuer_private_key: Ed25519PrivateKey) -> IssuedCredential:
    if not peer_id.strip() or not key_id.strip() or not issuer_id.strip() or epoch < 1:
        raise ValueError("Peer, key, issuer IDs and positive epoch are required.")
    if not _hex(public_key_hex_value, 32):
        raise ValueError("Ed25519 public key must be 32-byte lowercase hex.")
    credential=Ed25519Credential(peer_id,key_id,public_key_hex_value,epoch,issuer_id)
    signature=issuer_private_key.sign(credential_payload(credential)).hex()
    return IssuedCredential(credential,signature)

def trust_root(store: TrustStore, *, issuer_id: str, issuer_public_key_hex: str) -> TrustStore:
    if not issuer_id.strip() or not _hex(issuer_public_key_hex,32):
        raise ValueError("Valid issuer ID and Ed25519 public key are required.")
    roots=dict(store.roots)
    if issuer_id in roots and roots[issuer_id] != issuer_public_key_hex:
        raise ValueError("Trust root replacement requires a separate governed procedure.")
    roots[issuer_id]=issuer_public_key_hex
    return TrustStore(tuple(sorted(roots.items())),store.credentials,store.revoked_key_ids,store.current_epochs)

def verify_issued_credential(store: TrustStore, issued: IssuedCredential) -> CredentialVerification:
    c=issued.credential
    roots=dict(store.roots)
    if c.issuer_id not in roots:
        return CredentialVerification(CredentialStatus.UNKNOWN_ISSUER,None)
    if not _hex(c.public_key_hex,32) or not _hex(issued.issuer_signature_hex,64) or c.epoch < 1:
        return CredentialVerification(CredentialStatus.INVALID_CREDENTIAL,None)
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(roots[c.issuer_id])).verify(
            bytes.fromhex(issued.issuer_signature_hex),credential_payload(c))
    except (InvalidSignature,ValueError):
        return CredentialVerification(CredentialStatus.INVALID_ISSUER_SIGNATURE,None)
    if c.key_id in store.revoked_key_ids:
        return CredentialVerification(CredentialStatus.KEY_REVOKED,c,False,True)
    epochs=dict(store.current_epochs)
    current=epochs.get(c.peer_id)
    if current is not None and c.epoch < current:
        return CredentialVerification(CredentialStatus.STALE_EPOCH,c,False,True)
    if current is not None and c.epoch > current:
        return CredentialVerification(CredentialStatus.FUTURE_EPOCH,c,False,True)
    existing={x.key_id:x for x in store.credentials}
    if c.key_id in existing and existing[c.key_id] != c:
        return CredentialVerification(CredentialStatus.INVALID_CREDENTIAL,None)
    return CredentialVerification(CredentialStatus.TRUSTED,c,False,True)

def register_credential(store: TrustStore, issued: IssuedCredential) -> TrustStore:
    result=verify_issued_credential(store,issued)
    if result.status is not CredentialStatus.TRUSTED:
        raise ValueError("Only a valid credential at the current epoch can be registered.")
    creds={x.key_id:x for x in store.credentials}; creds[issued.credential.key_id]=issued.credential
    epochs=dict(store.current_epochs); epochs.setdefault(issued.credential.peer_id,issued.credential.epoch)
    return TrustStore(store.roots,tuple(sorted(creds.values(),key=lambda x:x.key_id)),
                      store.revoked_key_ids,tuple(sorted(epochs.items())))

def _rotation_payload(r: RotationStatement) -> bytes:
    return _canonical({"schema":"uiet.ed25519-rotation.v1","peer_id":r.peer_id,
        "old_key_id":r.old_key_id,"new_key_id":r.new_key_id,"old_epoch":r.old_epoch,
        "new_epoch":r.new_epoch,"new_public_key_hex":r.new_public_key_hex,"issuer_id":r.issuer_id})

def rotate_credential(store: TrustStore, *, old_credential: Ed25519Credential,
                      old_private_key: Ed25519PrivateKey, new_key_id: str,
                      new_private_key: Ed25519PrivateKey, issuer_private_key: Ed25519PrivateKey) -> tuple[TrustStore, RotationStatement]:
    if old_credential not in store.credentials or old_credential.key_id in store.revoked_key_ids:
        raise ValueError("Old credential must be registered and not revoked.")
    if old_private_key.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw).hex()!=old_credential.public_key_hex:
        raise ValueError("Old private key does not match registered credential.")
    if not new_key_id.strip() or new_key_id==old_credential.key_id or new_key_id in {x.key_id for x in store.credentials}:
        raise ValueError("New key ID must be distinct, unused, and non-empty.")
    roots=dict(store.roots)
    issuer_public=issuer_private_key.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw).hex()
    if roots.get(old_credential.issuer_id) != issuer_public:
        raise ValueError("Issuer private key does not match the provisioned trust root.")
    new_epoch=old_credential.epoch+1
    unsigned=RotationStatement(old_credential.peer_id,old_credential.key_id,new_key_id,
        old_credential.epoch,new_epoch,public_key_hex(new_private_key),old_credential.issuer_id,"","","")
    payload=_rotation_payload(unsigned)
    statement=RotationStatement(unsigned.peer_id,unsigned.old_key_id,unsigned.new_key_id,
        unsigned.old_epoch,unsigned.new_epoch,unsigned.new_public_key_hex,unsigned.issuer_id,
        old_private_key.sign(payload).hex(),new_private_key.sign(payload).hex(),
        issuer_private_key.sign(payload).hex())
    old=Ed25519Credential(old_credential.peer_id,old_credential.key_id,
        old_credential.public_key_hex,old_credential.epoch,old_credential.issuer_id)
    new=Ed25519Credential(old_credential.peer_id,new_key_id,statement.new_public_key_hex,
        new_epoch,old_credential.issuer_id)
    creds={x.key_id:x for x in store.credentials}; creds[new_key_id]=new
    epochs=dict(store.current_epochs); epochs[old_credential.peer_id]=new_epoch
    return TrustStore(store.roots,tuple(sorted(creds.values(),key=lambda x:x.key_id)),
        store.revoked_key_ids,tuple(sorted(epochs.items()))),statement

def verify_rotation(statement: RotationStatement, *, old_credential: Ed25519Credential,
                    trust_store: TrustStore) -> bool:
    if (statement.peer_id!=old_credential.peer_id or statement.old_key_id!=old_credential.key_id
        or statement.old_epoch!=old_credential.epoch or statement.new_epoch!=statement.old_epoch+1
        or statement.issuer_id!=old_credential.issuer_id or statement.old_key_id in trust_store.revoked_key_ids
        or not _hex(statement.new_public_key_hex,32)):
        return False
    payload=_rotation_payload(statement); roots=dict(trust_store.roots)
    if statement.issuer_id not in roots:
        return False
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(old_credential.public_key_hex)).verify(
            bytes.fromhex(statement.old_signature_hex),payload)
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(statement.new_public_key_hex)).verify(
            bytes.fromhex(statement.new_confirmation_hex),payload)
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(roots[statement.issuer_id])).verify(
            bytes.fromhex(statement.issuer_signature_hex),payload)
    except (InvalidSignature,ValueError):
        return False
    return True

def revoke_key(store: TrustStore, *, key_id: str) -> TrustStore:
    if key_id not in {x.key_id for x in store.credentials}:
        raise ValueError("Cannot revoke an unregistered key.")
    return TrustStore(store.roots,store.credentials,store.revoked_key_ids|{key_id},store.current_epochs)

def verify_peer_signature(store: TrustStore, *, peer_id: str, key_id: str,
                          message: bytes, signature_hex: str) -> CredentialStatus:
    credential=next((x for x in store.credentials if x.peer_id==peer_id and x.key_id==key_id),None)
    if credential is None:
        return CredentialStatus.INVALID_CREDENTIAL
    if key_id in store.revoked_key_ids:
        return CredentialStatus.KEY_REVOKED
    if dict(store.current_epochs).get(peer_id)!=credential.epoch:
        return CredentialStatus.STALE_EPOCH
    if not _hex(signature_hex,64):
        return CredentialStatus.INVALID_CREDENTIAL
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(credential.public_key_hex)).verify(
            bytes.fromhex(signature_hex),message)
    except (InvalidSignature,ValueError):
        return CredentialStatus.INVALID_CREDENTIAL
    return CredentialStatus.TRUSTED
