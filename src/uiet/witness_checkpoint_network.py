"""STEP-065 Ed25519 witness checkpoint receipts and client fork detection.

This is an independent-key receipt layer over transparency tree heads. It
validates cryptographic signatures and declared diversity separately; domain
labels are governance claims, not proof of real-world independence.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import hashlib
import json
from typing import Mapping, Sequence

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey,
)

from .transparency_gossip import TreeHead


SCHEMA = "uiet.witness-checkpoint.v1"


def _canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True) + "\n").encode("utf-8")


def _hex(value: str, size: int) -> bool:
    return (isinstance(value, str) and len(value) == size * 2
            and all(c in "0123456789abcdef" for c in value))


def _head_payload(head: TreeHead, sequence: int, previous_checkpoint: str | None) -> bytes:
    return _canonical({
        "schema": SCHEMA, "log_id": head.log_id, "tree_size": head.tree_size,
        "root_sha256": head.root_sha256, "sequence": sequence,
        "previous_checkpoint_sha256": previous_checkpoint,
    })


@dataclass(frozen=True, slots=True)
class WitnessIdentity:
    witness_id: str
    key_id: str
    public_key_hex: str
    administrator_domain: str
    custody_domain: str
    infrastructure_domain: str
    revoked: bool = False


@dataclass(frozen=True, slots=True)
class CheckpointReceipt:
    witness_id: str
    key_id: str
    signature_hex: str


@dataclass(frozen=True, slots=True)
class WitnessedCheckpoint:
    head: TreeHead
    sequence: int
    previous_checkpoint_sha256: str | None
    receipts: tuple[CheckpointReceipt, ...]


@dataclass(frozen=True, slots=True)
class WitnessDiversityRequirements:
    signature_quorum: int
    administrator_domains: int
    custody_domains: int
    infrastructure_domains: int


class CheckpointStatus(str, Enum):
    ACCEPTED_INITIAL = "ACCEPTED_INITIAL"
    ACCEPTED_ADVANCED = "ACCEPTED_ADVANCED"
    REPEATED = "REPEATED"
    FORK_DETECTED = "FORK_DETECTED"
    ROLLBACK_DETECTED = "ROLLBACK_DETECTED"
    GAP_OR_BAD_PREDECESSOR = "GAP_OR_BAD_PREDECESSOR"
    INVALID_QUORUM = "INVALID_QUORUM"
    INVALID_DIVERSITY = "INVALID_DIVERSITY"
    INVALID_CHECKPOINT = "INVALID_CHECKPOINT"
    INVALID_CONSISTENCY_PROOF = "INVALID_CONSISTENCY_PROOF"


@dataclass(frozen=True, slots=True)
class CheckpointView:
    checkpoint_sha256: str | None = None
    log_id: str | None = None
    sequence: int = 0
    tree_size: int = 0
    root_sha256: str | None = None


@dataclass(frozen=True, slots=True)
class CheckpointAssessment:
    status: CheckpointStatus
    view: CheckpointView
    valid_witness_ids: tuple[str, ...]
    administrator_domain_count: int
    custody_domain_count: int
    infrastructure_domain_count: int
    issues: tuple[str, ...]
    previous_checkpoint_sha256: str | None = None
    declared_independence_only: bool = True
    trusted_timestamp_established: bool = False


def checkpoint_digest(checkpoint: WitnessedCheckpoint) -> str:
    return hashlib.sha256(_head_payload(
        checkpoint.head, checkpoint.sequence,
        checkpoint.previous_checkpoint_sha256,
    )).hexdigest()


def sign_checkpoint(
    head: TreeHead, *, sequence: int, previous_checkpoint_sha256: str | None,
    witness_id: str, key_id: str, private_key: Ed25519PrivateKey,
) -> CheckpointReceipt:
    if not witness_id.strip() or not key_id.strip():
        raise ValueError("Witness and key IDs are required.")
    payload = _head_payload(head, sequence, previous_checkpoint_sha256)
    return CheckpointReceipt(witness_id, key_id, private_key.sign(payload).hex())


def verify_checkpoint(
    checkpoint: WitnessedCheckpoint, *,
    identities: Sequence[WitnessIdentity],
    requirements: WitnessDiversityRequirements,
    compromised_administrator_domains: frozenset[str] = frozenset(),
    compromised_custody_domains: frozenset[str] = frozenset(),
    compromised_infrastructure_domains: frozenset[str] = frozenset(),
) -> CheckpointAssessment:
    thresholds = (requirements.signature_quorum, requirements.administrator_domains,
                  requirements.custody_domains, requirements.infrastructure_domains)
    if any(not isinstance(v, int) or isinstance(v, bool) or v < 1 for v in thresholds):
        return CheckpointAssessment(CheckpointStatus.INVALID_DIVERSITY, CheckpointView(),
                                    (), 0, 0, 0, ("All thresholds must be positive integers.",))
    head = checkpoint.head
    if (head.schema != "uiet.transparency.tree-head.v1" or not head.log_id.strip()
        or not isinstance(head.tree_size, int) or isinstance(head.tree_size, bool)
        or head.tree_size < 0 or not _hex(head.root_sha256, 32)
        or not isinstance(checkpoint.sequence, int) or isinstance(checkpoint.sequence, bool)
        or checkpoint.sequence < 1
        or (checkpoint.previous_checkpoint_sha256 is not None
            and not _hex(checkpoint.previous_checkpoint_sha256, 32))):
        return CheckpointAssessment(CheckpointStatus.INVALID_CHECKPOINT, CheckpointView(),
                                    (), 0, 0, 0, ("Checkpoint fields are invalid.",))
    records = {}
    for item in identities:
        if (item.witness_id and item.key_id and _hex(item.public_key_hex, 32)
            and item.administrator_domain and item.custody_domain
            and item.infrastructure_domain and item.witness_id not in records):
            records[item.witness_id] = item
    valid = []
    seen = set()
    payload = _head_payload(head, checkpoint.sequence,
                            checkpoint.previous_checkpoint_sha256)
    for receipt in checkpoint.receipts:
        if receipt.witness_id in seen:
            continue
        seen.add(receipt.witness_id)
        record = records.get(receipt.witness_id)
        if (record is None or record.revoked or receipt.key_id != record.key_id
            or not _hex(receipt.signature_hex, 64)):
            continue
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(record.public_key_hex)).verify(
                bytes.fromhex(receipt.signature_hex), payload)
        except (InvalidSignature, ValueError):
            continue
        if (record.administrator_domain in compromised_administrator_domains
            or record.custody_domain in compromised_custody_domains
            or record.infrastructure_domain in compromised_infrastructure_domains):
            continue
        valid.append(record)
    admins = {x.administrator_domain for x in valid}
    custody = {x.custody_domain for x in valid}
    infrastructure = {x.infrastructure_domain for x in valid}
    if len(valid) < requirements.signature_quorum:
        status = CheckpointStatus.INVALID_QUORUM
    elif (len(admins) < requirements.administrator_domains
          or len(custody) < requirements.custody_domains
          or len(infrastructure) < requirements.infrastructure_domains):
        status = CheckpointStatus.INVALID_DIVERSITY
    else:
        status = CheckpointStatus.ACCEPTED_INITIAL
    digest = checkpoint_digest(checkpoint)
    return CheckpointAssessment(
        status, CheckpointView(digest, head.log_id, checkpoint.sequence,
                               head.tree_size, head.root_sha256),
        tuple(x.witness_id for x in valid), len(admins), len(custody),
        len(infrastructure),
        (() if status is CheckpointStatus.ACCEPTED_INITIAL else
         ("Witness signature quorum or declared diversity requirements were not met.",)),
        checkpoint.previous_checkpoint_sha256,
    )


def candidate_previous_digest(candidate: CheckpointAssessment) -> str | None:
    """Return the signed predecessor digest retained in the checkpoint assessment.

    The assessment view intentionally stores only the checkpoint digest, so this
    helper is replaced by an explicit field on the assessment below.
    """
    return candidate.previous_checkpoint_sha256


def observe_checkpoint(
    prior: CheckpointView, candidate: CheckpointAssessment,
) -> CheckpointAssessment:
    """Apply a verified checkpoint without replacing state on rollback or fork."""
    if candidate.status is not CheckpointStatus.ACCEPTED_INITIAL:
        return candidate
    new = candidate.view
    if prior.checkpoint_sha256 is None:
        return candidate
    if prior.log_id != new.log_id:
        return CheckpointAssessment(CheckpointStatus.INVALID_CHECKPOINT, prior,
            candidate.valid_witness_ids, candidate.administrator_domain_count,
            candidate.custody_domain_count, candidate.infrastructure_domain_count,
            ("Checkpoint belongs to a different transparency log.",))
    if new.sequence < prior.sequence or new.tree_size < prior.tree_size:
        return CheckpointAssessment(CheckpointStatus.ROLLBACK_DETECTED, prior,
            candidate.valid_witness_ids, candidate.administrator_domain_count,
            candidate.custody_domain_count, candidate.infrastructure_domain_count,
            ("Checkpoint sequence or tree size moved backwards.",))
    if new.sequence == prior.sequence:
        status = (CheckpointStatus.REPEATED if new.checkpoint_sha256 == prior.checkpoint_sha256
                  else CheckpointStatus.FORK_DETECTED)
        return CheckpointAssessment(status, prior, candidate.valid_witness_ids,
            candidate.administrator_domain_count, candidate.custody_domain_count,
            candidate.infrastructure_domain_count,
            (() if status is CheckpointStatus.REPEATED else
             ("Conflicting checkpoint digest at the same sequence.",)))
    if (new.sequence != prior.sequence + 1
        or candidate.view.checkpoint_sha256 is None
        or candidate_previous_digest(candidate) != prior.checkpoint_sha256):
        return CheckpointAssessment(CheckpointStatus.GAP_OR_BAD_PREDECESSOR, prior,
            candidate.valid_witness_ids, candidate.administrator_domain_count,
            candidate.custody_domain_count, candidate.infrastructure_domain_count,
            ("Checkpoint sequence is not the immediate successor or its signed predecessor digest does not match the retained checkpoint.",))
    return CheckpointAssessment(CheckpointStatus.ACCEPTED_ADVANCED, new,
        candidate.valid_witness_ids, candidate.administrator_domain_count,
        candidate.custody_domain_count, candidate.infrastructure_domain_count, ())
