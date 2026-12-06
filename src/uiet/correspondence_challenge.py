"""Mechanism-neutral synthetic correspondence challenge.

This is a local research harness for testing intervention protocols against
synthetic controls. Evaluator assignments are separate at the API level only;
this is not a secure blinding boundary and is not the UIET-EXP-001 primary trial.
"""
from __future__ import annotations

import secrets
from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Protocol

VALUES = ("BLUE", "RED", "GREEN", "GOLD")
RESPONSES = frozenset((*VALUES, "ABSTAIN"))


class Intervention(str, Enum):
    INTACT = "intact"
    EXPLICIT_MAPPING_REMOVED = "explicit_mapping_removed"
    CANDIDATE_CARRIER_SCRAMBLED = "candidate_carrier_scrambled"
    CONTEXT_CHANGED = "context_changed"
    RESOLVER_RESTARTED = "resolver_restarted"


@dataclass(frozen=True, slots=True)
class ChallengeTrial:
    trial_id: int
    identity_token: str


@dataclass(frozen=True, slots=True)
class ChallengeQuery:
    trial_id: int
    identity_token: str
    intervention: Intervention


@dataclass(frozen=True, slots=True)
class ConditionScore:
    intervention: Intervention
    trials: int
    correct: int
    incorrect: int
    abstentions: int
    accuracy: float


@dataclass(frozen=True, slots=True)
class ChallengeResult:
    scores: tuple[ConditionScore, ...]


class ChallengeSystem(Protocol):
    def query(self, identity_token: str, intervention: Intervention) -> str:
        """Resolve a token under one declared intervention condition."""


class AssignmentKey:
    """Evaluator-side synthetic assignments; never pass to ChallengeSystem."""

    def __init__(self, assignments: dict[str, str]) -> None:
        if not assignments or any(value not in VALUES for value in assignments.values()):
            raise ValueError("Assignments must be non-empty and use declared values.")
        self.__assignments = dict(assignments)

    def score(
        self,
        intervention: Intervention,
        trials: Iterable[ChallengeTrial],
        outputs: Iterable[str],
    ) -> ConditionScore:
        trial_list, output_list = list(trials), list(outputs)
        if len(trial_list) != len(output_list):
            raise ValueError("One output is required for each trial.")
        tokens = [trial.identity_token for trial in trial_list]
        if len(tokens) != len(set(tokens)):
            raise ValueError("Identity tokens must be unique within a condition.")
        correct = abstentions = 0
        for trial, output in zip(trial_list, output_list, strict=True):
            expected = self.__assignments.get(trial.identity_token)
            if expected is None:
                raise ValueError("Unknown identity token.")
            if output not in RESPONSES:
                output = "ABSTAIN"
            if output == "ABSTAIN":
                abstentions += 1
            elif output == expected:
                correct += 1
        total = len(trial_list)
        return ConditionScore(
            intervention=intervention,
            trials=total,
            correct=correct,
            incorrect=total - correct,
            abstentions=abstentions,
            accuracy=correct / total if total else 0.0,
        )


def generate_challenge(count: int) -> tuple[list[ChallengeTrial], AssignmentKey]:
    """Generate independent opaque identities and four-way random assignments."""
    if count < 1:
        raise ValueError("count must be at least one.")
    tokens: set[str] = set()
    while len(tokens) < count:
        tokens.add(secrets.token_urlsafe(24))
    assignments = {token: secrets.choice(VALUES) for token in tokens}
    trials = [
        ChallengeTrial(index, token)
        for index, token in enumerate(tokens, start=1)
    ]
    secrets.SystemRandom().shuffle(trials)
    return trials, AssignmentKey(assignments)


def run_condition(
    system: ChallengeSystem,
    trials: Iterable[ChallengeTrial],
    intervention: Intervention,
) -> list[str]:
    """Send only identity token and declared intervention to the resolver."""
    outputs: list[str] = []
    for trial in trials:
        try:
            output = system.query(trial.identity_token, intervention)
        except Exception:
            output = "ABSTAIN"
        outputs.append(output if output in RESPONSES else "ABSTAIN")
    return outputs


def run_challenge(
    system: ChallengeSystem,
    trials: list[ChallengeTrial],
    evaluator: AssignmentKey,
    interventions: Iterable[Intervention] = tuple(Intervention),
) -> ChallengeResult:
    """Run each condition and return evaluator-scored condition summaries.

    This helper is for deterministic software-control tests only. A real
    blinded experiment needs evaluator and resolver in independent trust domains.
    """
    scores = []
    for intervention in interventions:
        outputs = run_condition(system, trials, intervention)
        scores.append(evaluator.score(intervention, trials, outputs))
    return ChallengeResult(tuple(scores))
