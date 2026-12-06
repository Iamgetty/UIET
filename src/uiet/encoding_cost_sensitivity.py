"""STEP-074: sensitivity of minimum-state results to encoding-cost assumptions.

The evaluator deliberately compares three declared cost models. None is a
universal information measure; all operate on a finite supplied fixture.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from itertools import combinations
import hashlib
from typing import Sequence

from .recovery_state_minimization import (
    RecoveryStateComponent,
    StateKind,
    _recover_routes,
    _validate_components,
)


class EncodingCostModel(str, Enum):
    PRIMITIVE_LOWER_BOUND = "PRIMITIVE_LOWER_BOUND"
    FIXED_REFERENCE = "FIXED_REFERENCE"
    RAW_LABEL_UTF8 = "RAW_LABEL_UTF8"


@dataclass(frozen=True, slots=True)
class CostModelMinimum:
    model: EncodingCostModel
    minimum_bits: int | None
    minimum_component_sets: tuple[tuple[str, ...], ...]


@dataclass(frozen=True, slots=True)
class EncodingCostSensitivity:
    target_digest_sha256: str
    candidate_component_count: int
    subsets_evaluated: int
    model_results: tuple[CostModelMinimum, ...]
    minimum_sets_identical_across_models: bool
    limitations: tuple[str, ...]


def _integer_bits(value: int) -> int:
    return max(1, value.bit_length())


def _raw_label_bits(value: str) -> int:
    return len(value.encode("utf-8")) * 8


def _cost(item: RecoveryStateComponent, model: EncodingCostModel) -> int:
    payload_bits = len(item.data) * 8
    equation_bits = sum(
        _integer_bits(eq.coefficients) + 1 for eq in item.equations
    )
    if model is EncodingCostModel.PRIMITIVE_LOWER_BOUND:
        # Intentionally omits labels, references, offsets and lengths. This
        # is a primitive-payload lower-bound comparison, not an executable
        # self-describing encoding cost.
        return payload_bits + equation_bits

    structural = payload_bits + equation_bits
    if item.kind is StateKind.FRAGMENT:
        structural += _integer_bits(item.offset) + _integer_bits(item.total_length)
        structural += 32  # fixed-width representation reference
        structural += 32  # fixed-width observer/custody reference
    elif item.kind is StateKind.CONSTRAINTS:
        structural += 32  # fixed-width observer reference

    if model is EncodingCostModel.FIXED_REFERENCE:
        return structural

    if model is EncodingCostModel.RAW_LABEL_UTF8:
        return (
            structural
            + _raw_label_bits(item.component_id)
            + _raw_label_bits(item.observer_id)
            + _raw_label_bits(item.representation_id)
        )
    raise ValueError(f"Unsupported encoding cost model: {model!r}")


def compare_encoding_cost_sensitivity(
    *,
    target_payload: bytes,
    components: Sequence[RecoveryStateComponent],
) -> EncodingCostSensitivity:
    """Compare minimum recovering subsets under three explicit cost models."""
    if not isinstance(target_payload, bytes) or not target_payload:
        raise ValueError("Target payload must be non-empty bytes.")
    _validate_components(components)
    if (any(item.kind is StateKind.CONSTRAINTS for item in components)
            and len(target_payload) > 512):
        raise ValueError("Constraint reconstruction is bounded to targets of at most 512 bytes.")

    model_candidates: dict[EncodingCostModel, list[tuple[int, tuple[str, ...]]]] = {
        model: [] for model in EncodingCostModel
    }
    evaluated = 0
    for size in range(1, len(components) + 1):
        for subset in combinations(components, size):
            evaluated += 1
            if not _recover_routes(target_payload, subset):
                continue
            component_ids = tuple(sorted(item.component_id for item in subset))
            for model in EncodingCostModel:
                total = sum(_cost(item, model) for item in subset)
                model_candidates[model].append((total, component_ids))

    results: list[CostModelMinimum] = []
    for model in EncodingCostModel:
        candidates = model_candidates[model]
        if not candidates:
            results.append(CostModelMinimum(model, None, ()))
            continue
        best = min(cost for cost, _ in candidates)
        tied = tuple(sorted({
            component_ids for cost, component_ids in candidates if cost == best
        }))
        results.append(CostModelMinimum(model, best, tied))

    sets = [result.minimum_component_sets for result in results]
    return EncodingCostSensitivity(
        hashlib.sha256(target_payload).hexdigest(),
        len(components),
        evaluated,
        tuple(results),
        all(value == sets[0] for value in sets[1:]),
        (
            "PRIMITIVE_LOWER_BOUND omits labels and structural references; it is not a self-describing executable encoding.",
            "FIXED_REFERENCE uses declared 32-bit reference costs and explicit structural integer fields.",
            "RAW_LABEL_UTF8 charges caller-selected identifier spelling, so renaming labels can change its result.",
            "The three models are illustrative accounting conventions, not Shannon entropy or a universal information measure.",
            "The finite candidate universe and recovery evaluators are supplied by the caller; hidden state and alternative mechanisms are outside scope.",
            "A stable or changing minimum across these models says nothing by itself about storage-independent existence.",
        ),
    )
