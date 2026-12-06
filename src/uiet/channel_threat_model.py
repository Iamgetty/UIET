"""STEP-029 declaration-level information-channel threat model."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum

class ChannelKind(str, Enum):
    BINARY_TRANSFORMATION="BINARY_TRANSFORMATION"
    PROCESS_STATE="PROCESS_STATE"
    TIMING_SEQUENCE="TIMING_SEQUENCE"
    ENVIRONMENTAL_INTERACTION="ENVIRONMENTAL_INTERACTION"
    CAUSAL_RELATIONSHIP="CAUSAL_RELATIONSHIP"
    DISTRIBUTED_FRAGMENT="DISTRIBUTED_FRAGMENT"
    IDENTITY_CORRESPONDENCE="IDENTITY_CORRESPONDENCE"
    UNKNOWN="UNKNOWN"
    OTHER="OTHER"

class TrustBoundary(str, Enum):
    SUT="SUT"; EVALUATOR="EVALUATOR"; OPERATOR="OPERATOR"; HOST="HOST"
    NETWORK="NETWORK"; ENVIRONMENT="ENVIRONMENT"; THIRD_PARTY="THIRD_PARTY"

class RemovalClaim(str, Enum):
    PRESENT="PRESENT"; CLAIMED_REMOVED="CLAIMED_REMOVED"; VERIFIED_REMOVED="VERIFIED_REMOVED"

class ThreatStatus(str, Enum):
    NOT_READY="NOT_READY"; BLOCKED="BLOCKED"; INCOMPLETE="INCOMPLETE"; REVIEW_REQUIRED="REVIEW_REQUIRED"

@dataclass(frozen=True)
class InformationChannel:
    channel_id: str
    kind: ChannelKind
    boundary: TrustBoundary
    description: str
    can_carry_assignment_information: bool
    persistence_or_transformation: str
    dependencies: tuple[str, ...] = ()
    inventory_evidence: str | None = None
    independence_tested: bool = False
    independence_evidence: str | None = None
    removal_claim: RemovalClaim = RemovalClaim.PRESENT
    removal_evidence: str | None = None

@dataclass(frozen=True)
class ThreatModel:
    boundary_description: str
    channels: tuple[InformationChannel, ...]
    prior_readout_eligible: bool
    independent_review_complete: bool = False
    unknown_channel_risk_acknowledged: bool = False

@dataclass(frozen=True)
class ThreatReport:
    status: ThreatStatus
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    inventoried_channel_count: int
    assignment_capable_channel_count: int
    claimed_removed_count: int
    verified_removed_count: int
    unresolved_dependency_count: int
    unknown_channel_risk: bool = True

def audit_threat_model(model: ThreatModel) -> ThreatReport:
    blockers=[]; warnings=[]; seen=set()
    ids={c.channel_id.strip() for c in model.channels if c.channel_id.strip()}
    if not model.channels: blockers.append("No information-channel inventory was supplied.")
    if not model.boundary_description.strip(): blockers.append("The system and trust-boundary scope is not described.")
    if not model.prior_readout_eligible: blockers.append("STEP-028 readout audit is not eligible for independent review.")
    claimed=verified=assignment=unresolved=0
    for c in model.channels:
        cid=c.channel_id.strip()
        if not cid: blockers.append("A channel has an empty identifier.")
        elif cid in seen: blockers.append(f"Duplicate channel identifier: {cid}.")
        seen.add(cid)
        if not c.description.strip(): blockers.append(f"Channel {cid or '<empty>'} has no description.")
        if not c.persistence_or_transformation.strip(): blockers.append(f"Channel {cid or '<empty>'} has no persistence/transformation account.")
        if not c.inventory_evidence: blockers.append(f"Channel {cid or '<empty>'} has no inventory evidence reference.")
        if c.kind in (ChannelKind.UNKNOWN,ChannelKind.OTHER):
            warnings.append(f"Channel {cid or '<empty>'} is unresolved and requires independent classification.")
        missing=[dep for dep in c.dependencies if dep not in ids]
        if missing:
            unresolved+=len(missing)
            blockers.append(f"Channel {cid or '<empty>'} has undeclared dependencies: {', '.join(missing)}.")
        if c.can_carry_assignment_information:
            assignment+=1
            if not c.independence_tested: blockers.append(f"Potential assignment channel {cid} has not been independently tested.")
            if not c.independence_evidence: blockers.append(f"Potential assignment channel {cid} lacks independence evidence.")
        if c.removal_claim is RemovalClaim.CLAIMED_REMOVED:
            claimed+=1
            if not c.removal_evidence: blockers.append(f"Channel {cid} is claimed removed without verification evidence.")
            else: blockers.append(f"Channel {cid} has a removal claim but is not marked independently verified.")
        elif c.removal_claim is RemovalClaim.VERIFIED_REMOVED:
            verified+=1
            if not c.removal_evidence: blockers.append(f"Channel {cid} is marked verified removed without evidence.")
            warnings.append(f"Removal of {cid} is a supplied review claim; this validator cannot verify it.")
    warnings.append("Residual unknown-channel risk remains: a finite declaration cannot prove inventory completeness.")
    if not model.unknown_channel_risk_acknowledged: warnings.append("Unknown-channel residual risk has not been explicitly acknowledged.")
    if not model.independent_review_complete: warnings.append("Independent review of the real architecture and evidence is outstanding.")
    if not model.channels: status=ThreatStatus.NOT_READY
    elif blockers: status=ThreatStatus.BLOCKED
    elif any(c.kind in (ChannelKind.UNKNOWN,ChannelKind.OTHER) for c in model.channels): status=ThreatStatus.INCOMPLETE
    else: status=ThreatStatus.REVIEW_REQUIRED
    return ThreatReport(status,tuple(blockers),tuple(warnings),len(model.channels),assignment,claimed,verified,unresolved,True)
