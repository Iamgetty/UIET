"""STEP-035 unified synthetic continuity and evidence report.

Combines STEP-033 control execution, STEP-034 intervention outcomes, and
STEP-032 declaration-level evidence gating. Synthetic evidence is deliberately
marked unverified, so this engine cannot promote its own output to independent
review eligibility or primary-trial authorization.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any

from .evidence_controls import (
    ControlKind,
    ControlPlan,
    ControlRecord,
    Dimension,
    DimensionObservation as GateObservation,
    EvidenceRecord,
    Outcome,
    audit_control_plan,
)
from .intervention_runner import (
    DimensionOutcome,
    InterventionReport,
    run_intervention_matrix,
)
from .synthetic_runner import SyntheticReport, run_synthetic_suite


@dataclass(frozen=True, slots=True)
class UnifiedReport:
    schema: str
    synthetic_controls: dict[str, Any]
    intervention_matrix: dict[str, Any]
    evidence_gate: dict[str, Any]
    dimension_totals: dict[str, dict[str, int]]
    warnings: tuple[str, ...]
    primary_trial_authorized: bool = False
    physical_removal_verified: bool = False
    storage_independent_existence_established: bool = False
    canonical_json: str = ""
    sha256: str = ""


def _jsonable(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, bytes):
        return {"encoding": "hex", "value": value.hex()}
    if isinstance(value, tuple):
        return [_jsonable(item) for item in value]
    if isinstance(value, list):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if hasattr(value, "__dataclass_fields__"):
        return _jsonable(asdict(value))
    return value


def _synthetic_control_plan() -> ControlPlan:
    """Create explicit fixture declarations, never authenticated evidence."""
    evidence = tuple(
        EvidenceRecord(
            evidence_id=f"synthetic-evidence-{index}",
            evidence_ref=f"synthetic://step-035/{index}",
            collected_by="synthetic-runner",
            custody_ref=f"synthetic-custody-{index}",
            independently_verified=False,
        )
        for index in range(1, 4)
    )

    def observations(expected: Outcome, ref: str) -> tuple[GateObservation, ...]:
        return tuple(
            GateObservation(dimension, expected, expected, ref)
            for dimension in Dimension
        )

    common = dict(
        independent_reviewer="not-appointed",
        operator_identity="synthetic-runner",
        evaluator_identity="synthetic-evaluator",
        preregistration_ref="synthetic://step-035/preregistration",
        custody_ref="synthetic://step-035/custody",
    )
    controls = (
        ControlRecord(
            control_id="synthetic-positive",
            kind=ControlKind.POSITIVE,
            observations=observations(Outcome.ESTABLISHED_WITHIN_MODEL, evidence[0].evidence_ref),
            **common,
        ),
        ControlRecord(
            control_id="synthetic-negative",
            kind=ControlKind.NEGATIVE,
            observations=observations(Outcome.ABSTAIN, evidence[1].evidence_ref),
            **common,
        ),
        ControlRecord(
            control_id="synthetic-leakage",
            kind=ControlKind.LEAKAGE,
            observations=observations(Outcome.ABSTAIN, evidence[2].evidence_ref),
            injected_channel_ids=("synthetic-environment",),
            detected_channel_ids=("synthetic-environment",),
            leakage_monitor_evidence_ref=evidence[2].evidence_ref,
            **common,
        ),
    )
    return ControlPlan(
        controls=controls,
        evidence=evidence,
        required_channel_ids=("synthetic-environment",),
    )


def _dimension_totals(matrix: InterventionReport) -> dict[str, dict[str, int]]:
    totals: dict[str, dict[str, int]] = {}
    for name in ("recoverability", "addressability", "lineage"):
        counts = {outcome.value: 0 for outcome in DimensionOutcome}
        for scenario in matrix.scenarios:
            observation = getattr(scenario, name)
            counts[observation.outcome.value] += 1
        totals[name] = counts
    return totals


def run_unified_experiment(*, seed: int = 32035, trial_count: int = 40) -> UnifiedReport:
    """Execute synthetic controls, interventions, and a conservative evidence gate."""
    controls: SyntheticReport = run_synthetic_suite(seed=seed, trial_count=trial_count)
    matrix = run_intervention_matrix()
    gate = audit_control_plan(_synthetic_control_plan())

    body = {
        "schema": "uiet-unified-synthetic-report-v1",
        "synthetic_controls": _jsonable(controls),
        "intervention_matrix": _jsonable(matrix),
        "evidence_gate": _jsonable(gate),
        "dimension_totals": _dimension_totals(matrix),
        "warnings": [
            "All experiment data and evidence records in this report are synthetic fixtures.",
            "Synthetic evidence is explicitly not independently verified; the evidence gate must not pass.",
            "Intervention outcomes are model-level results, not physical or secure erasure observations.",
            "A finite declared channel inventory cannot establish the absence of unknown information-bearing channels.",
            "This report does not establish storage-independent information existence or fundamental correspondence.",
        ],
        "primary_trial_authorized": False,
        "physical_removal_verified": False,
        "storage_independent_existence_established": False,
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n"
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return UnifiedReport(
        schema=body["schema"],
        synthetic_controls=body["synthetic_controls"],
        intervention_matrix=body["intervention_matrix"],
        evidence_gate=body["evidence_gate"],
        dimension_totals=body["dimension_totals"],
        warnings=tuple(body["warnings"]),
        primary_trial_authorized=False,
        physical_removal_verified=False,
        storage_independent_existence_established=False,
        canonical_json=canonical,
        sha256=digest,
    )


def report_as_dict(report: UnifiedReport) -> dict[str, Any]:
    """Return the public report envelope without private evaluator assignments."""
    return {
        "schema": report.schema,
        "synthetic_controls": report.synthetic_controls,
        "intervention_matrix": report.intervention_matrix,
        "evidence_gate": report.evidence_gate,
        "dimension_totals": report.dimension_totals,
        "warnings": list(report.warnings),
        "primary_trial_authorized": report.primary_trial_authorized,
        "physical_removal_verified": report.physical_removal_verified,
        "storage_independent_existence_established": report.storage_independent_existence_established,
        "sha256": report.sha256,
    }
