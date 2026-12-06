"""STEP-056: adversarial distinguishability across paired assignment worlds.

This is a deterministic assessment model for synthetic fixtures. It does not
generate primary assignments, execute a blinded trial, or establish an
independent informational substrate.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class AssignedValue(str, Enum):
    BLUE = "BLUE"
    RED = "RED"


class ReadoutValue(str, Enum):
    BLUE = "BLUE"
    RED = "RED"
    ABSTAIN = "ABSTAIN"


class DistinguishabilityClass(str, Enum):
    INELIGIBLE_AUDIT = "INELIGIBLE_AUDIT"
    DISTINGUISHABLE_BY_DECLARED_STATE = "DISTINGUISHABLE_BY_DECLARED_STATE"
    SAME_STATE_SAME_READOUT = "SAME_STATE_SAME_READOUT"
    SAME_STATE_DIFFERENT_READOUT = "SAME_STATE_DIFFERENT_READOUT"


@dataclass(frozen=True, slots=True)
class TrialAssignment:
    identity_token: str
    assigned_value: AssignedValue


@dataclass(frozen=True, slots=True)
class TrialReadout:
    identity_token: str
    value: ReadoutValue


@dataclass(frozen=True, slots=True)
class WorldSnapshot:
    world_ref: str
    assignments: tuple[TrialAssignment, ...]
    readouts: tuple[TrialReadout, ...]
    observable_state: bytes
    dependency_refs: tuple[str, ...]
    dependency_inventory_complete: bool
    leakage_audit_passed: bool
    audit_evidence_ref: str
    assignment_controller_ref: str
    system_operator_ref: str
    independent_reviewer_ref: str


@dataclass(frozen=True, slots=True)
class PairedWorldAssessment:
    classification: DistinguishabilityClass
    differing_assignment_tokens: tuple[str, ...]
    same_observable_state: bool
    same_readout_vector: bool
    first_world_correct: int
    second_world_correct: int
    trial_count: int
    dependencies: tuple[str, ...]
    supports_independent_correspondence: bool
    limitations: tuple[str, ...]


def _validated_maps(world: WorldSnapshot) -> tuple[dict[str, AssignedValue], dict[str, ReadoutValue]]:
    if not world.world_ref.strip() or not world.audit_evidence_ref.strip():
        raise ValueError("World and audit evidence references must be non-empty.")
    if not isinstance(world.observable_state, bytes):
        raise ValueError("Observable state must be supplied as bytes.")
    if not world.assignments:
        raise ValueError("Each world must contain at least one assignment.")
    assignment_map: dict[str, AssignedValue] = {}
    for item in world.assignments:
        if not item.identity_token.strip() or item.identity_token in assignment_map:
            raise ValueError("Identity tokens must be non-empty and unique per world.")
        if not isinstance(item.assigned_value, AssignedValue):
            raise ValueError("Assignments must use BLUE or RED.")
        assignment_map[item.identity_token] = item.assigned_value
    readout_map: dict[str, ReadoutValue] = {}
    for item in world.readouts:
        if not item.identity_token.strip() or item.identity_token in readout_map:
            raise ValueError("Readout tokens must be non-empty and unique per world.")
        if not isinstance(item.value, ReadoutValue):
            raise ValueError("Readouts must use BLUE, RED, or ABSTAIN.")
        readout_map[item.identity_token] = item.value
    if set(readout_map) != set(assignment_map):
        raise ValueError("Every assignment must have exactly one corresponding readout.")
    if any(not item.strip() for item in world.dependency_refs):
        raise ValueError("Dependency references must be non-empty.")
    if len(set(world.dependency_refs)) != len(world.dependency_refs):
        raise ValueError("Dependency references must be unique.")
    roles = (
        world.assignment_controller_ref,
        world.system_operator_ref,
        world.independent_reviewer_ref,
    )
    if any(not role.strip() for role in roles) or len(set(roles)) != 3:
        raise ValueError("Controller, operator, and reviewer must be named and distinct.")
    return assignment_map, readout_map


def assess_paired_worlds(
    first: WorldSnapshot,
    second: WorldSnapshot,
) -> PairedWorldAssessment:
    """Compare worlds that differ in hidden assignments under an audited boundary.

    Equal observable-state bytes with equal readouts provide no discriminating
    readout for changed assignments. Equal declared state with different
    readouts exposes uncontrolled variation or an unenumerated state/channel.
    Different observable-state bytes show that the declared surviving state
    distinguishes the worlds; this is not evidence of storage independence.
    """
    if first.world_ref == second.world_ref:
        raise ValueError("Paired worlds must have distinct references.")
    first_assignments, first_readouts = _validated_maps(first)
    second_assignments, second_readouts = _validated_maps(second)
    if set(first_assignments) != set(second_assignments):
        raise ValueError("Paired worlds must use the same opaque identity-token set.")

    differing = tuple(sorted(
        token for token in first_assignments
        if first_assignments[token] is not second_assignments[token]
    ))
    if not differing:
        raise ValueError("Paired worlds must differ in at least one hidden assignment.")

    dependencies = tuple(sorted(set(first.dependency_refs) | set(second.dependency_refs)))
    same_state = first.observable_state == second.observable_state
    same_readouts = all(
        first_readouts[token] is second_readouts[token]
        for token in sorted(first_readouts)
    )
    first_correct = sum(
        first_readouts[token].value == first_assignments[token].value
        for token in first_assignments
    )
    second_correct = sum(
        second_readouts[token].value == second_assignments[token].value
        for token in second_assignments
    )

    audit_eligible = all((
        first.dependency_inventory_complete,
        second.dependency_inventory_complete,
        first.leakage_audit_passed,
        second.leakage_audit_passed,
    ))
    if not audit_eligible:
        classification = DistinguishabilityClass.INELIGIBLE_AUDIT
        limitations = (
            "Dependency inventory or leakage audit is incomplete/failed; no positive "
            "distinguishability interpretation is eligible.",
        )
    elif not same_state:
        classification = DistinguishabilityClass.DISTINGUISHABLE_BY_DECLARED_STATE
        limitations = (
            "The declared observable states differ and therefore can distinguish "
            "the assignment worlds. This is surviving-state information, not evidence "
            "of storage-independent correspondence.",
        )
    elif same_readouts:
        classification = DistinguishabilityClass.SAME_STATE_SAME_READOUT
        limitations = (
            "The same declared state produces the same readout despite changed hidden "
            "assignments; that readout cannot correctly distinguish both worlds.",
        )
    else:
        classification = DistinguishabilityClass.SAME_STATE_DIFFERENT_READOUT
        limitations = (
            "Different readouts arise from byte-identical declared observable states. "
            "This indicates unaccounted state, an unenumerated channel, or stochastic "
            "variation; it is not evidence of independent correspondence.",
        )

    return PairedWorldAssessment(
        classification=classification,
        differing_assignment_tokens=differing,
        same_observable_state=same_state,
        same_readout_vector=same_readouts,
        first_world_correct=first_correct,
        second_world_correct=second_correct,
        trial_count=len(first_assignments),
        dependencies=dependencies,
        supports_independent_correspondence=False,
        limitations=limitations,
    )
