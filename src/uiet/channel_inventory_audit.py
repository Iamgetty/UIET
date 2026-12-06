"""STEP-069: incomplete dependency inventories and hidden-channel injection.

This is a bounded simulation over explicitly supplied candidate artifacts.
It does not establish that a real system's candidate universe is exhaustive.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Sequence


class ChannelStatus(str, Enum):
    DECLARED = "DECLARED"
    UNDECLARED_DISCOVERED = "UNDECLARED_DISCOVERED"
    UNDECLARED_UNOBSERVED = "UNDECLARED_UNOBSERVED"
    CONFLICTING_PAYLOAD = "CONFLICTING_PAYLOAD"
    INVALID_ARTIFACT = "INVALID_ARTIFACT"


@dataclass(frozen=True, slots=True)
class ChannelArtifact:
    channel_id: str
    payload: bytes
    evaluator_can_observe: bool = True


@dataclass(frozen=True, slots=True)
class ChannelFinding:
    channel_id: str
    status: ChannelStatus
    matches_target: bool
    carries_payload: bool


@dataclass(frozen=True, slots=True)
class InventoryAudit:
    target_digest_sha256: str
    findings: tuple[ChannelFinding, ...]
    declared_match_count: int
    undeclared_match_count: int
    unobserved_undeclared_count: int
    conflicting_channel_ids: tuple[str, ...]
    bounded_inventory_complete: bool
    exact_recovery_possible_from_observed: bool
    limitations: tuple[str, ...]


def audit_channel_inventory(
    *,
    target_payload: bytes,
    declared_channel_ids: Sequence[str],
    candidate_artifacts: Sequence[ChannelArtifact],
) -> InventoryAudit:
    """Audit declared and injected channels in a finite, supplied candidate set."""
    import hashlib

    if not isinstance(target_payload, bytes) or not target_payload:
        raise ValueError("Target payload must be non-empty bytes.")
    if not declared_channel_ids or any(
        not isinstance(item, str) or not item.strip() for item in declared_channel_ids
    ):
        raise ValueError("At least one non-empty declared channel ID is required.")
    if len(set(declared_channel_ids)) != len(declared_channel_ids):
        raise ValueError("Declared channel IDs must be unique.")
    if any(not isinstance(item, ChannelArtifact) for item in candidate_artifacts):
        raise ValueError("Candidate artifacts must be ChannelArtifact instances.")
    ids = [item.channel_id for item in candidate_artifacts]
    if any(not isinstance(item.channel_id, str) or not item.channel_id.strip()
           for item in candidate_artifacts):
        raise ValueError("Candidate channel IDs must be non-empty.")
    if len(set(ids)) != len(ids):
        raise ValueError("Candidate channel IDs must be unique.")

    declared = set(declared_channel_ids)
    findings = []
    declared_matches = 0
    undeclared_matches = 0
    unobserved_undeclared = 0
    conflicts = []
    for artifact in candidate_artifacts:
        if not isinstance(artifact.payload, bytes) or not artifact.payload:
            findings.append(ChannelFinding(
                artifact.channel_id, ChannelStatus.INVALID_ARTIFACT, False, False
            ))
            continue
        is_declared = artifact.channel_id in declared
        if not artifact.evaluator_can_observe:
            status = (ChannelStatus.DECLARED if is_declared
                      else ChannelStatus.UNDECLARED_UNOBSERVED)
            if not is_declared:
                unobserved_undeclared += 1
            findings.append(ChannelFinding(
                artifact.channel_id, status, False, True
            ))
            continue
        matches = artifact.payload == target_payload
        if matches and is_declared:
            status = ChannelStatus.DECLARED
            declared_matches += 1
        elif matches:
            status = ChannelStatus.UNDECLARED_DISCOVERED
            undeclared_matches += 1
        elif not is_declared and artifact.payload:
            status = ChannelStatus.CONFLICTING_PAYLOAD
            conflicts.append(artifact.channel_id)
        else:
            status = ChannelStatus.DECLARED
        findings.append(ChannelFinding(
            artifact.channel_id, status, matches, True
        ))

    undeclared_seen = any(
        item.status == ChannelStatus.UNDECLARED_DISCOVERED
        for item in findings
    )
    # "Complete" means only that all supplied candidates are declared; it is
    # deliberately not a claim about channels outside the supplied universe.
    bounded_complete = all(item.channel_id in declared for item in candidate_artifacts)
    return InventoryAudit(
        hashlib.sha256(target_payload).hexdigest(),
        tuple(findings),
        declared_matches,
        undeclared_matches,
        unobserved_undeclared,
        tuple(conflicts),
        bounded_complete,
        declared_matches > 0 or undeclared_seen,
        (
            "The candidate artifact list is a supplied finite universe, not a proof of exhaustive discovery.",
            "An unobserved channel cannot be ruled out by this audit.",
            "A matching artifact is an information-bearing representation, not carrier-free existence.",
            "A digest match establishes byte equality only; it does not establish provenance, custody, or truth.",
        ),
    )
