"""STEP-076: compare equivalent fragment and GF(2) encodings.

The audit asks whether distinct supplied encodings that are intended to
represent the same target recover that exact target. It does not establish
that the encodings are equivalent outside the explicit recovery evaluators.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import Sequence

from .continuity_mechanism_comparison import (
    MechanismClass,
    ObserverConstraintSet,
    RepresentationFragment,
    assess_independent_reconstruction,
    assess_shared_representation,
)


@dataclass(frozen=True, slots=True)
class FragmentEncodingVariant:
    encoding_id: str
    fragments: tuple[RepresentationFragment, ...]


@dataclass(frozen=True, slots=True)
class ConstraintEncodingVariant:
    encoding_id: str
    observer_constraints: tuple[ObserverConstraintSet, ...]


@dataclass(frozen=True, slots=True)
class EncodingVariantResult:
    encoding_id: str
    classification: MechanismClass
    recovered_payload: bytes | None
    exact_target_recovered: bool


@dataclass(frozen=True, slots=True)
class EquivalentEncodingAudit:
    target_digest_sha256: str
    fragment_results: tuple[EncodingVariantResult, ...]
    constraint_results: tuple[EncodingVariantResult, ...]
    fragment_variants_all_recover_exactly: bool
    constraint_variants_all_recover_exactly: bool
    fragment_payloads_agree: bool
    constraint_payloads_agree: bool
    limitations: tuple[str, ...]


def _validate_variant_ids(ids: Sequence[str]) -> None:
    if any(not isinstance(value, str) or not value.strip() for value in ids):
        raise ValueError("Encoding identifiers must be non-empty strings.")
    if len(set(ids)) != len(ids):
        raise ValueError("Encoding identifiers must be unique within each encoding family.")


def audit_equivalent_encodings(
    *,
    target_payload: bytes,
    fragment_variants: Sequence[FragmentEncodingVariant] = (),
    constraint_variants: Sequence[ConstraintEncodingVariant] = (),
) -> EquivalentEncodingAudit:
    """Audit exact recovery across caller-declared equivalent encodings.

    Fragment variants use the shared-representation evaluator. Constraint
    variants use independent reconstruction and require every observer's
    equation set to uniquely recover the same exact payload.
    """
    if not isinstance(target_payload, bytes) or not target_payload:
        raise ValueError("Target payload must be non-empty bytes.")
    _validate_variant_ids([item.encoding_id for item in fragment_variants])
    _validate_variant_ids([item.encoding_id for item in constraint_variants])
    if constraint_variants and len(target_payload) > 512:
        raise ValueError("Constraint reconstruction is bounded to targets of at most 512 bytes.")

    fragment_results: list[EncodingVariantResult] = []
    for variant in fragment_variants:
        assessment = assess_shared_representation(
            payload_length=len(target_payload), fragments=variant.fragments,
        )
        payload = assessment.recovered_payload
        fragment_results.append(EncodingVariantResult(
            variant.encoding_id, assessment.classification, payload,
            payload == target_payload,
        ))

    constraint_results: list[EncodingVariantResult] = []
    for variant in constraint_variants:
        assessment = assess_independent_reconstruction(
            payload_bit_length=len(target_payload) * 8,
            observer_constraints=variant.observer_constraints,
        )
        payload = assessment.recovered_payload
        constraint_results.append(EncodingVariantResult(
            variant.encoding_id, assessment.classification, payload,
            payload == target_payload,
        ))

    f_payloads = [item.recovered_payload for item in fragment_results]
    c_payloads = [item.recovered_payload for item in constraint_results]
    return EquivalentEncodingAudit(
        sha256(target_payload).hexdigest(),
        tuple(fragment_results), tuple(constraint_results),
        bool(fragment_results) and all(item.exact_target_recovered for item in fragment_results),
        bool(constraint_results) and all(item.exact_target_recovered for item in constraint_results),
        len(set(f_payloads)) <= 1,
        len(set(c_payloads)) <= 1,
        (
            "Equivalence is asserted by the caller; the audit verifies exact recovery, not semantic equivalence independently.",
            "Fragment variants are evaluated only by the shared-representation evaluator and must name one representation per variant.",
            "Constraint variants require every declared observer to have a consistent, full-rank GF(2) system.",
            "An empty encoding family is reported as not having an all-recover-exact result, not as a successful test.",
            "The audit is bounded to supplied variants and does not establish that all possible encodings have been considered.",
            "Equation coefficients and fragment bytes remain information-bearing state; successful decoding is not carrier-free existence.",
            "No physical erasure, external system experiment, or primary blinded trial is performed.",
        ),
    )
