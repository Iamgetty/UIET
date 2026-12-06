"""STEP-066 integrated witness, trust-provisioning and Merkle-consistency gate.

A client advances only when the candidate checkpoint has a valid Ed25519
witness quorum, meets declared diversity, links to the retained checkpoint,
and carries a valid STEP-042 append-only consistency proof.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .transparency_gossip import ConsistencyProof, TreeHead, verify_consistency
from .witness_checkpoint_network import (
    CheckpointAssessment, CheckpointStatus, CheckpointView,
    WitnessDiversityRequirements, WitnessIdentity, WitnessedCheckpoint,
    observe_checkpoint, verify_checkpoint,
)


@dataclass(frozen=True, slots=True)
class IntegratedCheckpointResult:
    assessment: CheckpointAssessment
    prior_tree_head: TreeHead | None
    accepted_tree_head: TreeHead | None
    consistency_verified: bool
    state_advanced: bool


def observe_consistent_checkpoint(
    prior_view: CheckpointView,
    prior_tree_head: TreeHead | None,
    checkpoint: WitnessedCheckpoint,
    *,
    identities: Sequence[WitnessIdentity],
    requirements: WitnessDiversityRequirements,
    consistency_proof: ConsistencyProof | None = None,
    compromised_administrator_domains: frozenset[str] = frozenset(),
    compromised_custody_domains: frozenset[str] = frozenset(),
    compromised_infrastructure_domains: frozenset[str] = frozenset(),
) -> IntegratedCheckpointResult:
    """Verify signatures, predecessor linkage and Merkle append-only continuity."""
    candidate = verify_checkpoint(
        checkpoint, identities=identities, requirements=requirements,
        compromised_administrator_domains=compromised_administrator_domains,
        compromised_custody_domains=compromised_custody_domains,
        compromised_infrastructure_domains=compromised_infrastructure_domains,
    )
    if candidate.status is not CheckpointStatus.ACCEPTED_INITIAL:
        return IntegratedCheckpointResult(candidate, prior_tree_head, prior_tree_head,
                                          False, False)
    if prior_view.checkpoint_sha256 is None:
        if (prior_tree_head is not None or prior_view.sequence != 0
            or checkpoint.sequence != 1
            or checkpoint.previous_checkpoint_sha256 is not None):
            rejected = _reject(candidate, CheckpointStatus.INVALID_CHECKPOINT,
                               "Initial checkpoint must start at sequence 1 with no predecessor and an empty retained view.")
            return IntegratedCheckpointResult(rejected, prior_tree_head, prior_tree_head,
                                              False, False)
        advanced = observe_checkpoint(prior_view, candidate)
        return IntegratedCheckpointResult(advanced, None, checkpoint.head,
                                          False, advanced.status is CheckpointStatus.ACCEPTED_INITIAL)
    if prior_tree_head is None:
        rejected = _reject(candidate, CheckpointStatus.INVALID_CHECKPOINT,
                           "A retained prior tree head is required.")
        return IntegratedCheckpointResult(rejected, None, None, False, False)
    if (prior_tree_head.log_id != prior_view.log_id
        or prior_tree_head.tree_size != prior_view.tree_size
        or prior_tree_head.root_sha256 != prior_view.root_sha256
        or prior_tree_head.schema != "uiet.transparency.tree-head.v1"):
        rejected = _reject(candidate, CheckpointStatus.INVALID_CHECKPOINT,
                           "Retained checkpoint view does not match retained tree head.")
        return IntegratedCheckpointResult(rejected, prior_tree_head, prior_tree_head,
                                          False, False)
    if consistency_proof is None or not verify_consistency(
        consistency_proof, prior_tree_head, checkpoint.head
    ):
        rejected = _reject(candidate, CheckpointStatus.INVALID_CONSISTENCY_PROOF,
                           "STEP-042 Merkle append-only consistency proof is missing or invalid.")
        return IntegratedCheckpointResult(rejected, prior_tree_head, prior_tree_head,
                                          False, False)
    advanced = observe_checkpoint(prior_view, candidate)
    accepted = advanced.status is CheckpointStatus.ACCEPTED_ADVANCED
    return IntegratedCheckpointResult(
        advanced, prior_tree_head, checkpoint.head if accepted else prior_tree_head,
        accepted, accepted,
    )


def _reject(candidate: CheckpointAssessment, status: CheckpointStatus,
            issue: str) -> CheckpointAssessment:
    return CheckpointAssessment(
        status, candidate.view, candidate.valid_witness_ids,
        candidate.administrator_domain_count, candidate.custody_domain_count,
        candidate.infrastructure_domain_count, (issue,),
        candidate.previous_checkpoint_sha256,
    )
