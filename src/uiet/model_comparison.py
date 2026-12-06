"""Unified continuity comparison harness for UIET STEP-024.

The first two models are conventional executable controls. The third is an
identity-only interface with no supplied mechanism; it must abstain. This
module intentionally does not simulate or claim carrier-free existence.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Protocol

from uiet.chained_binary import ChainedBinaryModel
from uiet.dynamic_binary import DynamicBinaryModel


class ModelKind(str, Enum):
    REENCODING = "REENCODING"
    CHAINED_REGENERATION = "CHAINED_REGENERATION"
    IDENTITY_CONTINUITY_CANDIDATE = "IDENTITY_CONTINUITY_CANDIDATE"


class OutcomeStatus(str, Enum):
    RECOVERED = "RECOVERED"
    ABSTAIN = "ABSTAIN"


class ContinuityProvider(Protocol):
    """Proposed identity-only resolution boundary.

    A future provider must document and expose its mechanism and dependencies.
    The protocol itself is not a mechanism and conveys no evidence of recovery.
    """

    def resolve(self, identity: str) -> bytes | None:
        """Return information for identity, or None when unresolved."""


class UninstantiatedContinuityProvider:
    """Honest null implementation: no carrier or recovery mechanism exists."""

    def resolve(self, identity: str) -> bytes | None:
        if not identity:
            raise ValueError("identity must not be empty")
        return None


@dataclass(frozen=True)
class ModelOutcome:
    model: ModelKind
    status: OutcomeStatus
    exact_match: bool | None
    identity_addressable: bool
    generation: int
    active_representation_count: int | None
    declared_dependencies: tuple[str, ...]
    explanation: str


@dataclass(frozen=True)
class ComparisonReport:
    identity: str
    ticks: int
    outcomes: tuple[ModelOutcome, ...]


_REENCODING_DEPENDENCIES = (
    "current_binary_representation",
    "key",
    "current_nonce",
    "identity_to_current_state_reference",
    "transformation_implementation",
)
_CHAINED_DEPENDENCIES = (
    "current_binary_representation",
    "key",
    "nonce_seed",
    "generation_count",
    "identity_label",
    "transformation_implementation",
)


def compare_models(
    identity: str,
    information: bytes,
    key: bytes,
    *,
    nonce_seed: bytes,
    ticks: int = 0,
    continuity_provider: ContinuityProvider | None = None,
) -> ComparisonReport:
    """Run both conventional controls and an identity-only candidate equally.

    Ticks are explicit logical transitions, not wall-clock milliseconds.
    Expected information is never passed to the candidate provider.
    """
    if not identity:
        raise ValueError("identity must not be empty")
    if not information:
        raise ValueError("information must not be empty")
    if ticks < 0:
        raise ValueError("ticks cannot be negative")

    reencoding = DynamicBinaryModel(identity, information, key, nonce_seed=nonce_seed)
    chained = ChainedBinaryModel(identity, information, key, nonce_seed=nonce_seed)

    for _ in range(ticks):
        reencoding.tick()
        chained.tick()

    reencoded_value = reencoding.read()
    chained_value = chained.read()
    reencoding_identity = reencoding.snapshot().identity
    chained_identity = chained.snapshot().identity

    conventional = (
        ModelOutcome(
            model=ModelKind.REENCODING,
            status=OutcomeStatus.RECOVERED,
            exact_match=reencoded_value == information,
            identity_addressable=reencoding_identity == identity,
            generation=reencoding.generation,
            active_representation_count=1,
            declared_dependencies=_REENCODING_DEPENDENCIES,
            explanation=(
                "Decoded current representation with retained key and nonce; "
                "identity remains an explicit object field."
            ),
        ),
        ModelOutcome(
            model=ModelKind.CHAINED_REGENERATION,
            status=OutcomeStatus.RECOVERED,
            exact_match=chained_value == information,
            identity_addressable=chained_identity == identity,
            generation=chained.generation,
            active_representation_count=chained.retained_representation_count,
            declared_dependencies=_CHAINED_DEPENDENCIES,
            explanation=(
                "Reversed the generation chain using current representation, "
                "key, nonce seed, generation count, and transformation code."
            ),
        ),
    )

    provider = continuity_provider or UninstantiatedContinuityProvider()
    candidate_value = provider.resolve(identity)
    candidate = ModelOutcome(
        model=ModelKind.IDENTITY_CONTINUITY_CANDIDATE,
        status=(
            OutcomeStatus.RECOVERED
            if candidate_value is not None
            else OutcomeStatus.ABSTAIN
        ),
        exact_match=(
            candidate_value == information if candidate_value is not None else None
        ),
        identity_addressable=candidate_value is not None,
        generation=ticks,
        active_representation_count=None,
        declared_dependencies=("provider_mechanism_not_yet_specified",),
        explanation=(
            "Provider returned a value; its mechanism and all dependencies "
            "must be independently audited before interpreting this as evidence."
            if candidate_value is not None
            else "No independently specified identity-to-information mechanism; "
            "candidate abstains rather than inventing or reconstructing a value."
        ),
    )

    return ComparisonReport(
        identity=identity,
        ticks=ticks,
        outcomes=conventional + (candidate,),
    )
