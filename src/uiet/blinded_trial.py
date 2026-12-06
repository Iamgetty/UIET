"""Blinded-trial primitives for UIET continuity experiments.

IMPORTANT: This is a single-process simulation harness. The evaluator's answer
key is held in a separate object from the system-under-test interface, but this
module does NOT provide operating-system isolation, secure key custody, or
proof that hidden state has been eliminated. Do not use it for a primary
representation-removal trial until those controls are independently built
and reviewed.
"""

from __future__ import annotations

import secrets
from dataclasses import dataclass
from math import comb
from typing import Callable, Iterable, Protocol

VALUES = ("BLUE", "RED")
RESPONSES = frozenset((*VALUES, "ABSTAIN"))


class QuerySystem(Protocol):
    """Minimal interface exposed to the blinded query runner."""

    def query(self, identity_token: str) -> str:
        """Return BLUE, RED, or ABSTAIN."""


@dataclass(frozen=True, slots=True)
class Trial:
    """Public trial input; intentionally contains no assigned value."""

    trial_id: int
    identity_token: str


@dataclass(frozen=True, slots=True)
class TrialResult:
    """Scored aggregate. Raw key and token-to-value mapping are not included."""

    trials: int
    correct: int
    incorrect: int
    abstentions: int
    accuracy: float


class EvaluatorKey:
    """Evaluator-only assignment key.

    Keep this object outside the system-under-test process in any real
    deployment. In this module it is only an API-level separation.
    """

    def __init__(self, assignments: dict[str, str]) -> None:
        if not assignments:
            raise ValueError("At least one assignment is required.")
        if any(value not in VALUES for value in assignments.values()):
            raise ValueError("Assignments must be BLUE or RED.")
        self.__assignments = dict(assignments)

    def score(self, trials: Iterable[Trial], outputs: Iterable[str]) -> TrialResult:
        trial_list = list(trials)
        output_list = list(outputs)
        if len(trial_list) != len(output_list):
            raise ValueError("One output is required for each trial.")
        if len({trial.identity_token for trial in trial_list}) != len(trial_list):
            raise ValueError("Each identity token may be queried only once.")

        correct = 0
        abstentions = 0
        for trial, output in zip(trial_list, output_list, strict=True):
            expected = self.__assignments.get(trial.identity_token)
            if expected is None:
                raise ValueError("Trial token is not present in evaluator key.")
            if output not in RESPONSES:
                output = "ABSTAIN"
            if output == "ABSTAIN":
                abstentions += 1
            elif output == expected:
                correct += 1

        total = len(trial_list)
        incorrect = total - correct
        return TrialResult(
            trials=total,
            correct=correct,
            incorrect=incorrect,
            abstentions=abstentions,
            accuracy=correct / total if total else 0.0,
        )


def generate_blinded_trials(count: int) -> tuple[list[Trial], EvaluatorKey]:
    """Generate opaque tokens and independent random binary assignments.

    Returns public trial inputs separately from the evaluator-only key.
    The caller must not pass EvaluatorKey or its contents to QuerySystem.
    """
    if count < 1:
        raise ValueError("count must be at least one.")

    tokens: set[str] = set()
    while len(tokens) < count:
        tokens.add(secrets.token_urlsafe(24))

    assignments = {
        token: secrets.choice(VALUES)
        for token in tokens
    }
    trials = [
        Trial(trial_id=index, identity_token=token)
        for index, token in enumerate(tokens, start=1)
    ]
    secrets.SystemRandom().shuffle(trials)
    return trials, EvaluatorKey(assignments)


def run_blinded_queries(
    system: QuerySystem,
    trials: Iterable[Trial],
) -> list[str]:
    """Query each token once without passing evaluator-key material."""
    outputs: list[str] = []
    for trial in trials:
        try:
            outputs.append(system.query(trial.identity_token))
        except Exception:
            # Fail closed; an exception cannot be silently dropped.
            outputs.append("ABSTAIN")
    return outputs


def exact_binomial_upper_tail(successes: int, trials: int, p: float = 0.5) -> float:
    """Return P[X >= successes] for X~Binomial(trials, p).

    This is a simple exact calculation for the small, fixed trial counts used
    in the protocol. It is not a substitute for validating model assumptions.
    """
    if trials < 0 or not 0.0 <= p <= 1.0:
        raise ValueError("Invalid binomial parameters.")
    if not 0 <= successes <= trials:
        raise ValueError("successes must be between zero and trials.")
    if p == 0.0:
        return 1.0 if successes == 0 else 0.0
    if p == 1.0:
        return 1.0
    return sum(
        comb(trials, k) * (p**k) * ((1.0 - p) ** (trials - k))
        for k in range(successes, trials + 1)
    )


def analyze_result(result: TrialResult, alpha: float = 0.001) -> dict[str, float | bool]:
    """Apply the pre-registered one-sided binomial decision threshold."""
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must be between zero and one.")
    p_value = exact_binomial_upper_tail(result.correct, result.trials, 0.5)
    return {
        "accuracy": result.accuracy,
        "p_value": p_value,
        "alpha": alpha,
        "above_chance_threshold": p_value < alpha,
    }
