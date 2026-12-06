"""STEP-068: dependency ablation across the three continuity mechanisms.

Ablation tests whether a declared dependency is necessary in a particular
constructed case. It cannot prove that an inventory contains every possible
information-bearing channel.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from .continuity_mechanism_comparison import (
    MechanismAssessment,
    ObserverConstraintSet,
    RepresentationFragment,
    IdentityCorrespondence,
    assess_independent_reconstruction,
    assess_shared_correspondence,
    assess_shared_representation,
)


@dataclass(frozen=True, slots=True)
class DependencyAblationResult:
    mechanism: str
    removed_dependency: str
    baseline: MechanismAssessment
    ablated: MechanismAssessment
    recovery_lost: bool
    necessary_in_this_case: bool
    limitations: tuple[str, ...]


def ablate_representation_fragments(
    *, payload_length: int,
    fragments: Sequence[RepresentationFragment],
    remove_indices: Sequence[int],
) -> DependencyAblationResult:
    """Remove selected fragment records; duplicate coverage may be redundant."""
    selected = _validated_indices(remove_indices, len(fragments))
    baseline = assess_shared_representation(payload_length=payload_length, fragments=fragments)
    remaining = tuple(item for index, item in enumerate(fragments) if index not in selected)
    ablated = assess_shared_representation(payload_length=payload_length, fragments=remaining)
    return _result(
        "SHARED_REPRESENTATION",
        "fragment_indices:" + ",".join(str(i) for i in selected),
        baseline, ablated,
        ("A fragment record is necessary only when its removal creates a coverage gap "
         "or removes the only non-conflicting value for a byte.",
         "Other unmodelled representations or channels are outside this ablation."),
    )


def ablate_correspondence(
    *, identity_id: str,
    correspondences: Sequence[IdentityCorrespondence],
    resolver_records: Mapping[str, bytes],
    remove_observer_ids: Sequence[str] = (),
    remove_resolver: bool = False,
) -> DependencyAblationResult:
    """Remove selected identity links and/or the shared resolver record."""
    if not remove_observer_ids and not remove_resolver:
        raise ValueError("At least one correspondence or resolver dependency must be removed.")
    removed = set(remove_observer_ids)
    baseline = assess_shared_correspondence(
        identity_id=identity_id, correspondences=correspondences,
        resolver_records=resolver_records,
    )
    remaining_links = tuple(item for item in correspondences if item.observer_id not in removed)
    remaining_resolvers = dict(resolver_records)
    targets = {item.target_ref for item in correspondences}
    if remove_resolver:
        for target in targets:
            remaining_resolvers.pop(target, None)
    ablated = assess_shared_correspondence(
        identity_id=identity_id, correspondences=remaining_links,
        resolver_records=remaining_resolvers,
    )
    labels = []
    if removed:
        labels.append("observers:" + ",".join(sorted(removed)))
    if remove_resolver:
        labels.append("resolver_payload")
    return _result(
        "SHARED_CORRESPONDENCE", "+".join(labels), baseline, ablated,
        ("Removing one of several equivalent identity links may be redundant; "
         "removing the sole link or resolver payload prevents this model's recovery.",
         "This test does not rule out alternate resolvers or hidden correspondence channels."),
    )


def ablate_independent_constraints(
    *, payload_bit_length: int,
    observer_constraints: Sequence[ObserverConstraintSet],
    remove_equation_indices: Mapping[str, Sequence[int]],
) -> DependencyAblationResult:
    """Remove selected equations per observer and re-check consistency and rank."""
    if not remove_equation_indices:
        raise ValueError("At least one observer equation set must be ablated.")
    by_id = {item.observer_id: item for item in observer_constraints}
    if any(observer not in by_id for observer in remove_equation_indices):
        raise ValueError("An ablation references an unknown observer.")
    filtered = []
    labels = []
    for item in observer_constraints:
        indices = _validated_indices(
            remove_equation_indices.get(item.observer_id, ()), len(item.equations)
        )
        labels.extend(f"{item.observer_id}:{index}" for index in indices)
        filtered.append(ObserverConstraintSet(
            item.observer_id,
            tuple(eq for index, eq in enumerate(item.equations) if index not in indices),
        ))
    if not labels:
        raise ValueError("At least one equation index must be removed.")
    baseline = assess_independent_reconstruction(
        payload_bit_length=payload_bit_length, observer_constraints=observer_constraints
    )
    ablated = assess_independent_reconstruction(
        payload_bit_length=payload_bit_length, observer_constraints=tuple(filtered)
    )
    return _result(
        "INDEPENDENT_RECONSTRUCTION", "equations:" + ",".join(labels),
        baseline, ablated,
        ("An equation is necessary only if its removal makes an observer's system "
         "underdetermined or inconsistent; redundant equations may be removed safely.",
         "The remaining equations are themselves information-bearing constraints."),
    )


def _validated_indices(indices: Sequence[int], length: int) -> tuple[int, ...]:
    values = tuple(indices)
    if any(not isinstance(i, int) or isinstance(i, bool) or i < 0 or i >= length
           for i in values):
        raise ValueError("Ablation indices must refer to existing records.")
    if len(set(values)) != len(values):
        raise ValueError("Ablation indices must be unique.")
    return tuple(sorted(values))


def _result(
    mechanism: str, removed: str,
    baseline: MechanismAssessment, ablated: MechanismAssessment,
    limitations: tuple[str, ...],
) -> DependencyAblationResult:
    baseline_recovered = baseline.recovered_payload is not None
    ablated_recovered = ablated.recovered_payload is not None
    lost = baseline_recovered and not ablated_recovered
    return DependencyAblationResult(
        mechanism, removed, baseline, ablated, lost, lost, limitations
    )
