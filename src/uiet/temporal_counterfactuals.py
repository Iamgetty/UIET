"""STEP-059 repeated temporal signatures and counterfactual comparison.

This evaluator classifies supplied trial records. It does not execute interventions,
verify mechanism states, authenticate evidence, or establish causation.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class CounterfactualCondition(str, Enum):
    BASELINE = "BASELINE"
    MECHANISMS_ENABLED = "MECHANISMS_ENABLED"
    MECHANISMS_DISABLED = "MECHANISMS_DISABLED"
    RECOVERY_DELAYED = "RECOVERY_DELAYED"
    CHANNEL_REINTRODUCED = "CHANNEL_REINTRODUCED"


class TrialOutcome(str, Enum):
    AVAILABLE = "AVAILABLE"
    UNAVAILABLE = "UNAVAILABLE"
    ABSTAIN = "ABSTAIN"


class CounterfactualClassification(str, Enum):
    INELIGIBLE = "INELIGIBLE"
    INCOMPLETE_CONDITION_COVERAGE = "INCOMPLETE_CONDITION_COVERAGE"
    REPEATED_SIGNATURES_CONSISTENT = "REPEATED_SIGNATURES_CONSISTENT"
    CONDITION_DEPENDENT_SIGNATURES = "CONDITION_DEPENDENT_SIGNATURES"
    WITHIN_CONDITION_VARIABILITY = "WITHIN_CONDITION_VARIABILITY"


@dataclass(frozen=True, slots=True)
class TrialRecord:
    trial_ref: str
    matched_set_ref: str
    condition: CounterfactualCondition
    replicate_index: int
    outcome: TrialOutcome
    environment_ref: str
    matching_signature: str
    evidence_refs: tuple[str, ...]
    active_mechanisms: tuple[str, ...] = ()
    channel_state_ref: str = ""
    elapsed_ms: int | None = None
    assignment_randomized_verified: bool = False
    intervention_fidelity_verified: bool = False


@dataclass(frozen=True, slots=True)
class MatchedTrialSet:
    set_ref: str
    trials: tuple[TrialRecord, ...]
    required_conditions: tuple[CounterfactualCondition, ...]
    minimum_replicates_per_condition: int = 2
    independent_reviewer_ref: str = ""


@dataclass(frozen=True, slots=True)
class ConditionSummary:
    condition: CounterfactualCondition
    trial_count: int
    available_count: int
    unavailable_count: int
    abstain_count: int
    outcome_signature: tuple[str, ...]
    elapsed_min_ms: int | None
    elapsed_max_ms: int | None


@dataclass(frozen=True, slots=True)
class ConditionContrast:
    condition: CounterfactualCondition
    baseline_signature: tuple[str, ...]
    condition_signature: tuple[str, ...]
    differs_from_baseline: bool


@dataclass(frozen=True, slots=True)
class CounterfactualAssessment:
    classification: CounterfactualClassification
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    missing_conditions: tuple[CounterfactualCondition, ...]
    summaries: tuple[ConditionSummary, ...]
    contrasts: tuple[ConditionContrast, ...]
    within_condition_variability: tuple[CounterfactualCondition, ...]
    design_verification_gate_passed: bool = False
    independent_continuity_established: bool = False


def assess_matched_trials(trial_set: MatchedTrialSet) -> CounterfactualAssessment:
    blockers: list[str] = []
    warnings: list[str] = []
    if not trial_set.set_ref.strip():
        blockers.append("Matched-set reference is empty.")
    if not trial_set.independent_reviewer_ref.strip():
        blockers.append("Independent reviewer reference is missing.")
    if trial_set.minimum_replicates_per_condition < 2:
        blockers.append("At least two replicates per condition are required.")
    if not trial_set.required_conditions:
        blockers.append("No required conditions were declared.")
    if len(set(trial_set.required_conditions)) != len(trial_set.required_conditions):
        blockers.append("Required conditions contain duplicates.")
    if not trial_set.trials:
        blockers.append("No trial records were supplied.")

    trial_refs: set[str] = set()
    replicate_keys: set[tuple[CounterfactualCondition, int]] = set()
    environments: set[str] = set()
    matching_signatures: set[str] = set()
    counts = {condition: 0 for condition in trial_set.required_conditions}
    grouped: dict[CounterfactualCondition, list[TrialRecord]] = {
        condition: [] for condition in trial_set.required_conditions
    }

    for trial in trial_set.trials:
        ref = trial.trial_ref.strip()
        if not ref:
            blockers.append("A trial has an empty reference.")
        elif ref in trial_refs:
            blockers.append(f"Duplicate trial reference: {ref}.")
        trial_refs.add(ref)
        if trial.matched_set_ref != trial_set.set_ref:
            blockers.append(f"Trial {ref or '<empty>'} belongs to a different matched set.")
        if trial.condition not in grouped:
            blockers.append(f"Trial {ref or '<empty>'} uses an undeclared condition.")
            continue
        key = (trial.condition, trial.replicate_index)
        if trial.replicate_index < 0:
            blockers.append(f"Trial {ref or '<empty>'} has a negative replicate index.")
        if key in replicate_keys:
            blockers.append(f"Duplicate replicate index for condition {trial.condition.value}.")
        replicate_keys.add(key)
        counts[trial.condition] += 1
        grouped[trial.condition].append(trial)
        if not trial.environment_ref.strip():
            blockers.append(f"Trial {ref or '<empty>'} lacks an environment reference.")
        else:
            environments.add(trial.environment_ref)
        if not trial.matching_signature.strip():
            blockers.append(f"Trial {ref or '<empty>'} lacks a matching signature.")
        else:
            matching_signatures.add(trial.matching_signature)
        if not trial.evidence_refs or any(not x.strip() for x in trial.evidence_refs):
            blockers.append(f"Trial {ref or '<empty>'} lacks complete evidence references.")
        if len(set(trial.evidence_refs)) != len(trial.evidence_refs):
            blockers.append(f"Trial {ref or '<empty>'} repeats an evidence reference.")
        if trial.elapsed_ms is not None and trial.elapsed_ms < 0:
            blockers.append(f"Trial {ref or '<empty>'} has negative elapsed time.")
        if trial.condition is CounterfactualCondition.MECHANISMS_ENABLED and not trial.active_mechanisms:
            blockers.append(f"Trial {ref or '<empty>'} declares mechanisms enabled but lists none.")
        if trial.condition is CounterfactualCondition.MECHANISMS_DISABLED and trial.active_mechanisms:
            blockers.append(f"Trial {ref or '<empty>'} lists mechanisms in the disabled condition.")
        if trial.condition is CounterfactualCondition.CHANNEL_REINTRODUCED and not trial.channel_state_ref.strip():
            blockers.append(f"Trial {ref or '<empty>'} lacks a channel reintroduction state reference.")

    if len(environments) > 1:
        blockers.append("Trials do not share one declared environment.")
    if len(matching_signatures) > 1:
        blockers.append("Trials do not share the predeclared matching signature.")

    missing = tuple(c for c in trial_set.required_conditions if counts[c] == 0)
    under_replicated = [
        c for c in trial_set.required_conditions
        if counts[c] < trial_set.minimum_replicates_per_condition
    ]
    if under_replicated:
        warnings.append("One or more conditions do not meet the predeclared replicate minimum.")

    summaries: list[ConditionSummary] = []
    variability: list[CounterfactualCondition] = []
    for condition in trial_set.required_conditions:
        records = grouped[condition]
        outcomes = [r.outcome.value for r in records]
        signature = tuple(sorted(outcomes))
        if len(set(outcomes)) > 1:
            variability.append(condition)
        times = [r.elapsed_ms for r in records if r.elapsed_ms is not None]
        summaries.append(ConditionSummary(
            condition, len(records),
            sum(r.outcome is TrialOutcome.AVAILABLE for r in records),
            sum(r.outcome is TrialOutcome.UNAVAILABLE for r in records),
            sum(r.outcome is TrialOutcome.ABSTAIN for r in records),
            signature, min(times) if times else None, max(times) if times else None,
        ))

    summary_by_condition = {s.condition: s for s in summaries}
    baseline = summary_by_condition.get(CounterfactualCondition.BASELINE)
    contrasts: list[ConditionContrast] = []
    if baseline:
        for condition in trial_set.required_conditions:
            if condition is CounterfactualCondition.BASELINE:
                continue
            signature = summary_by_condition[condition].outcome_signature
            contrasts.append(ConditionContrast(
                condition, baseline.outcome_signature, signature,
                bool(signature) and bool(baseline.outcome_signature) and signature != baseline.outcome_signature,
            ))

    if not all(r.assignment_randomized_verified for r in trial_set.trials):
        warnings.append("Randomized condition assignment is not independently verified.")
    if not all(r.intervention_fidelity_verified for r in trial_set.trials):
        warnings.append("Intervention fidelity is not independently verified.")
    warnings.append("A condition association is not causal proof without verified randomization, intervention fidelity, and independent measurement.")
    warnings.append("Repeated identical outcomes do not rule out hidden channels, shared bias, or common-mode measurement error.")
    warnings.append("ABSTAIN is retained as its own outcome and is not silently converted to availability or unavailability.")
    warnings.append("This evaluator trusts supplied records and does not execute interventions or authenticate evidence.")

    eligible = not blockers and not missing and not under_replicated
    any_contrast = any(c.differs_from_baseline for c in contrasts)
    if blockers:
        classification = CounterfactualClassification.INELIGIBLE
    elif missing or under_replicated:
        classification = CounterfactualClassification.INCOMPLETE_CONDITION_COVERAGE
    elif variability:
        classification = CounterfactualClassification.WITHIN_CONDITION_VARIABILITY
    elif any_contrast:
        classification = CounterfactualClassification.CONDITION_DEPENDENT_SIGNATURES
    else:
        classification = CounterfactualClassification.REPEATED_SIGNATURES_CONSISTENT

    causal = bool(eligible and trial_set.trials) and all(
        r.assignment_randomized_verified and r.intervention_fidelity_verified
        for r in trial_set.trials
    )
    if not causal:
        warnings.append("Causal interpretation is not permitted by the supplied verification flags.")
    return CounterfactualAssessment(
        classification, tuple(blockers), tuple(warnings), missing,
        tuple(summaries), tuple(contrasts), tuple(variability), causal, False,
    )
