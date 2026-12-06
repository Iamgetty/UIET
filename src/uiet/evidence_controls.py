"""STEP-032 independent evidence and control framework.

Declaration-level gate for positive, negative, and leakage controls. It does
not execute interventions, verify physical erasure, or certify an experiment.
"""
from dataclasses import dataclass
from enum import Enum

class ControlKind(str, Enum):
    POSITIVE = "POSITIVE"
    NEGATIVE = "NEGATIVE"
    LEAKAGE = "LEAKAGE"
class Dimension(str, Enum):
    RECOVERABILITY = "RECOVERABILITY"
    ADDRESSABILITY = "ADDRESSABILITY"
    LINEAGE = "LINEAGE"
class Outcome(str, Enum):
    ESTABLISHED_WITHIN_MODEL = "ESTABLISHED_WITHIN_MODEL"
    NOT_ESTABLISHED = "NOT_ESTABLISHED"
    ABSTAIN = "ABSTAIN"
class GateStatus(str, Enum):
    BLOCKED = "BLOCKED"
    INCOMPLETE = "INCOMPLETE"
    CONTROL_FAILURE = "CONTROL_FAILURE"
    ELIGIBLE_FOR_INDEPENDENT_REVIEW = "ELIGIBLE_FOR_INDEPENDENT_REVIEW"

@dataclass(frozen=True)
class DimensionObservation:
    dimension: Dimension
    expected: Outcome
    observed: Outcome
    evidence_ref: str | None

@dataclass(frozen=True)
class ControlRecord:
    control_id: str
    kind: ControlKind
    observations: tuple[DimensionObservation, ...]
    independent_reviewer: str | None
    operator_identity: str
    evaluator_identity: str
    preregistration_ref: str | None
    custody_ref: str | None
    injected_channel_ids: tuple[str, ...] = ()
    detected_channel_ids: tuple[str, ...] = ()
    leakage_monitor_evidence_ref: str | None = None

@dataclass(frozen=True)
class EvidenceRecord:
    evidence_id: str
    evidence_ref: str
    collected_by: str
    custody_ref: str
    independently_verified: bool

@dataclass(frozen=True)
class ControlPlan:
    controls: tuple[ControlRecord, ...]
    evidence: tuple[EvidenceRecord, ...]
    required_channel_ids: tuple[str, ...]

@dataclass(frozen=True)
class ControlResult:
    control_id: str
    kind: ControlKind
    passed: bool
    issues: tuple[str, ...]

@dataclass(frozen=True)
class ControlReport:
    status: GateStatus
    results: tuple[ControlResult, ...]
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    primary_trial_authorized: bool = False
    physical_removal_verified: bool = False
    storage_independent_existence_established: bool = False

def _validate_control(control, evidence_by_ref, required_channels):
    issues=[]
    if not control.control_id.strip(): issues.append("Control identifier is empty.")
    if not control.independent_reviewer: issues.append("Independent reviewer is missing.")
    elif control.independent_reviewer in {control.operator_identity, control.evaluator_identity}: issues.append("Reviewer is not independent of operator/evaluator.")
    if not control.operator_identity or not control.evaluator_identity: issues.append("Operator/evaluator identity is missing.")
    if not control.preregistration_ref: issues.append("Preregistration reference is missing.")
    if not control.custody_ref: issues.append("Control custody reference is missing.")
    dims=[x.dimension for x in control.observations]
    if len(dims)!=len(set(dims)): issues.append("Duplicate dimension observations.")
    if set(dims)!=set(Dimension): issues.append("All three outcome dimensions must be observed.")
    for observation in control.observations:
        if not observation.evidence_ref: issues.append(f"{observation.dimension.value}: evidence reference missing.")
        elif observation.evidence_ref not in evidence_by_ref: issues.append(f"{observation.dimension.value}: evidence reference is not in evidence register.")
        elif not evidence_by_ref[observation.evidence_ref].independently_verified: issues.append(f"{observation.dimension.value}: evidence is not independently verified.")
    if control.kind is ControlKind.POSITIVE:
        for observation in control.observations:
            if observation.expected is not Outcome.ESTABLISHED_WITHIN_MODEL: issues.append("Positive control must preregister expected establishment for every dimension.")
    elif control.kind is ControlKind.NEGATIVE:
        for observation in control.observations:
            if observation.expected is not Outcome.ABSTAIN: issues.append("Negative control must preregister abstention for every dimension.")
    elif control.kind is ControlKind.LEAKAGE:
        injected=set(control.injected_channel_ids); detected=set(control.detected_channel_ids)
        if not injected: issues.append("Leakage control has no injected canary channels.")
        if not required_channels.issubset(injected): issues.append("Leakage canaries do not cover every required channel.")
        if injected != detected: issues.append("Leakage monitor did not detect exactly the injected canary channels.")
        if not control.leakage_monitor_evidence_ref or control.leakage_monitor_evidence_ref not in evidence_by_ref: issues.append("Leakage-monitor evidence is missing from evidence register.")
        elif not evidence_by_ref[control.leakage_monitor_evidence_ref].independently_verified: issues.append("Leakage-monitor evidence is not independently verified.")
    return issues

def audit_control_plan(plan):
    blockers=[]; warnings=[]; results=[]
    ids=[c.control_id for c in plan.controls]
    if len(ids)!=len(set(ids)): blockers.append("Control identifiers must be unique.")
    if not plan.required_channel_ids: blockers.append("Required channel inventory is empty.")
    evidence_refs=[e.evidence_ref for e in plan.evidence]
    if len(evidence_refs)!=len(set(evidence_refs)): blockers.append("Evidence references must be unique.")
    for e in plan.evidence:
        if not e.evidence_id or not e.evidence_ref or not e.collected_by or not e.custody_ref: blockers.append("Evidence register contains an incomplete record.")
        if not e.independently_verified: warnings.append(f"Evidence {e.evidence_id} is not independently verified.")
    kinds={c.kind for c in plan.controls}
    for kind in ControlKind:
        if kind not in kinds: blockers.append(f"Required {kind.value} control is missing.")
    evidence_by_ref={e.evidence_ref:e for e in plan.evidence}
    for control in plan.controls:
        issues=_validate_control(control,evidence_by_ref,set(plan.required_channel_ids))
        mismatch=any(x.expected is not x.observed for x in control.observations)
        if mismatch: issues.append("Observed outcome differs from preregistered expectation.")
        passed=not issues
        results.append(ControlResult(control.control_id,control.kind,passed,tuple(issues)))
    if any(not r.passed for r in results): warnings.append("At least one control failed or is incomplete.")
    if blockers: status=GateStatus.BLOCKED
    elif any(not r.passed for r in results): status=GateStatus.CONTROL_FAILURE if any("differs from preregistered" in i or "did not detect exactly" in i for r in results for i in r.issues) else GateStatus.INCOMPLETE
    elif warnings: status=GateStatus.INCOMPLETE
    else: status=GateStatus.ELIGIBLE_FOR_INDEPENDENT_REVIEW
    warnings.extend(["Eligibility means only that this submitted control plan is internally complete; it is not authorization to run a primary trial.", "Evidence references and independence flags are declarations; this software cannot authenticate custody, reviewers, or the underlying observations.", "A finite channel inventory and canary campaign cannot prove absence of every unknown information-bearing channel."])
    return ControlReport(status,tuple(results),tuple(blockers),tuple(warnings),False,False,False)