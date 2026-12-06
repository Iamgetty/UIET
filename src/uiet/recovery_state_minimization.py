"""STEP-073: bounded search for minimum supplied recovery state.

The evaluator compares direct bytes, distributed fragments, and per-observer
GF(2) constraints. Its bit cost is a declared abstract encoding-size estimate,
not Shannon entropy, physical storage, or a measurement of an unknown substrate.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from itertools import combinations
from typing import Sequence

from .continuity_mechanism_comparison import (
    BinaryConstraint,
    MechanismClass,
    ObserverConstraintSet,
    assess_independent_reconstruction,
)


class StateKind(str, Enum):
    DIRECT = "DIRECT"
    FRAGMENT = "FRAGMENT"
    CONSTRAINTS = "CONSTRAINTS"


class MinimumRecoveryRoute(str, Enum):
    DIRECT = "DIRECT"
    FRAGMENTED = "FRAGMENTED"
    CONSTRAINT_RECONSTRUCTION = "CONSTRAINT_RECONSTRUCTION"


@dataclass(frozen=True, slots=True)
class RecoveryStateComponent:
    component_id: str
    kind: StateKind
    data: bytes = b""
    observer_id: str = ""
    representation_id: str = ""
    offset: int = 0
    total_length: int = 0
    equations: tuple[BinaryConstraint, ...] = ()


@dataclass(frozen=True, slots=True)
class RecoverySubset:
    component_ids: tuple[str, ...]
    encoded_state_bits: int
    routes: tuple[MinimumRecoveryRoute, ...]


@dataclass(frozen=True, slots=True)
class MinimumRecoveryState:
    target_digest_sha256: str
    candidate_component_count: int
    subsets_evaluated: int
    minimum: RecoverySubset | None
    all_minimum_subsets: tuple[RecoverySubset, ...]
    limitations: tuple[str, ...]


def _text_bits(value: str) -> int:
    return len(value.encode("utf-8")) * 8


def _component_bits(item: RecoveryStateComponent) -> int:
    # Count the explicit data plus the metadata needed to interpret it.
    bits = _text_bits(item.component_id) + _text_bits(item.observer_id)
    bits += _text_bits(item.representation_id) + len(item.data) * 8
    if item.kind is StateKind.FRAGMENT:
        bits += max(1, item.offset.bit_length())
        bits += max(1, item.total_length.bit_length())
    if item.kind is StateKind.CONSTRAINTS:
        bits += sum(max(1, eq.coefficients.bit_length()) + 1 for eq in item.equations)
    return bits


def _validate_components(components: Sequence[RecoveryStateComponent]) -> None:
    if len(components) > 16:
        raise ValueError("At most 16 components are allowed for exhaustive subset search.")
    ids = [item.component_id for item in components]
    if any(not isinstance(value, str) or not value.strip() for value in ids):
        raise ValueError("Component identifiers must be non-empty strings.")
    if len(set(ids)) != len(ids):
        raise ValueError("Component identifiers must be unique.")
    for item in components:
        if not isinstance(item, RecoveryStateComponent) or not isinstance(item.kind, StateKind):
            raise ValueError("Every component must be a RecoveryStateComponent with a supported StateKind.")
        if (not isinstance(item.observer_id, str)
                or not isinstance(item.representation_id, str)):
            raise ValueError("Observer and representation identifiers must be strings.")
        if item.kind is StateKind.DIRECT:
            if not isinstance(item.data, bytes) or not item.data:
                raise ValueError("Direct components require non-empty bytes.")
            if item.observer_id or item.representation_id or item.offset or item.total_length or item.equations:
                raise ValueError("Direct components cannot contain fragment or constraint metadata.")
        elif item.kind is StateKind.FRAGMENT:
            if (not item.observer_id.strip() or not item.representation_id.strip()
                    or not isinstance(item.data, bytes) or not item.data
                    or not isinstance(item.offset, int) or isinstance(item.offset, bool)
                    or not isinstance(item.total_length, int) or isinstance(item.total_length, bool)
                    or item.offset < 0 or item.total_length < 1
                    or item.offset + len(item.data) > item.total_length
                    or item.equations):
                raise ValueError("Fragment metadata or byte range is invalid.")
        elif item.kind is StateKind.CONSTRAINTS:
            if not item.observer_id.strip() or not item.equations:
                raise ValueError("Constraint components require an observer and equations.")
            if item.data or item.representation_id or item.offset or item.total_length:
                raise ValueError("Constraint components cannot contain fragment fields.")
            for equation in item.equations:
                if (not isinstance(equation, BinaryConstraint)
                        or not isinstance(equation.coefficients, int)
                        or isinstance(equation.coefficients, bool)
                        or equation.coefficients < 0
                        or equation.value not in (0, 1)):
                    raise ValueError("Constraint equations must contain valid GF(2) coefficients and values.")


def _fragment_recovers(target: bytes, items: Sequence[RecoveryStateComponent]) -> bool:
    by_representation: dict[str, list[RecoveryStateComponent]] = {}
    for item in items:
        by_representation.setdefault(item.representation_id, []).append(item)
    for fragments in by_representation.values():
        lengths = {item.total_length for item in fragments}
        if lengths != {len(target)}:
            continue
        output = bytearray(len(target))
        seen = bytearray(len(target))
        conflict = False
        for item in fragments:
            for index, byte in enumerate(item.data, item.offset):
                if seen[index] and output[index] != byte:
                    conflict = True
                    break
                output[index] = byte
                seen[index] = 1
            if conflict:
                break
        if not conflict and all(seen) and bytes(output) == target:
            return True
    return False


def _recover_routes(
    target: bytes, subset: Sequence[RecoveryStateComponent],
) -> tuple[MinimumRecoveryRoute, ...]:
    routes: list[MinimumRecoveryRoute] = []
    if any(item.kind is StateKind.DIRECT and item.data == target for item in subset):
        routes.append(MinimumRecoveryRoute.DIRECT)
    fragments = [item for item in subset if item.kind is StateKind.FRAGMENT]
    if fragments and _fragment_recovers(target, fragments):
        routes.append(MinimumRecoveryRoute.FRAGMENTED)
    constraints: dict[str, list[BinaryConstraint]] = {}
    for item in subset:
        if item.kind is StateKind.CONSTRAINTS:
            constraints.setdefault(item.observer_id, []).extend(item.equations)
    if constraints:
        observer_sets = tuple(
            ObserverConstraintSet(observer, tuple(equations))
            for observer, equations in sorted(constraints.items())
        )
        assessment = assess_independent_reconstruction(
            payload_bit_length=len(target) * 8,
            observer_constraints=observer_sets,
        )
        if (assessment.classification is MechanismClass.INDEPENDENT_RECONSTRUCTION
                and assessment.recovered_payload == target):
            routes.append(MinimumRecoveryRoute.CONSTRAINT_RECONSTRUCTION)
    return tuple(routes)


def find_minimum_recovery_state(
    *,
    target_payload: bytes,
    components: Sequence[RecoveryStateComponent],
) -> MinimumRecoveryState:
    """Exhaustively find the least-cost supplied subset that recovers target."""
    if not isinstance(target_payload, bytes) or not target_payload:
        raise ValueError("Target payload must be non-empty bytes.")
    _validate_components(components)
    if any(item.kind is StateKind.CONSTRAINTS for item in components) and len(target_payload) > 512:
        raise ValueError("Constraint reconstruction is bounded to targets of at most 512 bytes.")

    candidates: list[RecoverySubset] = []
    evaluated = 0
    for size in range(1, len(components) + 1):
        for subset in combinations(components, size):
            evaluated += 1
            routes = _recover_routes(target_payload, subset)
            if routes:
                candidates.append(RecoverySubset(
                    tuple(sorted(item.component_id for item in subset)),
                    sum(_component_bits(item) for item in subset),
                    routes,
                ))
    if not candidates:
        minimum = None
        tied: tuple[RecoverySubset, ...] = ()
    else:
        best_cost = min(item.encoded_state_bits for item in candidates)
        tied = tuple(sorted(
            (item for item in candidates if item.encoded_state_bits == best_cost),
            key=lambda item: (len(item.component_ids), item.component_ids),
        ))
        minimum = tied[0]
    import hashlib
    return MinimumRecoveryState(
        hashlib.sha256(target_payload).hexdigest(),
        len(components), evaluated, minimum, tied,
        (
            "The candidate component universe is finite and supplied by the caller.",
            "Encoded-state bits count explicit bytes and selected metadata; they are not entropy or a universal information measure.",
            "Unmodeled caches, keys, channels, external state, and physical processes are outside this evaluator.",
            "A minimum within this fixture is not a universal lower bound for all possible encodings or mechanisms.",
            "Successful recovery shows only that the selected supplied state is sufficient under these evaluators.",
        ),
    )
