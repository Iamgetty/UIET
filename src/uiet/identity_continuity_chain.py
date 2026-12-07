"""STEP-080: identity continuity across changing representations.

A stable Ed25519 public-key fingerprint identifies the signing identity.
Each versioned payload digest is signed and linked to the prior signed record.
This is an operational cryptographic identity model, not an ontological claim.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import re

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey,
)


SCHEMA = "uiet.identity-continuity.v1"
ZERO_DIGEST = "0" * 64
_HEX32 = re.compile(r"^[0-9a-f]{64}$")
_HEX64 = re.compile(r"^[0-9a-f]{128}$")


class IdentityContinuityStatus:
    VERIFIED = "VERIFIED"
    IDENTITY_MISMATCH = "IDENTITY_MISMATCH"
    INVALID_SIGNATURE = "INVALID_SIGNATURE"
    BROKEN_CHAIN = "BROKEN_CHAIN"
    INVALID_RECORD = "INVALID_RECORD"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


@dataclass(frozen=True, slots=True)
class IdentityVersionRecord:
    schema: str
    identity_fingerprint_sha256: str
    sequence: int
    payload_sha256: str
    previous_record_sha256: str
    signature_hex: str


@dataclass(frozen=True, slots=True)
class IdentityContinuityAudit:
    status: str
    identity_fingerprint_sha256: str
    verified_sequences: tuple[int, ...]
    payload_digests: tuple[str, ...]
    representation_changed: bool
    dependencies: tuple[str, ...]
    limitations: tuple[str, ...]


def _public_key_bytes(private_key: Ed25519PrivateKey) -> bytes:
    return private_key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )


def identity_fingerprint(public_key_bytes: bytes) -> str:
    if not isinstance(public_key_bytes, bytes) or len(public_key_bytes) != 32:
        raise ValueError("Ed25519 public key must be exactly 32 bytes.")
    return sha256(b"UIET-STEP-080-IDENTITY\x00" + public_key_bytes).hexdigest()


def _record_payload(*, fingerprint: str, sequence: int,
                    payload_digest: str, previous_digest: str) -> bytes:
    value = {
        "schema": SCHEMA,
        "identity_fingerprint_sha256": fingerprint,
        "sequence": sequence,
        "payload_sha256": payload_digest,
        "previous_record_sha256": previous_digest,
    }
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii")


def _record_digest(record: IdentityVersionRecord) -> str:
    payload = _record_payload(
        fingerprint=record.identity_fingerprint_sha256,
        sequence=record.sequence,
        payload_digest=record.payload_sha256,
        previous_digest=record.previous_record_sha256,
    )
    return sha256(payload + bytes.fromhex(record.signature_hex)).hexdigest()


def create_identity_version_chain(
    payload_versions: tuple[bytes, ...], private_key: Ed25519PrivateKey,
) -> tuple[IdentityVersionRecord, ...]:
    """Sign a sequence of changing payload versions under one identity key."""
    if not isinstance(private_key, Ed25519PrivateKey):
        raise ValueError("An Ed25519 private key is required.")
    if not isinstance(payload_versions, tuple) or not payload_versions:
        raise ValueError("At least one payload version is required as a tuple.")
    if any(not isinstance(payload, bytes) or not payload for payload in payload_versions):
        raise ValueError("Every payload version must be non-empty bytes.")
    if len({sha256(payload).digest() for payload in payload_versions}) < 1:
        raise ValueError("Invalid payload version sequence.")
    fingerprint = identity_fingerprint(_public_key_bytes(private_key))
    previous = ZERO_DIGEST
    records: list[IdentityVersionRecord] = []
    for sequence, payload in enumerate(payload_versions, start=1):
        payload_digest = sha256(payload).hexdigest()
        signed_bytes = _record_payload(
            fingerprint=fingerprint, sequence=sequence,
            payload_digest=payload_digest, previous_digest=previous,
        )
        signature = private_key.sign(signed_bytes).hex()
        record = IdentityVersionRecord(
            SCHEMA, fingerprint, sequence, payload_digest, previous, signature
        )
        records.append(record)
        previous = _record_digest(record)
    return tuple(records)


def audit_identity_version_chain(
    *, payload_versions: tuple[bytes, ...],
    records: tuple[IdentityVersionRecord, ...],
    public_key_bytes: bytes,
) -> IdentityContinuityAudit:
    """Verify one stable signing identity across a complete ordered version chain."""
    dependencies = (
        "Ed25519 public key",
        "identity fingerprint derivation",
        "ordered signed version records",
        "payload bytes or independently trusted payload digests",
        "signature verification algorithm",
    )
    limitations = (
        "The public key is the operational identity anchor; this does not establish a human, legal, or ontological identity.",
        "The private signing key and signed record chain are information-bearing dependencies.",
        "A verifier cannot detect an alternative chain it never receives; external checkpoints or gossip would be needed for split-view detection.",
        "The supplied payload bytes and records are caller-provided; this function does not establish their custody, trusted time, or completeness.",
        "This does not demonstrate identity continuity after all identity-bearing and correspondence-bearing information is erased, nor carrier-free or storage-independent existence.",
    )
    if not isinstance(public_key_bytes, bytes) or len(public_key_bytes) != 32:
        return IdentityContinuityAudit(
            IdentityContinuityStatus.INSUFFICIENT_EVIDENCE, "", (), (), False,
            dependencies, ("A 32-byte Ed25519 public key is required.", *limitations),
        )
    fingerprint = identity_fingerprint(public_key_bytes)
    try:
        public_key = Ed25519PublicKey.from_public_bytes(public_key_bytes)
    except ValueError:
        return IdentityContinuityAudit(
            IdentityContinuityStatus.INVALID_RECORD, fingerprint, (), (), False,
            dependencies, ("Malformed Ed25519 public key.", *limitations),
        )
    if not isinstance(payload_versions, tuple) or not isinstance(records, tuple) or not payload_versions or len(payload_versions) != len(records):
        return IdentityContinuityAudit(
            IdentityContinuityStatus.INSUFFICIENT_EVIDENCE, fingerprint, (), (), False,
            dependencies, ("A non-empty, one-to-one ordered payload and record sequence is required.", *limitations),
        )
    if any(not isinstance(payload, bytes) or not payload for payload in payload_versions):
        return IdentityContinuityAudit(
            IdentityContinuityStatus.INVALID_RECORD, fingerprint, (), (), False,
            dependencies, ("Payload versions must be non-empty bytes.", *limitations),
        )
    previous = ZERO_DIGEST
    verified: list[int] = []
    digests: list[str] = []
    for expected_sequence, (payload, record) in enumerate(zip(payload_versions, records), start=1):
        if not isinstance(record, IdentityVersionRecord):
            return IdentityContinuityAudit(
                IdentityContinuityStatus.INVALID_RECORD, fingerprint, tuple(verified),
                tuple(digests), len(set(digests)) > 1, dependencies,
                ("A chain entry is not an IdentityVersionRecord.", *limitations),
            )
        if record.identity_fingerprint_sha256 != fingerprint:
            return IdentityContinuityAudit(
                IdentityContinuityStatus.IDENTITY_MISMATCH, fingerprint,
                tuple(verified), tuple(digests), len(set(digests)) > 1,
                dependencies, (f"Identity fingerprint mismatch at sequence {expected_sequence}.", *limitations),
            )
        if (record.schema != SCHEMA or record.sequence != expected_sequence
                or record.previous_record_sha256 != previous
                or not isinstance(record.payload_sha256, str)
                or not _HEX32.fullmatch(record.payload_sha256)
                or not isinstance(record.signature_hex, str)
                or not _HEX64.fullmatch(record.signature_hex)):
            return IdentityContinuityAudit(
                IdentityContinuityStatus.BROKEN_CHAIN, fingerprint,
                tuple(verified), tuple(digests), len(set(digests)) > 1,
                dependencies, (f"Record structure or predecessor link invalid at sequence {expected_sequence}.", *limitations),
            )
        actual_digest = sha256(payload).hexdigest()
        if actual_digest != record.payload_sha256:
            return IdentityContinuityAudit(
                IdentityContinuityStatus.INVALID_RECORD, fingerprint,
                tuple(verified), tuple(digests), len(set(digests)) > 1,
                dependencies, (f"Payload digest mismatch at sequence {expected_sequence}.", *limitations),
            )
        try:
            public_key.verify(
                bytes.fromhex(record.signature_hex),
                _record_payload(
                    fingerprint=fingerprint, sequence=record.sequence,
                    payload_digest=record.payload_sha256,
                    previous_digest=record.previous_record_sha256,
                ),
            )
        except (InvalidSignature, ValueError):
            return IdentityContinuityAudit(
                IdentityContinuityStatus.INVALID_SIGNATURE, fingerprint,
                tuple(verified), tuple(digests), len(set(digests)) > 1,
                dependencies, (f"Signature invalid at sequence {expected_sequence}.", *limitations),
            )
        verified.append(expected_sequence)
        digests.append(actual_digest)
        previous = _record_digest(record)
    return IdentityContinuityAudit(
        IdentityContinuityStatus.VERIFIED, fingerprint, tuple(verified),
        tuple(digests), len(set(digests)) > 1, dependencies, limitations,
    )
