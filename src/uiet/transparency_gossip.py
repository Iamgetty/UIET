"""STEP-042 witnessed Merkle transparency and client gossip prototype.

The consistency proof intentionally carries the complete prior leaf-hash prefix
and appended leaf hashes. This is a simple auditable v0.1 proof format, not an
efficient RFC 6962 consistency proof. It exposes hashes, not source event data.
"""
from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Sequence


def _digest(value: str) -> bool:
    return (
        isinstance(value, str) and len(value) == 64
        and all(char in "0123456789abcdef" for char in value)
    )


def _leaf_hash(event_digest: str) -> bytes:
    if not _digest(event_digest):
        raise ValueError("Event digests must be lowercase SHA-256 hex strings.")
    return hashlib.sha256(b"\x00" + bytes.fromhex(event_digest)).digest()


def _node_hash(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()


def _root_hash(leaves: Sequence[bytes]) -> bytes:
    """Merkle Tree Hash using the largest power-of-two left subtree."""
    if not leaves:
        return hashlib.sha256(b"").digest()
    if len(leaves) == 1:
        return leaves[0]
    split = 1 << ((len(leaves) - 1).bit_length() - 1)
    return _node_hash(_root_hash(leaves[:split]), _root_hash(leaves[split:]))


def _canonical_head(head: "TreeHead") -> bytes:
    payload = {
        "schema": head.schema,
        "log_id": head.log_id,
        "tree_size": head.tree_size,
        "root_sha256": head.root_sha256,
    }
    return (json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n").encode()


@dataclass(frozen=True, slots=True)
class TreeHead:
    schema: str
    log_id: str
    tree_size: int
    root_sha256: str


@dataclass(frozen=True, slots=True)
class WitnessSignature:
    witness_id: str
    algorithm: str
    signature_hex: str


class WitnessAuthenticator:
    """HMAC test authenticator; shared-key holders can impersonate a witness."""

    def __init__(self, *, witness_id: str, secret: bytes) -> None:
        if not witness_id.strip() or not isinstance(secret, bytes) or len(secret) < 32:
            raise ValueError("Witness ID and at least 32 secret bytes are required.")
        self.witness_id = witness_id
        self._secret = secret

    def sign(self, head: TreeHead) -> WitnessSignature:
        signature = hmac.new(self._secret, _canonical_head(head), hashlib.sha256).hexdigest()
        return WitnessSignature(self.witness_id, "HMAC-SHA256", signature)

    def verify(self, head: TreeHead, signature: WitnessSignature) -> bool:
        if (
            not isinstance(signature, WitnessSignature)
            or signature.witness_id != self.witness_id
            or signature.algorithm != "HMAC-SHA256"
            or not _digest(signature.signature_hex)
        ):
            return False
        expected = self.sign(head).signature_hex
        return hmac.compare_digest(expected, signature.signature_hex)


@dataclass(frozen=True, slots=True)
class WitnessedTreeHead:
    head: TreeHead
    signatures: tuple[WitnessSignature, ...]


@dataclass(frozen=True, slots=True)
class InclusionProof:
    leaf_index: int
    tree_size: int
    audit_path: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ConsistencyProof:
    old_size: int
    new_size: int
    prior_leaf_hashes: tuple[str, ...]
    appended_leaf_hashes: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class TransparencyLog:
    log_id: str
    event_digests: tuple[str, ...] = ()

    def append(self, event_digest: str) -> "TransparencyLog":
        _leaf_hash(event_digest)
        return TransparencyLog(self.log_id, self.event_digests + (event_digest,))

    @property
    def tree_head(self) -> TreeHead:
        leaves = tuple(_leaf_hash(item) for item in self.event_digests)
        return TreeHead("uiet.transparency.tree-head.v1", self.log_id,
                        len(leaves), _root_hash(leaves).hex())

    def inclusion_proof(self, index: int) -> InclusionProof:
        leaves = tuple(_leaf_hash(item) for item in self.event_digests)
        if index < 0 or index >= len(leaves):
            raise IndexError("Leaf index is outside the tree.")
        return InclusionProof(index, len(leaves), tuple(
            value.hex() for value in _inclusion_path(leaves, index)
        ))

    def consistency_proof(self, old_size: int) -> ConsistencyProof:
        if old_size < 0 or old_size > len(self.event_digests):
            raise ValueError("Old tree size must be within the current tree.")
        return ConsistencyProof(
            old_size, len(self.event_digests),
            tuple(value.hex() for value in (
                _leaf_hash(item) for item in self.event_digests[:old_size]
            )),
            tuple(value.hex() for value in (
                _leaf_hash(item) for item in self.event_digests[old_size:]
            )),
        )

    def witnessed(self, witnesses: Sequence[WitnessAuthenticator]) -> WitnessedTreeHead:
        head = self.tree_head
        return WitnessedTreeHead(head, tuple(witness.sign(head) for witness in witnesses))


def _inclusion_path(leaves: Sequence[bytes], index: int) -> list[bytes]:
    if len(leaves) == 1:
        return []
    split = 1 << ((len(leaves) - 1).bit_length() - 1)
    if index < split:
        return _inclusion_path(leaves[:split], index) + [_root_hash(leaves[split:])]
    return _inclusion_path(leaves[split:], index - split) + [_root_hash(leaves[:split])]


def verify_inclusion(event_digest: str, proof: InclusionProof, head: TreeHead) -> bool:
    try:
        if (
            proof.tree_size != head.tree_size or proof.leaf_index < 0
            or proof.leaf_index >= proof.tree_size or not _digest(head.root_sha256)
        ):
            return False
        current = _leaf_hash(event_digest)
        index, last = proof.leaf_index, proof.tree_size - 1
        for sibling_hex in proof.audit_path:
            if not _digest(sibling_hex):
                return False
            sibling = bytes.fromhex(sibling_hex)
            if index & 1 or index == last:
                current = _node_hash(sibling, current)
                while index and not (index & 1):
                    index >>= 1
                    last >>= 1
            else:
                current = _node_hash(current, sibling)
            index >>= 1
            last >>= 1
        return current.hex() == head.root_sha256
    except (ValueError, TypeError):
        return False


def verify_consistency(proof: ConsistencyProof, old_head: TreeHead, new_head: TreeHead) -> bool:
    """Verify that new tree is the old tree plus an ordered suffix."""
    try:
        if (
            proof.old_size != old_head.tree_size
            or proof.new_size != new_head.tree_size
            or proof.old_size > proof.new_size
            or old_head.log_id != new_head.log_id
            or not _digest(old_head.root_sha256)
            or not _digest(new_head.root_sha256)
            or len(proof.prior_leaf_hashes) != proof.old_size
            or len(proof.appended_leaf_hashes) != proof.new_size - proof.old_size
        ):
            return False
        all_hex = proof.prior_leaf_hashes + proof.appended_leaf_hashes
        if any(not _digest(item) for item in all_hex):
            return False
        prior = [bytes.fromhex(item) for item in proof.prior_leaf_hashes]
        suffix = [bytes.fromhex(item) for item in proof.appended_leaf_hashes]
        if _root_hash(prior).hex() != old_head.root_sha256:
            return False
        return _root_hash(prior + suffix).hex() == new_head.root_sha256
    except (ValueError, TypeError):
        return False


@dataclass(frozen=True, slots=True)
class WitnessPolicy:
    authenticator: WitnessAuthenticator


class GossipStatus(str, Enum):
    ACCEPTED_INITIAL = "ACCEPTED_INITIAL"
    ACCEPTED_CONSISTENT = "ACCEPTED_CONSISTENT"
    REPEATED_HEAD = "REPEATED_HEAD"
    FORK_DETECTED = "FORK_DETECTED"
    ROLLBACK_DETECTED = "ROLLBACK_DETECTED"
    INVALID_WITNESS_QUORUM = "INVALID_WITNESS_QUORUM"
    INVALID_CONSISTENCY_PROOF = "INVALID_CONSISTENCY_PROOF"


@dataclass(frozen=True, slots=True)
class ClientView:
    """Client-retained prior tree head; persistence is the client's responsibility."""
    head: TreeHead | None = None


@dataclass(frozen=True, slots=True)
class GossipResult:
    status: GossipStatus
    view: ClientView
    valid_witness_ids: tuple[str, ...]
    issues: tuple[str, ...]
    provider_independence_established: bool = False
    trusted_timestamp_established: bool = False
    storage_independent_existence_established: bool = False


def observe_tree_head(
    view: ClientView,
    witnessed: WitnessedTreeHead,
    *,
    trusted_witnesses: Mapping[str, WitnessPolicy],
    quorum: int,
    consistency_proof: ConsistencyProof | None = None,
) -> GossipResult:
    head = witnessed.head
    valid_ids: list[str] = []
    for signature in witnessed.signatures:
        policy = trusted_witnesses.get(signature.witness_id)
        if policy and policy.authenticator.verify(head, signature):
            valid_ids.append(signature.witness_id)
    valid_ids = list(dict.fromkeys(valid_ids))
    if quorum < 1 or quorum > len(trusted_witnesses) or len(valid_ids) < quorum:
        return GossipResult(GossipStatus.INVALID_WITNESS_QUORUM, view,
                            tuple(valid_ids), ("Trusted witness quorum was not met.",))
    if (
        head.schema != "uiet.transparency.tree-head.v1"
        or not head.log_id.strip() or head.tree_size < 0
        or not _digest(head.root_sha256)
    ):
        return GossipResult(GossipStatus.INVALID_WITNESS_QUORUM, view,
                            tuple(valid_ids), ("Tree head structure is invalid.",))
    previous = view.head
    if previous is None:
        return GossipResult(GossipStatus.ACCEPTED_INITIAL, ClientView(head), tuple(valid_ids), ())
    if previous.log_id != head.log_id:
        return GossipResult(GossipStatus.INVALID_CONSISTENCY_PROOF, view,
                            tuple(valid_ids), ("Tree head belongs to a different log.",))
    if head.tree_size < previous.tree_size:
        return GossipResult(GossipStatus.ROLLBACK_DETECTED, view, tuple(valid_ids),
                            ("Observed tree is smaller than the client's retained tree.",))
    if head.tree_size == previous.tree_size:
        if head.root_sha256 != previous.root_sha256:
            return GossipResult(GossipStatus.FORK_DETECTED, view, tuple(valid_ids),
                                ("Different roots were observed at the same tree size.",))
        return GossipResult(GossipStatus.REPEATED_HEAD, view, tuple(valid_ids), ())
    if consistency_proof is None or not verify_consistency(consistency_proof, previous, head):
        return GossipResult(GossipStatus.INVALID_CONSISTENCY_PROOF, view, tuple(valid_ids),
                            ("A valid append-only consistency proof was not supplied.",))
    return GossipResult(GossipStatus.ACCEPTED_CONSISTENT, ClientView(head), tuple(valid_ids), ())
