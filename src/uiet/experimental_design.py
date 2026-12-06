"""STEP-060 exact binomial design and analysis utilities.

All calculations assume independent Bernoulli observations. The module checks
declared design requirements; it cannot authenticate blinding, randomization,
independence, leakage audits, or reviewer approval.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import exp, isfinite, lgamma, log, log1p


class DesignClassification(str, Enum):
    INELIGIBLE = "INELIGIBLE"
    INSUFFICIENT_POWER = "INSUFFICIENT_POWER"
    READY_FOR_INDEPENDENT_REVIEW = "READY_FOR_INDEPENDENT_REVIEW"


@dataclass(frozen=True, slots=True)
class ExperimentalDesign:
    sample_size: int
    null_probability: float = 0.5
    target_probability: float = 0.6
    alpha: float = 0.001
    target_power: float = 0.9
    independent_assignments_declared: bool = False
    one_query_per_identity: bool = False
    blinded: bool = False
    independent_evaluator: bool = False
    no_optional_stopping: bool = False
    no_posthoc_exclusions: bool = False
    analysis_version_ref: str = ""
    randomization_protocol_ref: str = ""
    leakage_audit_ref: str = ""
    independent_reviewer_ref: str = ""


@dataclass(frozen=True, slots=True)
class DesignAssessment:
    classification: DesignClassification
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    critical_success_count: int | None
    achieved_power: float | None
    minimum_sample_size: int | None
    assumptions: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class BinomialResult:
    sample_size: int
    correct_count: int
    observed_accuracy: float
    critical_success_count: int
    exact_one_sided_p_value: float
    confidence_level: float
    confidence_interval: tuple[float, float]
    reject_null: bool


def _validate_probability(value: float, name: str, *, open_interval: bool = False) -> None:
    if not isfinite(value):
        raise ValueError(f"{name} must be finite.")
    if open_interval and not 0 < value < 1:
        raise ValueError(f"{name} must be strictly between 0 and 1.")
    if not open_interval and not 0 <= value <= 1:
        raise ValueError(f"{name} must be between 0 and 1.")


def _pmf(n: int, k: int, p: float) -> float:
    if k < 0 or k > n:
        return 0.0
    if p == 0:
        return 1.0 if k == 0 else 0.0
    if p == 1:
        return 1.0 if k == n else 0.0
    log_value = (
        lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)
        + k * log(p) + (n - k) * log1p(-p)
    )
    return exp(log_value)


def binomial_upper_tail(n: int, p: float, threshold: int) -> float:
    """Return P[X >= threshold] for X ~ Binomial(n, p)."""
    if n < 0:
        raise ValueError("n must be nonnegative.")
    _validate_probability(p, "p")
    if threshold <= 0:
        return 1.0
    if threshold > n:
        return 0.0
    return min(1.0, sum(_pmf(n, k, p) for k in range(threshold, n + 1)))


def binomial_lower_tail(n: int, p: float, threshold: int) -> float:
    """Return P[X <= threshold] for X ~ Binomial(n, p)."""
    if n < 0:
        raise ValueError("n must be nonnegative.")
    _validate_probability(p, "p")
    if threshold < 0:
        return 0.0
    if threshold >= n:
        return 1.0
    return min(1.0, sum(_pmf(n, k, p) for k in range(0, threshold + 1)))


def critical_success_count(n: int, null_probability: float, alpha: float) -> int:
    """Smallest k for which the one-sided exact upper-tail test rejects H0."""
    if n <= 0:
        raise ValueError("n must be positive.")
    _validate_probability(null_probability, "null_probability", open_interval=True)
    _validate_probability(alpha, "alpha", open_interval=True)
    for k in range(n + 1):
        if binomial_upper_tail(n, null_probability, k) <= alpha:
            return k
    return n + 1


def exact_power(n: int, null_probability: float, alternative_probability: float, alpha: float) -> float:
    _validate_probability(alternative_probability, "alternative_probability", open_interval=True)
    cutoff = critical_success_count(n, null_probability, alpha)
    return binomial_upper_tail(n, alternative_probability, cutoff)


def minimum_sample_size(
    null_probability: float,
    alternative_probability: float,
    alpha: float,
    target_power: float,
    *,
    maximum_n: int = 10000,
) -> int:
    """Find the smallest n meeting target power under a one-sided exact test."""
    _validate_probability(null_probability, "null_probability", open_interval=True)
    _validate_probability(alternative_probability, "alternative_probability", open_interval=True)
    _validate_probability(alpha, "alpha", open_interval=True)
    _validate_probability(target_power, "target_power", open_interval=True)
    if alternative_probability <= null_probability:
        raise ValueError("Alternative probability must exceed the null probability.")
    if maximum_n <= 0:
        raise ValueError("maximum_n must be positive.")
    for n in range(1, maximum_n + 1):
        if exact_power(n, null_probability, alternative_probability, alpha) >= target_power:
            return n
    raise ValueError("Target power was not reached within maximum_n.")


def clopper_pearson_interval(n: int, successes: int, alpha: float) -> tuple[float, float]:
    """Two-sided exact Clopper-Pearson interval with coverage 1-alpha."""
    if n <= 0 or not 0 <= successes <= n:
        raise ValueError("Require n > 0 and 0 <= successes <= n.")
    _validate_probability(alpha, "alpha", open_interval=True)
    tail = alpha / 2
    if successes == 0:
        lower = 0.0
    else:
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2
            if binomial_upper_tail(n, mid, successes) < tail:
                lo = mid
            else:
                hi = mid
        lower = (lo + hi) / 2
    if successes == n:
        upper = 1.0
    else:
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2
            if binomial_lower_tail(n, mid, successes) > tail:
                lo = mid
            else:
                hi = mid
        upper = (lo + hi) / 2
    return lower, upper


def assess_experimental_design(design: ExperimentalDesign) -> DesignAssessment:
    blockers: list[str] = []
    warnings = [
        "Declared independence is an assumption requiring external design and audit evidence.",
        "A passed design gate means ready for independent review, not approved or authorized to run.",
        "The target alternative probability is a design choice and must be justified before outcome collection.",
        "This calculation does not correct for clustering, adaptive queries, leakage, or dependence.",
    ]
    if design.sample_size <= 0:
        blockers.append("Sample size must be positive.")
    for name, value in (
        ("null_probability", design.null_probability),
        ("target_probability", design.target_probability),
        ("alpha", design.alpha),
        ("target_power", design.target_power),
    ):
        try:
            _validate_probability(value, name, open_interval=True)
        except ValueError as exc:
            blockers.append(str(exc))
    if design.target_probability <= design.null_probability:
        blockers.append("Target probability must exceed the null probability.")
    if not design.independent_assignments_declared:
        blockers.append("Independent assignments are not declared.")
    if not design.one_query_per_identity:
        blockers.append("One query per identity is not enforced.")
    if not design.blinded:
        blockers.append("Blinding is not declared.")
    if not design.independent_evaluator:
        blockers.append("An independent evaluator is not declared.")
    if not design.no_optional_stopping:
        blockers.append("No-optional-stopping rule is not fixed.")
    if not design.no_posthoc_exclusions:
        blockers.append("No-post-hoc-exclusions rule is not fixed.")
    for name, value in (
        ("analysis version", design.analysis_version_ref),
        ("randomization protocol", design.randomization_protocol_ref),
        ("leakage audit", design.leakage_audit_ref),
        ("independent reviewer", design.independent_reviewer_ref),
    ):
        if not value.strip():
            blockers.append(f"Missing {name} reference.")

    if blockers:
        return DesignAssessment(
            DesignClassification.INELIGIBLE, tuple(blockers), tuple(warnings),
            None, None, None,
            ("Independent Bernoulli trials", "Fixed one-sided exact binomial test"),
        )
    cutoff = critical_success_count(design.sample_size, design.null_probability, design.alpha)
    power = exact_power(
        design.sample_size, design.null_probability,
        design.target_probability, design.alpha,
    )
    minimum_n = minimum_sample_size(
        design.null_probability, design.target_probability,
        design.alpha, design.target_power,
    )
    classification = (
        DesignClassification.READY_FOR_INDEPENDENT_REVIEW
        if power >= design.target_power
        else DesignClassification.INSUFFICIENT_POWER
    )
    if classification is DesignClassification.INSUFFICIENT_POWER:
        warnings.append("Declared sample size does not meet the predeclared target power.")
    return DesignAssessment(
        classification, (), tuple(warnings), cutoff, power, minimum_n,
        ("Independent Bernoulli trials", "One-sided exact binomial test", "No interim stopping"),
    )


def analyze_binomial_result(
    n: int, correct_count: int, *, null_probability: float = 0.5, alpha: float = 0.001,
) -> BinomialResult:
    if n <= 0 or not 0 <= correct_count <= n:
        raise ValueError("Require n > 0 and 0 <= correct_count <= n.")
    _validate_probability(null_probability, "null_probability", open_interval=True)
    _validate_probability(alpha, "alpha", open_interval=True)
    cutoff = critical_success_count(n, null_probability, alpha)
    p_value = binomial_upper_tail(n, null_probability, correct_count)
    interval = clopper_pearson_interval(n, correct_count, alpha)
    return BinomialResult(
        n, correct_count, correct_count / n, cutoff, p_value,
        1 - alpha, interval, correct_count >= cutoff,
    )
