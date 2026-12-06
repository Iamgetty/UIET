"""STEP-053: assess identity continuity without relying on a stable label.

Stage references are local evidence coordinates, not identity identifiers. Labels
are descriptive only and never contribute positive continuity evidence. Results
are conditional on the declared evidence inventory and are not metaphysical or
real-world identity proofs.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum


class EvidenceKind(str, Enum):
    DIRECT_CAUSAL = "DIRECT_CAUSAL"
    MUTUAL_RECOGNITION = "MUTUAL_RECOGNITION"
    SHARED_RELATION = "SHARED_RELATION"
    AUTHORIZED_ATTESTATION = "AUTHORIZED_ATTESTATION"
    LABEL_MATCH = "LABEL_MATCH"
    CONTRADICTION = "CONTRADICTION"


class EdgeStatus(str, Enum):
    SUPPORTED_WITHIN_MODEL = "SUPPORTED_WITHIN_MODEL"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    CONTESTED = "CONTESTED"


class GraphStatus(str, Enum):
    CONTINUITY_SUPPORTED_WITHIN_MODEL = "CONTINUITY_SUPPORTED_WITHIN_MODEL"
    INDETERMINATE = "INDETERMINATE"
    CONTESTED = "CONTESTED"
    AMBIGUOUS_SUCCESSORS = "AMBIGUOUS_SUCCESSORS"
    MERGE_AMBIGUITY = "MERGE_AMBIGUITY"
    NO_CANDIDATE = "NO_CANDIDATE"


@dataclass(frozen=True, slots=True)
class IdentityStage:
    """A bounded observation-stage handle; it is not a persistent identity ID."""
    stage_ref: str
    label: str | None = None


@dataclass(frozen=True, slots=True)
class ContinuityEvidence:
    evidence_id: str
    predecessor_stage: str
    successor_stage: str
    kind: EvidenceKind
    independence_domain: str
    description: str = ""


@dataclass(frozen=True, slots=True)
class EdgeAssessment:
    predecessor_stage: str
    successor_stage: str
    status: EdgeStatus
    supporting_kinds: tuple[EvidenceKind, ...]
    independence_domains: tuple[str, ...]
    evidence_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class IdentityGraphAssessment:
    status: GraphStatus
    edges: tuple[EdgeAssessment, ...]
    supported_successors: tuple[str, ...]
    supported_predecessors: tuple[str, ...]


_POSITIVE_KINDS = frozenset({
    EvidenceKind.DIRECT_CAUSAL,
    EvidenceKind.MUTUAL_RECOGNITION,
    EvidenceKind.SHARED_RELATION,
    EvidenceKind.AUTHORIZED_ATTESTATION,
})


def assess_identity_graph(
    predecessor_stages: tuple[IdentityStage, ...],
    successor_stages: tuple[IdentityStage, ...],
    evidence: tuple[ContinuityEvidence, ...],
    *,
    minimum_independence_domains: int = 2,
) -> IdentityGraphAssessment:
    """Assess candidate links without treating labels or arrival order as identity.

    Two distinct positive evidence families and two declared independence
    domains are required for a supported edge. These are policy thresholds,
    not proof that the channels are genuinely independent.
    """
    if minimum_independence_domains < 2:
        raise ValueError("At least two declared independence domains are required.")
    predecessors = {stage.stage_ref: stage for stage in predecessor_stages}
    successors = {stage.stage_ref: stage for stage in successor_stages}
    if len(predecessors) != len(predecessor_stages) or len(successors) != len(successor_stages):
        raise ValueError("Stage references must be unique within each side.")
    if set(predecessors) & set(successors):
        raise ValueError("Predecessor and successor stages must be distinct observations.")
    if any(not key.strip() for key in (*predecessors, *successors)):
        raise ValueError("Stage references must be non-empty.")
    if not successor_stages:
        return IdentityGraphAssessment(GraphStatus.NO_CANDIDATE, (), (), ())

    seen_ids: set[str] = set()
    grouped: dict[tuple[str, str], list[ContinuityEvidence]] = {}
    for item in evidence:
        if (not item.evidence_id.strip() or not item.independence_domain.strip()
                or item.evidence_id in seen_ids):
            raise ValueError("Evidence IDs must be unique and IDs/domains non-empty.")
        seen_ids.add(item.evidence_id)
        if item.predecessor_stage not in predecessors or item.successor_stage not in successors:
            raise ValueError("Evidence refers to a stage outside the declared graph.")
        grouped.setdefault((item.predecessor_stage, item.successor_stage), []).append(item)

    edges: list[EdgeAssessment] = []
    for predecessor in sorted(predecessors):
        for successor in sorted(successors):
            items = grouped.get((predecessor, successor), [])
            positives = [x for x in items if x.kind in _POSITIVE_KINDS]
            kinds = tuple(sorted({x.kind for x in positives}, key=lambda x: x.value))
            domains = tuple(sorted({x.independence_domain for x in positives}))
            ids = tuple(sorted(x.evidence_id for x in positives))
            if any(x.kind is EvidenceKind.CONTRADICTION for x in items):
                status = EdgeStatus.CONTESTED
            elif len(kinds) >= 2 and len(domains) >= minimum_independence_domains:
                status = EdgeStatus.SUPPORTED_WITHIN_MODEL
            else:
                status = EdgeStatus.INSUFFICIENT_EVIDENCE
            edges.append(EdgeAssessment(predecessor, successor, status, kinds, domains, ids))

    supported = [e for e in edges if e.status is EdgeStatus.SUPPORTED_WITHIN_MODEL]
    contested = [e for e in edges if e.status is EdgeStatus.CONTESTED]
    supported_successors = tuple(sorted({e.successor_stage for e in supported}))
    supported_predecessors = tuple(sorted({e.predecessor_stage for e in supported}))

    if len(supported_successors) > 1:
        status = GraphStatus.AMBIGUOUS_SUCCESSORS
    elif any(sum(e.successor_stage == candidate for e in supported) > 1
             for candidate in supported_successors):
        status = GraphStatus.MERGE_AMBIGUITY
    elif contested:
        status = GraphStatus.CONTESTED
    elif len(supported_successors) == 1:
        status = GraphStatus.CONTINUITY_SUPPORTED_WITHIN_MODEL
    else:
        status = GraphStatus.INDETERMINATE

    return IdentityGraphAssessment(status, tuple(edges), supported_successors, supported_predecessors)
