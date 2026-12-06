"""STEP-030 architecture model for continuity across changing states.

This is a declared graph model, not a live-system inspector or proof of
storage-independent continuity.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum


class ContinuityBasis(str, Enum):
    REPRESENTATIONAL = "REPRESENTATIONAL"
    CAUSAL = "CAUSAL"
    RELATIONAL = "RELATIONAL"
    UNSPECIFIED = "UNSPECIFIED"


class DependencyKind(str, Enum):
    REPRESENTATION = "REPRESENTATION"
    KEY_OR_DECODER = "KEY_OR_DECODER"
    PROCESS_STATE = "PROCESS_STATE"
    HISTORY = "HISTORY"
    IDENTITY_INDEX = "IDENTITY_INDEX"
    EXTERNAL_CHANNEL = "EXTERNAL_CHANNEL"
    ENVIRONMENT = "ENVIRONMENT"
    NONE_DECLARED = "NONE_DECLARED"


class ArchitectureStatus(str, Enum):
    BLOCKED = "BLOCKED"
    INCOMPLETE = "INCOMPLETE"
    REPRESENTATION_DEPENDENT = "REPRESENTATION_DEPENDENT"
    PROCESS_DEPENDENT = "PROCESS_DEPENDENT"
    HYBRID_DEPENDENT = "HYBRID_DEPENDENT"
    RELATIONAL_HYPOTHESIS_ONLY = "RELATIONAL_HYPOTHESIS_ONLY"


@dataclass(frozen=True)
class StateNode:
    state_id: str
    sequence: int
    identity_ref: str
    information_ref: str
    representation_ref: str | None
    description: str


@dataclass(frozen=True)
class Dependency:
    dependency_id: str
    kind: DependencyKind
    description: str
    evidence_ref: str | None = None


@dataclass(frozen=True)
class Transition:
    transition_id: str
    source_state_id: str
    target_state_id: str
    basis: ContinuityBasis
    transformation: str
    dependency_ids: tuple[str, ...] = ()
    evidence_ref: str | None = None


@dataclass(frozen=True)
class ContinuityArchitecture:
    states: tuple[StateNode, ...]
    transitions: tuple[Transition, ...]
    dependencies: tuple[Dependency, ...]
    declared_identity_ref: str
    declared_information_ref: str


@dataclass(frozen=True)
class ArchitectureReport:
    status: ArchitectureStatus
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    state_count: int
    transition_count: int
    representation_change_count: int
    dependency_count: int
    representation_independent_claim_supported: bool = False
    fundamental_correspondence_established: bool = False


def audit_architecture(model: ContinuityArchitecture) -> ArchitectureReport:
    blockers: list[str] = []
    warnings: list[str] = []
    state_ids = [s.state_id for s in model.states]
    transition_ids = [t.transition_id for t in model.transitions]
    dependency_ids = [d.dependency_id for d in model.dependencies]
    state_map = {s.state_id: s for s in model.states}
    dep_set = set(dependency_ids)

    for label, values in (("state", state_ids), ("transition", transition_ids), ("dependency", dependency_ids)):
        if len(values) != len(set(values)):
            blockers.append(f"Duplicate {label} identifier.")
        if any(not value.strip() for value in values):
            blockers.append(f"Empty {label} identifier.")

    if not model.states:
        blockers.append("No architecture states were declared.")
    if not model.transitions and len(model.states) > 1:
        blockers.append("Multiple states have no declared transitions.")
    if not model.declared_identity_ref.strip():
        blockers.append("No identity reference was declared.")
    if not model.declared_information_ref.strip():
        blockers.append("No information reference was declared.")

    for state in model.states:
        if state.sequence < 0:
            blockers.append(f"State {state.state_id} has a negative sequence.")
        if not state.identity_ref or not state.information_ref or not state.description.strip():
            blockers.append(f"State {state.state_id} is missing identity, information, or description.")
        if state.identity_ref != model.declared_identity_ref:
            warnings.append(f"State {state.state_id} changes identity reference; continuity cannot be assumed.")
        if state.information_ref != model.declared_information_ref:
            warnings.append(f"State {state.state_id} changes information reference; semantic equivalence needs separate evidence.")

    representation_changes = 0
    graph: dict[str, list[str]] = {sid: [] for sid in state_ids}
    for transition in model.transitions:
        source = state_map.get(transition.source_state_id)
        target = state_map.get(transition.target_state_id)
        if source is None or target is None:
            blockers.append(f"Transition {transition.transition_id} references an undeclared state.")
            continue
        if target.sequence <= source.sequence:
            blockers.append(f"Transition {transition.transition_id} does not advance sequence.")
        graph[source.state_id].append(target.state_id)
        if source.representation_ref != target.representation_ref:
            representation_changes += 1
        if not transition.transformation.strip():
            blockers.append(f"Transition {transition.transition_id} has no transformation account.")
        if not transition.evidence_ref:
            warnings.append(f"Transition {transition.transition_id} has no evidence reference.")
        for dep_id in transition.dependency_ids:
            if dep_id not in dep_set:
                blockers.append(f"Transition {transition.transition_id} references undeclared dependency {dep_id}.")

    # A directed cycle is incompatible with the declared strictly increasing sequence.
    visiting: set[str] = set()
    visited: set[str] = set()
    def visit(node: str) -> None:
        if node in visiting:
            blockers.append("Transition graph contains a directed cycle.")
            return
        if node in visited:
            return
        visiting.add(node)
        for child in graph.get(node, []):
            visit(child)
        visiting.remove(node)
        visited.add(node)
    for sid in graph:
        visit(sid)

    for dep in model.dependencies:
        if not dep.description.strip():
            blockers.append(f"Dependency {dep.dependency_id} has no description.")
        if dep.kind is not DependencyKind.NONE_DECLARED and not dep.evidence_ref:
            warnings.append(f"Dependency {dep.dependency_id} has no evidence reference.")

    if blockers:
        status = ArchitectureStatus.BLOCKED
    elif any(t.basis is ContinuityBasis.UNSPECIFIED for t in model.transitions):
        status = ArchitectureStatus.INCOMPLETE
    elif any(t.basis is ContinuityBasis.REPRESENTATIONAL for t in model.transitions) and any(t.basis is ContinuityBasis.CAUSAL for t in model.transitions):
        status = ArchitectureStatus.HYBRID_DEPENDENT
    elif any(t.basis is ContinuityBasis.REPRESENTATIONAL for t in model.transitions):
        status = ArchitectureStatus.REPRESENTATION_DEPENDENT
    elif any(t.basis is ContinuityBasis.CAUSAL for t in model.transitions):
        status = ArchitectureStatus.PROCESS_DEPENDENT
    elif any(t.basis is ContinuityBasis.RELATIONAL for t in model.transitions):
        status = ArchitectureStatus.RELATIONAL_HYPOTHESIS_ONLY
    else:
        status = ArchitectureStatus.INCOMPLETE

    if representation_changes:
        warnings.append("Representation changes are declared; this alone does not establish representation-independent continuity.")
    if not model.dependencies:
        warnings.append("No dependencies were declared; absence of declarations is not evidence of dependency-free operation.")
    warnings.append("This graph records declared transitions; it does not inspect runtime state or prove causal/ontological continuity.")
    return ArchitectureReport(status, tuple(blockers), tuple(warnings), len(model.states),
        len(model.transitions), representation_changes, len(model.dependencies), False, False)
