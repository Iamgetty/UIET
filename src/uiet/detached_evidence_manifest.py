"""STEP-063 detached Ed25519 evidence manifests with explicit trust pinning.

Trust-store provisioning is an out-of-band act. Signature verification authenticates
the signed manifest relative to that trust input; it does not prove trusted time,
physical custody, signer independence, or the truth of the evidence.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
import re
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey,
)

SCHEMA = "uiet.detached-evidence-manifest.v1"
MAX_MANIFEST_BYTES = 64 * 1024
_HEX32 = re.compile(r"^[0-9a-f]{64}$")
_HEX64 = re.compile(r"^[0-9a-f]{128}$")


class ManifestFormatError(ValueError):
    """Malformed or non-canonical detached manifest."""


class ManifestStatus(str):
    TRUSTED_SIGNATURE = "TRUSTED_SIGNATURE"
    UNKNOWN_KEY = "UNKNOWN_KEY"
    REVOKED_KEY = "REVOKED_KEY"
    STALE_EPOCH = "STALE_EPOCH"
    SIGNER_BINDING_MISMATCH = "SIGNER_BINDING_MISMATCH"
    PAYLOAD_DIGEST_MISMATCH = "PAYLOAD_DIGEST_MISMATCH"
    INVALID_SIGNATURE = "INVALID_SIGNATURE"
    INVALID_MANIFEST = "INVALID_MANIFEST"


@dataclass(frozen=True, slots=True)
class TrustedSigningKey:
    signer_id: str
    key_id: str
    public_key_hex: str
    epoch: int


@dataclass(frozen=True, slots=True)
class ManifestTrustStore:
    """Pins must be provisioned independently of the evidence/SUT."""
    keys: tuple[TrustedSigningKey, ...]
    revoked_key_ids: frozenset[str] = frozenset()
    current_epochs: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True, slots=True)
class DetachedEvidenceManifest:
    schema: str
    bundle_sha256: str
    bundle_schema: str
    signer_id: str
    key_id: str
    key_epoch: int
    created_at_claimed_utc: str
    protocol_ref: str
    analysis_ref: str
    reviewer_ref: str


@dataclass(frozen=True, slots=True)
class SignedManifest:
    manifest: DetachedEvidenceManifest
    signature_hex: str


@dataclass(frozen=True, slots=True)
class ManifestVerification:
    status: str
    payload_digest_matches: bool
    signature_valid: bool
    signer_trusted: bool
    claimed_timestamp: str
    trusted_timestamp_established: bool = False
    signer_independence_established: bool = False
    scientific_truth_established: bool = False


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, UnicodeError) as exc:
        raise ManifestFormatError(f"Cannot encode manifest: {exc}") from exc


def _manifest_dict(m: DetachedEvidenceManifest) -> dict[str, Any]:
    return {
        "schema": m.schema,
        "bundle_sha256": m.bundle_sha256,
        "bundle_schema": m.bundle_schema,
        "signer_id": m.signer_id,
        "key_id": m.key_id,
        "key_epoch": m.key_epoch,
        "created_at_claimed_utc": m.created_at_claimed_utc,
        "protocol_ref": m.protocol_ref,
        "analysis_ref": m.analysis_ref,
        "reviewer_ref": m.reviewer_ref,
    }


def _payload(m: DetachedEvidenceManifest) -> bytes:
    return _canonical(_manifest_dict(m))


def _public_hex(key: Ed25519PrivateKey) -> str:
    return key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    ).hex()


def _validate_manifest(m: DetachedEvidenceManifest) -> None:
    if m.schema != SCHEMA:
        raise ManifestFormatError("Unsupported manifest schema.")
    if not isinstance(m.bundle_sha256, str) or not _HEX32.fullmatch(m.bundle_sha256):
        raise ManifestFormatError("bundle_sha256 must be 32-byte lowercase hex.")
    if not all(isinstance(x, str) and x.strip() for x in (
        m.bundle_schema, m.signer_id, m.key_id, m.created_at_claimed_utc,
        m.protocol_ref, m.analysis_ref, m.reviewer_ref,
    )):
        raise ManifestFormatError("All manifest identifiers and references are required.")
    if not isinstance(m.key_epoch, int) or isinstance(m.key_epoch, bool) or m.key_epoch < 1:
        raise ManifestFormatError("key_epoch must be a positive integer.")
    try:
        parsed = datetime.fromisoformat(m.created_at_claimed_utc.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ManifestFormatError("Claimed timestamp must be ISO-8601.") from exc
    if parsed.tzinfo is None:
        raise ManifestFormatError("Claimed timestamp must include a timezone offset.")


def sign_evidence_bundle(
    bundle_bytes: bytes, *, bundle_schema: str, signer_id: str, key_id: str,
    key_epoch: int, created_at_claimed_utc: str, protocol_ref: str,
    analysis_ref: str, reviewer_ref: str, private_key: Ed25519PrivateKey,
) -> SignedManifest:
    """Sign metadata binding the exact bundle digest; private key stays external."""
    if not isinstance(bundle_bytes, bytes) or not bundle_bytes:
        raise ValueError("Non-empty bundle bytes are required.")
    manifest = DetachedEvidenceManifest(
        SCHEMA, sha256(bundle_bytes).hexdigest(), bundle_schema, signer_id,
        key_id, key_epoch, created_at_claimed_utc, protocol_ref,
        analysis_ref, reviewer_ref,
    )
    _validate_manifest(manifest)
    return SignedManifest(manifest, private_key.sign(_payload(manifest)).hex())


def serialize_signed_manifest(signed: SignedManifest) -> bytes:
    _validate_manifest(signed.manifest)
    if not isinstance(signed.signature_hex, str) or not _HEX64.fullmatch(signed.signature_hex):
        raise ManifestFormatError("Ed25519 signature must be 64-byte lowercase hex.")
    raw = {"manifest": _manifest_dict(signed.manifest),
           "signature_hex": signed.signature_hex}
    encoded = _canonical(raw)
    if len(encoded) > MAX_MANIFEST_BYTES:
        raise ManifestFormatError("Manifest exceeds maximum size.")
    return encoded


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise ManifestFormatError(f"Duplicate JSON key: {key}")
        out[key] = value
    return out


def deserialize_signed_manifest(data: bytes) -> SignedManifest:
    if not isinstance(data, bytes) or not data or len(data) > MAX_MANIFEST_BYTES:
        raise ManifestFormatError("Manifest must be non-empty bytes within size limit.")
    try:
        raw = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_pairs,
                         parse_constant=lambda x: (_ for _ in ()).throw(
                             ManifestFormatError(f"Invalid JSON constant: {x}")))
    except ManifestFormatError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ManifestFormatError(f"Invalid manifest JSON: {exc}") from exc
    if not isinstance(raw, dict) or set(raw) != {"manifest", "signature_hex"}:
        raise ManifestFormatError("Manifest envelope fields mismatch.")
    m = raw["manifest"]
    expected = set(_manifest_dict(DetachedEvidenceManifest(
        SCHEMA, "0" * 64, "schema", "signer", "key", 1,
        "2000-01-01T00:00:00Z", "protocol", "analysis", "reviewer"
    )))
    if not isinstance(m, dict) or set(m) != expected:
        raise ManifestFormatError("Signed manifest fields mismatch.")
    if not isinstance(m["key_epoch"], int) or isinstance(m["key_epoch"], bool):
        raise ManifestFormatError("key_epoch must be an integer.")
    manifest = DetachedEvidenceManifest(**m)
    _validate_manifest(manifest)
    signature = raw["signature_hex"]
    if not isinstance(signature, str) or not _HEX64.fullmatch(signature):
        raise ManifestFormatError("Ed25519 signature must be 64-byte lowercase hex.")
    signed = SignedManifest(manifest, signature)
    if serialize_signed_manifest(signed) != data:
        raise ManifestFormatError("Manifest is not in canonical byte form.")
    return signed


def verify_signed_manifest(
    bundle_bytes: bytes, manifest_bytes: bytes, trust_store: ManifestTrustStore,
) -> ManifestVerification:
    """Verify exact bundle digest and detached signature against externally pinned key."""
    try:
        signed = deserialize_signed_manifest(manifest_bytes)
    except ManifestFormatError:
        return ManifestVerification(ManifestStatus.INVALID_MANIFEST, False, False, False, "")
    m = signed.manifest
    digest_matches = isinstance(bundle_bytes, bytes) and sha256(bundle_bytes).hexdigest() == m.bundle_sha256
    if not digest_matches:
        return ManifestVerification(ManifestStatus.PAYLOAD_DIGEST_MISMATCH, False, False, False,
                                    m.created_at_claimed_utc)
    if m.key_id in trust_store.revoked_key_ids:
        return ManifestVerification(ManifestStatus.REVOKED_KEY, True, False, False,
                                    m.created_at_claimed_utc)
    key = next((k for k in trust_store.keys if k.key_id == m.key_id), None)
    if key is None:
        return ManifestVerification(ManifestStatus.UNKNOWN_KEY, True, False, False,
                                    m.created_at_claimed_utc)
    if key.signer_id != m.signer_id:
        return ManifestVerification(ManifestStatus.SIGNER_BINDING_MISMATCH, True, False, False,
                                    m.created_at_claimed_utc)
    current = dict(trust_store.current_epochs).get(key.signer_id, key.epoch)
    if m.key_epoch != key.epoch or m.key_epoch != current:
        return ManifestVerification(ManifestStatus.STALE_EPOCH, True, False, False,
                                    m.created_at_claimed_utc)
    try:
        if not isinstance(key.public_key_hex, str) or not _HEX32.fullmatch(key.public_key_hex):
            raise ValueError("Invalid pinned public key.")
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(key.public_key_hex)).verify(
            bytes.fromhex(signed.signature_hex), _payload(m))
    except (InvalidSignature, ValueError):
        return ManifestVerification(ManifestStatus.INVALID_SIGNATURE, True, False, False,
                                    m.created_at_claimed_utc)
    return ManifestVerification(ManifestStatus.TRUSTED_SIGNATURE, True, True, True,
                                 m.created_at_claimed_utc)


def trusted_signing_key(*, signer_id: str, key_id: str,
                        private_key: Ed25519PrivateKey, epoch: int = 1) -> TrustedSigningKey:
    """Convenience for offline provisioning; distribute the returned public pin out of band."""
    if not signer_id.strip() or not key_id.strip() or epoch < 1:
        raise ValueError("Signer/key IDs and positive epoch are required.")
    return TrustedSigningKey(signer_id, key_id, _public_hex(private_key), epoch)
