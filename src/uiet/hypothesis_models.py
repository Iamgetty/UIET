"""STEP-027: competing hypotheses about identity-information correspondence.

Predictions are explicit epistemic commitments, not a simulation of any
carrier-free mechanism. In particular, an ontological-survival prediction
does not imply that an evaluator can retrieve or observe the relationship.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Hypothesis(str, Enum):
    REPRESENTATIONAL = "H1_REPRESENTATIONAL"
    CAUSAL = "H2_CAUSAL"
    FUNDAMENTAL = "H3_FUNDAMENTAL"


class Intervention(str, Enum):
    INTACT = "INTACT"
    REPRESENTATION_REMOVED = "REPRESENTATION_REMOVED"
    CAUSAL_PROCESS_INTERRUPTED = "CAUSAL_PROCESS_INTERRUPTED"
    BOTH_REMOVED = "BOTH_REMOVED"


class Prediction(str, Enum):
    SURVIVES = "SURVIVES"
    DOES_NOT_SURVIVE = "DOES_NOT_SURVIVE"
    UNDERDETERMINED = "UNDERDETERMINED"


@dataclass(frozen=True)
class HypothesisAssessment:
    hypothesis: Hypothesis
    intervention: Intervention
    correspondence_existence: Prediction
    recoverability: Prediction
    manifestation: Prediction
    required_commitment: str
    unresolved_dependency: str


def assess(hypothesis: Hypothesis, intervention: Intervention) -> HypothesisAssessment:
    """Return declared predictions for a hypothesis/intervention pair.

    H3's survival claim is deliberately separated from recovery: H3 alone
    supplies no readout mechanism, so recoverability and manifestation remain
    underdetermined after both ordinary channels are removed.
    """
    if hypothesis is Hypothesis.REPRESENTATIONAL:
        survives = intervention is Intervention.INTACT
        return HypothesisAssessment(
            hypothesis, intervention,
            Prediction.SURVIVES if survives else Prediction.DOES_NOT_SURVIVE,
            Prediction.SURVIVES if survives else Prediction.DOES_NOT_SURVIVE,
            Prediction.SURVIVES if survives else Prediction.DOES_NOT_SURVIVE,
            "Correspondence depends on an extant representation that encodes it.",
            "The representation and its access path must be inventoried.",
        )

    if hypothesis is Hypothesis.CAUSAL:
        survives = intervention is not Intervention.CAUSAL_PROCESS_INTERRUPTED and intervention is not Intervention.BOTH_REMOVED
        if intervention is Intervention.REPRESENTATION_REMOVED:
            survives = True
        return HypothesisAssessment(
            hypothesis, intervention,
            Prediction.SURVIVES if survives else Prediction.DOES_NOT_SURVIVE,
            Prediction.SURVIVES if survives else Prediction.UNDERDETERMINED,
            Prediction.UNDERDETERMINED,
            "A specified, uninterrupted causal carrier maintains correspondence.",
            "The causal carrier may itself encode information and must be disclosed.",
        )

    if hypothesis is Hypothesis.FUNDAMENTAL:
        return HypothesisAssessment(
            hypothesis, intervention,
            Prediction.SURVIVES,
            Prediction.UNDERDETERMINED,
            Prediction.UNDERDETERMINED,
            "Correspondence exists independently of the tested representation and causal process.",
            "A non-circular criterion and independent readout are not yet specified.",
        )

    raise ValueError(f"unsupported hypothesis: {hypothesis!r}")


def full_prediction_matrix() -> tuple[HypothesisAssessment, ...]:
    """Return every hypothesis/intervention combination in stable order."""
    return tuple(
        assess(hypothesis, intervention)
        for hypothesis in Hypothesis
        for intervention in Intervention
    )


def forced_guess_chance(number_of_balanced_labels: int) -> float:
    """Chance accuracy when assignment is independent of all SUT-accessible state."""
    if isinstance(number_of_balanced_labels, bool) or number_of_balanced_labels < 2:
        raise ValueError("number_of_balanced_labels must be an integer >= 2")
    if not isinstance(number_of_balanced_labels, int):
        raise ValueError("number_of_balanced_labels must be an integer >= 2")
    return 1.0 / number_of_balanced_labels
