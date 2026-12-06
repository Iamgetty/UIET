"""STEP-034 synthetic dependency intervention matrix.

A deliberately small software model for testing whether recoverability,
identity addressability, and lineage respond differently to dependency
removal. It is not physical erasure, a security boundary, or an existence
proof.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum


class DimensionOutcome(str, Enum):
    ESTABLISHED_WITHIN_MODEL = "ESTABLISHED_WITHIN_MODEL"
    NOT_ESTABLISHED = "NOT_ESTABLISHED"
    ABSTAIN = "ABSTAIN"


@dataclass(frozen=True, slots=True)
class ContinuityFixture:
    """Evaluator-held reference plus explicit synthetic system dependencies."""
    identity_label: str | None
    current_state_id: str | None
    record_id: str | None
    evaluator_reference: bytes
    representation: bytes | None
    decoder_key: bytes | None
    identity_index: tuple[tuple[str, str], ...] | None
    process_state_available: bool
    history: tuple[str, ...] | None


@dataclass(frozen=True, slots=True)
class DimensionObservation:
    outcome: DimensionOutcome
    explanation: str
    recovered_value: bytes | None = None


@dataclass(frozen=True, slots=True)
class ScenarioResult:
    scenario: str
    recoverability: DimensionObservation
    addressability: DimensionObservation
    lineage: DimensionObservation


@dataclass(frozen=True, slots=True)
class InterventionReport:
    schema: str
    scenarios: tuple[ScenarioResult, ...]
    warnings: tuple[str, ...]
    physical_removal_verified: bool = False
    storage_independent_existence_established: bool = False
    primary_trial_authorized: bool = False


def _xor(data: bytes, key: bytes) -> bytes:
    if not key:
        raise ValueError("decoder key must not be empty")
    return bytes(value ^ key[index % len(key)] for index, value in enumerate(data))


def make_fixture(
    identity: str = "identity-alpha",
    value: bytes = b"synthetic-information",
    key: bytes = b"uiet-demo-key",
) -> ContinuityFixture:
    """Create a reproducible fixture; XOR is illustrative, not encryption."""
    if not identity or not value or not key:
        raise ValueError("identity, value, and key must be non-empty")
    state_id = "state-0001"
    record_id = "record-0001"
    return ContinuityFixture(
        identity_label=identity,
        current_state_id=state_id,
        record_id=record_id,
        evaluator_reference=bytes(value),
        representation=_xor(value, key),
        decoder_key=bytes(key),
        identity_index=((identity, record_id),),
        process_state_available=True,
        history=("state-0000", state_id),
    )


def intervene(fixture: ContinuityFixture, *, remove_representation: bool = False,
              remove_decoder: bool = False, remove_identity_index: bool = False,
              remove_process_state: bool = False, remove_history: bool = False,
              remove_identity_label: bool = False,
              remove_record: bool = False) -> ContinuityFixture:
    """Return an isolated immutable intervention; never mutates the source."""
    return replace(
        fixture,
        representation=None if remove_representation else fixture.representation,
        decoder_key=None if remove_decoder else fixture.decoder_key,
        identity_index=None if remove_identity_index else fixture.identity_index,
        process_state_available=(fixture.process_state_available and not remove_process_state),
        history=None if remove_history else fixture.history,
        identity_label=None if remove_identity_label else fixture.identity_label,
        record_id=None if remove_record else fixture.record_id,
    )


def evaluate(fixture: ContinuityFixture) -> ScenarioResult:
    """Evaluate each dimension independently, without fallback or inference."""
    if not fixture.process_state_available:
        unavailable = DimensionObservation(
            DimensionOutcome.ABSTAIN,
            "Process state is unavailable; this evaluator does not infer a result.",
        )
        return ScenarioResult("custom", unavailable, unavailable, unavailable)

    if fixture.representation is None or fixture.decoder_key is None:
        recovery = DimensionObservation(
            DimensionOutcome.NOT_ESTABLISHED,
            "Representation or decoder dependency is absent.",
        )
    else:
        recovered = _xor(fixture.representation, fixture.decoder_key)
        recovery = DimensionObservation(
            DimensionOutcome.ESTABLISHED_WITHIN_MODEL
            if recovered == fixture.evaluator_reference
            else DimensionOutcome.NOT_ESTABLISHED,
            "Value compared with the evaluator reference using the declared decoder.",
            recovered if recovered == fixture.evaluator_reference else None,
        )

    indexed_record = None
    if fixture.identity_label is not None and fixture.identity_index is not None:
        indexed_record = dict(fixture.identity_index).get(fixture.identity_label)
    addressable = indexed_record is not None and fixture.record_id is not None and indexed_record == fixture.record_id
    address = DimensionObservation(
        DimensionOutcome.ESTABLISHED_WITHIN_MODEL if addressable else DimensionOutcome.NOT_ESTABLISHED,
        "Addressability requires the identity label, declared index, and matching record.",
    )

    lineage_ok = bool(
        fixture.current_state_id
        and fixture.history
        and len(fixture.history) >= 2
        and fixture.history[-1] == fixture.current_state_id
    )
    lineage = DimensionObservation(
        DimensionOutcome.ESTABLISHED_WITHIN_MODEL if lineage_ok else DimensionOutcome.NOT_ESTABLISHED,
        "Lineage requires a declared predecessor sequence ending at the current state.",
    )
    return ScenarioResult("custom", recovery, address, lineage)


def run_intervention_matrix(fixture: ContinuityFixture | None = None) -> InterventionReport:
    """Run intact, five one-factor removals, and a combined removal scenario."""
    baseline = fixture or make_fixture()
    cases = (
        ("intact", {}),
        ("representation_removed", {"remove_representation": True}),
        ("decoder_removed", {"remove_decoder": True}),
        ("identity_index_removed", {"remove_identity_index": True}),
        ("process_state_removed", {"remove_process_state": True}),
        ("history_removed", {"remove_history": True}),
        ("representation_and_decoder_removed", {
            "remove_representation": True, "remove_decoder": True,
        }),
    )
    results = []
    for name, changes in cases:
        evaluated = evaluate(intervene(baseline, **changes))
        results.append(replace(evaluated, scenario=name))
    return InterventionReport(
        schema="uiet-synthetic-intervention-matrix-v1",
        scenarios=tuple(results),
        warnings=(
            "All removals are immutable in-memory fixture changes, not physical or secure erasure.",
            "The evaluator reference remains available to this test harness for comparison.",
            "ESTABLISHED_WITHIN_MODEL means only that declared synthetic dependencies satisfy the model criterion.",
            "A finite declared dependency list cannot prove the absence of unknown information channels.",
            "The XOR transform is illustrative and is not suitable for protecting real information.",
        ),
    )
