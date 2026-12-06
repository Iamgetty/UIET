"""STEP-057 evidence-aware adversarial channel inventory and interventions."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum

class ChannelFamily(str, Enum):
    PROCESS_MEMORY="PROCESS_MEMORY"; FILESYSTEM="FILESYSTEM"; SWAP_HIBERNATION="SWAP_HIBERNATION"
    OS_RUNTIME="OS_RUNTIME"; APPLICATION_STATE="APPLICATION_STATE"; NETWORK="NETWORK"
    CREDENTIALS_CRYPTOGRAPHY="CREDENTIALS_CRYPTOGRAPHY"; EXTERNAL_SERVICES="EXTERNAL_SERVICES"
    HUMAN_OPERATOR="HUMAN_OPERATOR"; TIMING_NONDETERMINISM="TIMING_NONDETERMINISM"
    PHYSICAL_VIRTUAL_INFRASTRUCTURE="PHYSICAL_VIRTUAL_INFRASTRUCTURE"
    DYNAMIC_UNCLASSIFIED="DYNAMIC_UNCLASSIFIED"

class ChannelStatus(str, Enum):
    PRESENT="PRESENT"; REMOVED="REMOVED"; ISOLATED="ISOLATED"; NOT_TESTED="NOT_TESTED"
    UNKNOWN="UNKNOWN"; NOT_APPLICABLE="NOT_APPLICABLE"; REINTRODUCED="REINTRODUCED"

class InterventionKind(str, Enum):
    OBSERVE="OBSERVE"; REMOVE="REMOVE"; ISOLATE="ISOLATE"; RESET="RESET"
    REINTRODUCE="REINTRODUCE"; VERIFY_ABSENCE="VERIFY_ABSENCE"

class AuditClassification(str, Enum):
    INELIGIBLE="INELIGIBLE"; DECLARED_INVENTORY_INCOMPLETE="DECLARED_INVENTORY_INCOMPLETE"
    REVIEW_REQUIRED="REVIEW_REQUIRED"; ELIGIBLE_WITHIN_DECLARED_BOUNDARY="ELIGIBLE_WITHIN_DECLARED_BOUNDARY"

@dataclass(frozen=True, slots=True)
class ChannelRecord:
    channel_ref: str
    family: ChannelFamily
    description: str
    status: ChannelStatus
    boundary: str
    inventory_evidence_ref: str
    dependencies: tuple[str, ...] = ()

@dataclass(frozen=True, slots=True)
class ChannelIntervention:
    intervention_ref: str
    channel_ref: str
    kind: InterventionKind
    before_status: ChannelStatus
    after_status: ChannelStatus
    evidence_ref: str
    observed_effect: str

@dataclass(frozen=True, slots=True)
class ChannelAudit:
    audit_ref: str
    channels: tuple[ChannelRecord, ...]
    interventions: tuple[ChannelIntervention, ...]
    inventory_complete_claimed: bool
    independent_reviewer_ref: str
    test_environment_ref: str

@dataclass(frozen=True, slots=True)
class ChannelAuditAssessment:
    classification: AuditClassification
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    channel_count: int
    intervention_count: int
    family_coverage: tuple[ChannelFamily, ...]
    missing_families: tuple[ChannelFamily, ...]
    untested_channels: tuple[str, ...]
    unknown_channels: tuple[str, ...]
    removed_channels: tuple[str, ...]
    isolated_channels: tuple[str, ...]
    reintroduced_channels: tuple[str, ...]
    unresolved_dependencies: tuple[str, ...]
    dependency_cycles: tuple[tuple[str, ...], ...]
    exhaustive_absence_established: bool = False

def _dependency_cycles(records: dict[str, ChannelRecord]) -> tuple[tuple[str, ...], ...]:
    visiting, active, done, found = [], set(), set(), set()
    def visit(node):
        if node in done: return
        if node in active:
            cycle = visiting[visiting.index(node):]
            found.add(min(tuple(cycle[i:] + cycle[:i]) for i in range(len(cycle))))
            return
        active.add(node); visiting.append(node)
        for dep in records[node].dependencies:
            if dep in records: visit(dep)
        visiting.pop(); active.remove(node); done.add(node)
    for key in sorted(records): visit(key)
    return tuple(sorted(found))

def assess_channel_audit(audit: ChannelAudit) -> ChannelAuditAssessment:
    blockers, warnings = [], []
    if not audit.audit_ref.strip(): blockers.append("Audit reference is empty.")
    if not audit.independent_reviewer_ref.strip(): blockers.append("Independent reviewer reference is missing.")
    if not audit.test_environment_ref.strip(): blockers.append("Test environment reference is missing.")
    if not audit.channels: blockers.append("No channels were declared.")
    records = {}
    for channel in audit.channels:
        ref = channel.channel_ref.strip()
        if not ref: blockers.append("A channel has an empty reference."); continue
        if ref in records: blockers.append(f"Duplicate channel reference: {ref}."); continue
        records[ref] = channel
        if not channel.description.strip(): blockers.append(f"Channel {ref} has no description.")
        if not channel.boundary.strip(): blockers.append(f"Channel {ref} has no declared boundary.")
        if not channel.inventory_evidence_ref.strip(): blockers.append(f"Channel {ref} lacks inventory evidence.")
        if len(set(channel.dependencies)) != len(channel.dependencies):
            blockers.append(f"Channel {ref} repeats a dependency reference.")
    unresolved = []
    for ref, channel in records.items():
        for dep in channel.dependencies:
            if dep not in records:
                unresolved.append(f"{ref}->{dep}")
                blockers.append(f"Channel {ref} has undeclared dependency {dep}.")
    by_channel, intervention_refs = {}, set()
    for item in audit.interventions:
        iref = item.intervention_ref.strip()
        if not iref: blockers.append("An intervention has an empty reference.")
        elif iref in intervention_refs: blockers.append(f"Duplicate intervention reference: {iref}.")
        intervention_refs.add(iref)
        if item.channel_ref not in records:
            blockers.append(f"Intervention {iref or '<empty>'} targets undeclared channel {item.channel_ref}.")
            continue
        if not item.evidence_ref.strip(): blockers.append(f"Intervention {iref} lacks evidence.")
        if not item.observed_effect.strip(): blockers.append(f"Intervention {iref} lacks an observed-effect record.")
        by_channel.setdefault(item.channel_ref, []).append(item)
    untested, unknown, removed, isolated, reintroduced = [], [], [], [], []
    for ref, channel in records.items():
        history = by_channel.get(ref, [])
        status = channel.status
        if status is ChannelStatus.NOT_TESTED: untested.append(ref)
        if status is ChannelStatus.UNKNOWN or channel.family is ChannelFamily.DYNAMIC_UNCLASSIFIED: unknown.append(ref)
        if status is ChannelStatus.REMOVED:
            removed.append(ref)
            if not any(x.kind is InterventionKind.VERIFY_ABSENCE and x.after_status is ChannelStatus.REMOVED and x.evidence_ref.strip() for x in history):
                blockers.append(f"Channel {ref} is marked REMOVED without a verification-of-absence intervention.")
        if status is ChannelStatus.ISOLATED:
            isolated.append(ref)
            if not any(x.kind is InterventionKind.ISOLATE and x.after_status is ChannelStatus.ISOLATED for x in history):
                blockers.append(f"Channel {ref} is marked ISOLATED without an isolation intervention.")
        if status is ChannelStatus.REINTRODUCED:
            reintroduced.append(ref)
            if not any(x.kind is InterventionKind.REINTRODUCE and x.after_status is ChannelStatus.REINTRODUCED for x in history):
                blockers.append(f"Channel {ref} is REINTRODUCED without a reintroduction event.")
        if status is ChannelStatus.NOT_APPLICABLE and not any(x.kind is InterventionKind.OBSERVE for x in history):
            warnings.append(f"Channel {ref} is marked NOT_APPLICABLE without an observation record.")
        if history and history[-1].after_status is not status:
            blockers.append(f"Channel {ref} final status conflicts with its last intervention outcome.")
        for item in history:
            valid = {
                InterventionKind.OBSERVE: item.after_status is item.before_status,
                InterventionKind.REMOVE: item.after_status is ChannelStatus.REMOVED,
                InterventionKind.ISOLATE: item.after_status is ChannelStatus.ISOLATED,
                InterventionKind.RESET: item.after_status in (ChannelStatus.PRESENT, ChannelStatus.NOT_TESTED),
                InterventionKind.REINTRODUCE: item.after_status is ChannelStatus.REINTRODUCED,
                InterventionKind.VERIFY_ABSENCE: item.after_status is ChannelStatus.REMOVED,
            }[item.kind]
            if not valid: blockers.append(f"Intervention {item.intervention_ref} has an invalid status transition.")
    coverage = tuple(sorted({c.family for c in records.values()}, key=lambda x: x.value))
    missing = tuple(f for f in ChannelFamily if f not in coverage)
    cycles = _dependency_cycles(records)
    if cycles: warnings.append("Dependency cycles exist; dependency closure requires manual review.")
    if untested: warnings.append("Untested channels remain; they cannot be counted as absent.")
    if unknown: warnings.append("Unknown or dynamically unclassified channels remain unresolved.")
    if missing: warnings.append("One or more channel families are not represented in this finite inventory.")
    if not audit.inventory_complete_claimed: warnings.append("The inventory is not claimed complete within its stated boundary.")
    warnings.append("A finite declared inventory cannot prove that every possible information-bearing channel has been discovered.")
    warnings.append("REMOVED and ISOLATED apply only to the named channel, declared environment, time, and supplied evidence; isolation is not destruction.")
    warnings.append("This evaluator checks supplied records only; it performs no physical inspection, erasure, network isolation, or independent evidence authentication.")
    if blockers: classification = AuditClassification.INELIGIBLE
    elif unknown or untested or not audit.inventory_complete_claimed: classification = AuditClassification.DECLARED_INVENTORY_INCOMPLETE
    elif missing or cycles: classification = AuditClassification.REVIEW_REQUIRED
    else: classification = AuditClassification.ELIGIBLE_WITHIN_DECLARED_BOUNDARY
    return ChannelAuditAssessment(
        classification, tuple(blockers), tuple(warnings), len(records), len(audit.interventions),
        coverage, missing, tuple(sorted(untested)), tuple(sorted(unknown)), tuple(sorted(removed)),
        tuple(sorted(isolated)), tuple(sorted(reintroduced)), tuple(sorted(unresolved)), cycles, False)
