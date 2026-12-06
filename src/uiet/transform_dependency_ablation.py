"""STEP-071: ablate decoder keys, transform declarations, and fragment dependencies."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .transformed_channel_audit import (
    EncodedChannelFragment,
    TransformAudit,
    audit_transformed_channels,
)


@dataclass(frozen=True, slots=True)
class TransformDependencyAblation:
    dependency: str
    baseline: TransformAudit
    ablated: TransformAudit
    recovery_lost: bool
    necessary_in_this_case: bool
    interpretation: str


def ablate_xor_key(
    *, target_payload: bytes, declared_channel_ids: Sequence[str],
    representations: Sequence[EncodedChannelFragment],
    channel_id: str, fragment_index: int,
) -> TransformDependencyAblation:
    """Remove the XOR key from one selected fragment."""
    selected = _select(representations, channel_id, fragment_index)
    altered = list(representations)
    altered[selected] = _replace(altered[selected], xor_key=None)
    return _compare(
        "xor_key", target_payload, declared_channel_ids, representations, altered,
        "The key is necessary when no alternate declared decoding route recovers the target.",
    )


def ablate_transform_stage(
    *, target_payload: bytes, declared_channel_ids: Sequence[str],
    representations: Sequence[EncodedChannelFragment],
    channel_id: str, fragment_index: int, transform_index: int,
) -> TransformDependencyAblation:
    """Remove one transform declaration from one selected fragment."""
    selected = _select(representations, channel_id, fragment_index)
    original = representations[selected]
    if not isinstance(transform_index, int) or isinstance(transform_index, bool):
        raise ValueError("Transform index must be an integer.")
    if transform_index < 0 or transform_index >= len(original.transforms):
        raise ValueError("Transform index is out of range.")
    altered = list(representations)
    altered[selected] = _replace(
        original,
        transforms=tuple(
            item for index, item in enumerate(original.transforms)
            if index != transform_index
        ),
    )
    return _compare(
        f"transform_stage:{transform_index}", target_payload,
        declared_channel_ids, representations, altered,
        "A transform declaration is necessary only if its removal prevents exact recovery.",
    )


def ablate_fragment(
    *, target_payload: bytes, declared_channel_ids: Sequence[str],
    representations: Sequence[EncodedChannelFragment],
    channel_id: str, fragment_index: int,
) -> TransformDependencyAblation:
    """Remove one selected fragment from a fragmented representation."""
    selected = _select(representations, channel_id, fragment_index)
    altered = list(representations)
    altered.pop(selected)
    return _compare(
        "fragment", target_payload, declared_channel_ids, representations, altered,
        "A fragment is redundant if the remaining overlapping fragments still cover all bytes.",
    )


def _select(
    representations: Sequence[EncodedChannelFragment],
    channel_id: str,
    fragment_index: int,
) -> int:
    if not isinstance(fragment_index, int) or isinstance(fragment_index, bool):
        raise ValueError("Fragment index must be an integer.")
    if fragment_index < 0 or fragment_index >= len(representations):
        raise ValueError("Fragment index is out of range.")
    if representations[fragment_index].channel_id != channel_id:
        raise ValueError("Selected fragment does not belong to the requested channel.")
    return fragment_index


def _replace(item: EncodedChannelFragment, **changes: object) -> EncodedChannelFragment:
    from dataclasses import replace
    return replace(item, **changes)


def _compare(
    dependency: str, target_payload: bytes, declared_channel_ids: Sequence[str],
    baseline_inputs: Sequence[EncodedChannelFragment],
    ablated_inputs: Sequence[EncodedChannelFragment],
    interpretation: str,
) -> TransformDependencyAblation:
    baseline = audit_transformed_channels(
        target_payload=target_payload,
        declared_channel_ids=declared_channel_ids,
        representations=baseline_inputs,
    )
    ablated = audit_transformed_channels(
        target_payload=target_payload,
        declared_channel_ids=declared_channel_ids,
        representations=ablated_inputs,
    )
    lost = (
        baseline.inventory_audit.exact_recovery_possible_from_observed
        and not ablated.inventory_audit.exact_recovery_possible_from_observed
    )
    return TransformDependencyAblation(
        dependency, baseline, ablated, lost, lost, interpretation
    )
