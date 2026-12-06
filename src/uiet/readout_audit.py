"""STEP-028: non-circular readout and information-channel audit."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum

class ChannelKind(str, Enum):
    SUT_STATE="SUT_STATE"; SOFTWARE="SOFTWARE"; NETWORK="NETWORK"
    PHYSICAL_ENVIRONMENT="PHYSICAL_ENVIRONMENT"; HUMAN_OPERATOR="HUMAN_OPERATOR"
    EVALUATOR="EVALUATOR"; RANDOMIZATION="RANDOMIZATION"; OTHER="OTHER"

class ReadoutStatus(str, Enum):
    NOT_TESTABLE="NOT_TESTABLE"; AUDIT_INCOMPLETE="AUDIT_INCOMPLETE"
    ELIGIBLE_FOR_INDEPENDENT_REVIEW="ELIGIBLE_FOR_INDEPENDENT_REVIEW"

@dataclass(frozen=True)
class ChannelAudit:
    channel_id: str
    kind: ChannelKind
    inventoried: bool
    can_carry_assignment_information: bool
    independence_tested: bool=False
    evidence_reference: str|None=None
    evaluator_only: bool=False

@dataclass(frozen=True)
class ReadoutSpecification:
    query_fields: tuple[str,...]
    allowed_outputs: tuple[str,...]
    criterion_pre_registered: bool
    mechanism_description: str
    uses_assignment_key: bool=False
    uses_expected_value: bool=False
    uses_external_lookup: bool=False
    evaluator_key_separated: bool=False
    assignment_randomized_independently: bool=False

@dataclass(frozen=True)
class AuditReport:
    status: ReadoutStatus
    blockers: tuple[str,...]
    warnings: tuple[str,...]
    audited_channel_count: int
    eligible_channel_count: int

def audit_readout(specification: ReadoutSpecification, channels: tuple[ChannelAudit,...]) -> AuditReport:
    blockers=[]; warnings=[]; seen=set()
    if specification.query_fields != ("identity_token",):
        blockers.append("SUT query must contain only the opaque identity_token.")
    if len(specification.allowed_outputs)<2 or len(set(specification.allowed_outputs))!=len(specification.allowed_outputs):
        blockers.append("At least two unique output labels are required.")
    if not specification.criterion_pre_registered: blockers.append("Output criterion is not preregistered.")
    if not specification.mechanism_description.strip(): blockers.append("Readout mechanism is not described.")
    if specification.uses_assignment_key: blockers.append("SUT readout uses the evaluator's assignment key.")
    if specification.uses_expected_value: blockers.append("SUT readout is supplied the expected value.")
    if specification.uses_external_lookup: blockers.append("External lookup is enabled but not independently audited.")
    if not specification.evaluator_key_separated: blockers.append("Evaluator assignment key is not independently separated.")
    if not specification.assignment_randomized_independently: blockers.append("Assignments are not declared independently randomized.")
    for c in channels:
        if not c.channel_id.strip(): blockers.append("A channel has an empty identifier.")
        elif c.channel_id in seen: blockers.append(f"Duplicate channel identifier: {c.channel_id}.")
        seen.add(c.channel_id)
        if not c.inventoried: blockers.append(f"Channel {c.channel_id} is not inventoried.")
        if c.evaluator_only and c.kind is not ChannelKind.EVALUATOR:
            blockers.append(f"Channel {c.channel_id} has inconsistent evaluator-only classification.")
        if c.can_carry_assignment_information:
            if not c.independence_tested: blockers.append(f"Potential assignment channel {c.channel_id} lacks an independence test.")
            if not c.evidence_reference: blockers.append(f"Potential assignment channel {c.channel_id} lacks an evidence reference.")
        if c.kind is ChannelKind.OTHER:
            warnings.append(f"Channel {c.channel_id} requires independent classification review.")
    if not channels: blockers.append("No information-channel inventory was supplied.")
    if blockers: status=ReadoutStatus.NOT_TESTABLE
    elif warnings: status=ReadoutStatus.AUDIT_INCOMPLETE
    else:
        status=ReadoutStatus.ELIGIBLE_FOR_INDEPENDENT_REVIEW
        warnings.append("Procedural eligibility only; inventory completeness and physical independence require independent verification.")
    eligible=sum(1 for c in channels if c.inventoried and (not c.can_carry_assignment_information or (c.independence_tested and bool(c.evidence_reference))))
    return AuditReport(status,tuple(blockers),tuple(warnings),len(channels),eligible)
