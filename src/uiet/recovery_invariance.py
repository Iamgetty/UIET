"""STEP-075: test recovery invariance under superficial representation changes.

This is a bounded metamorphic audit over caller-supplied components. It tests
whether the existing recovery evaluator changes when order, labels, duplicate
redundant candidates, or irrelevant candidates change. It does not infer
anything about unobserved channels or an external information substrate.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import permutations
from typing import Sequence

from .recovery_state_minimization import (
    MinimumRecoveryRoute,
    RecoveryStateComponent,
    StateKind,
    _recover_routes,
    _validate_components,
)


@dataclass(frozen=True, slots=True)
class RecoveryInvarianceAudit:
    baseline_routes: tuple[MinimumRecoveryRoute, ...]
    permutations_evaluated: int
    permutation_mode: str
    ordering_invariant: bool
    identifier_renaming_invariant: bool
    irrelevant_candidate_invariant: bool
    duplicate_candidate_invariant: bool
    duplicate_candidate_tested: bool
    renamed_routes: tuple[MinimumRecoveryRoute, ...]
    irrelevant_candidate_routes: tuple[MinimumRecoveryRoute, ...]
    duplicate_candidate_routes: tuple[MinimumRecoveryRoute, ...]
    limitations: tuple[str, ...]


def _unique_id(base: str, existing: set[str]) -> str:
    candidate = base
    suffix = 1
    while candidate in existing:
        candidate = f"{base}_{suffix}"
        suffix += 1
    return candidate


def audit_recovery_invariance(
    *,
    target_payload: bytes,
    components: Sequence[RecoveryStateComponent],
) -> RecoveryInvarianceAudit:
    """Compare exact-recovery routes across bounded metamorphic variants.

    All permutations are checked for up to seven components. Larger inputs
    receive four deterministic orderings (original, reverse, ID-sorted, and
    one-position rotation); this is a sample, not exhaustive permutation
    coverage.
    """
    if not isinstance(target_payload, bytes) or not target_payload:
        raise ValueError("Target payload must be non-empty bytes.")
    _validate_components(components)
    if any(item.kind is StateKind.CONSTRAINTS for item in components) and len(target_payload) > 512:
        raise ValueError("Constraint reconstruction is bounded to targets of at most 512 bytes.")

    original = tuple(components)
    baseline = _recover_routes(target_payload, original)

    if len(original) <= 7:
        orderings = tuple(permutations(original))
        mode = "EXHAUSTIVE"
    else:
        rotated = original[1:] + original[:1]
        candidates = (original, tuple(reversed(original)),
                      tuple(sorted(original, key=lambda item: item.component_id)),
                      rotated)
        orderings = tuple(dict.fromkeys(candidates))
        mode = "DETERMINISTIC_SAMPLE"

    ordering_results = tuple(_recover_routes(target_payload, order)
                              for order in orderings)
    ordering_invariant = all(result == baseline for result in ordering_results)

    renamed = tuple(
        replace(item, component_id=f"renamed:{item.component_id}")
        for item in original
    )
    renamed_routes = _recover_routes(target_payload, renamed)

    existing_ids = {item.component_id for item in original}
    irrelevant_id = _unique_id("__irrelevant_candidate__", existing_ids)
    irrelevant = original + (
        RecoveryStateComponent(irrelevant_id, original[0].kind if original else
                               __import__("uiet.recovery_state_minimization", fromlist=["StateKind"]).StateKind.DIRECT,
                               data=(target_payload + b"\x00")),
    )
    irrelevant_routes = _recover_routes(target_payload, irrelevant)

    duplicate_tested = bool(original)
    if duplicate_tested:
        duplicate_id = _unique_id("__redundant_duplicate__", existing_ids)
        duplicate = original + (replace(original[0], component_id=duplicate_id),)
        duplicate_routes = _recover_routes(target_payload, duplicate)
    else:
        duplicate_routes = baseline

    return RecoveryInvarianceAudit(
        baseline, len(orderings), mode, ordering_invariant,
        renamed_routes == baseline, irrelevant_routes == baseline,
        duplicate_routes == baseline, duplicate_tested,
        renamed_routes, irrelevant_routes, duplicate_routes,
        (
            "The audit evaluates only the supplied finite component universe and existing recovery semantics.",
            "All orderings are exhaustive only when there are at most seven components; larger inputs use four deterministic orderings.",
            "Identifier renaming changes component IDs only; observer IDs, representation IDs, payloads, offsets and equations remain unchanged.",
            "The irrelevant candidate is an additional direct byte string unequal to the target.",
            "The duplicate test duplicates the first component with a new component ID; it tests this one redundancy transformation, not all possible redundancy.",
            "Removing observer IDs, representation IDs, offsets, lengths, keys or equations is not a superficial transformation and may legitimately destroy recovery.",
            "Invariance under these transformations does not prove channel completeness, physical persistence, storage-independent existence, or UIET's ontological proposition.",
        ),
    )
