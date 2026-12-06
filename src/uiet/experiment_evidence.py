"""STEP-061 dependency-aware, leakage-resistant experimental evidence records.

This is an audit model, not a secure custody service. It validates declared
records and relationships; it cannot authenticate actors, clocks, physical
isolation, payload bytes, or the truth of supplied provenance.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import re
from typing import Iterable


_DIGEST = re.compile(r"^[0-9a-f]{64}$")


class EvidenceRole(str, Enum):
    ASSIGNMENT_CONTROLLER = "ASSIGNMENT_CONTROLLER"
    KEY_CUSTODIAN = "KEY_CUSTODIAN"
    SUT_OPERATOR = "SUT_OPERATOR"
    EVALUATOR = "EVALUATOR"
    INDEPENDENT_REVIEWER = "INDEPENDENT_REVIEWER"


class ArtifactKind(str, Enum):
    RAW_OUTPUT = "RAW_OUTPUT"
    REQUEST_TRANSCRIPT = "REQUEST_TRANSCRIPT"
    ENVIRONMENT_MANIFEST = "ENVIRONMENT_MANIFEST"
    LEAKAGE_AUDIT = "LEAKAGE_AUDIT"
    PROTOCOL_DEVIATION = "PROTOCOL_DEVIATION"
    OTHER = "OTHER"


class CustodyEventKind(str, Enum):
    CREATE = "CREATE"
    HASH = "HASH"
    TRANSFER = "TRANSFER"
    SEAL = "SEAL"
    VERIFY = "VERIFY"
    KEY_REVEAL = "KEY_REVEAL"
    EXTERNAL_ANCHOR = "EXTERNAL_ANCHOR"


class EvidenceClassification(str, Enum):
    INELIGIBLE = "INELIGIBLE"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    ELIGIBLE_WITHIN_DECLARED_BOUNDARY = "ELIGIBLE_WITHIN_DECLARED_BOUNDARY"


@dataclass(frozen=True, slots=True)
class EvidenceArtifact:
    artifact_ref: str
    trial_ref: str
    kind: ArtifactKind
    sha256: str
    created_sequence: int
    created_at_utc: str
    producer_role: EvidenceRole
    evidence_refs: tuple[str, ...] = ()
    declared_sealed: bool = False


@dataclass(frozen=True, slots=True)
class TrialEvidenceRecord:
    trial_ref: str
    identity_token_ref: str
    query_ref: str
    assignment_commitment_ref: str
    response: str
    output_artifact_ref: str
    output_sha256: str
    recorded_at_utc: str
    provenance_refs: tuple[str, ...] = ()
    deviations: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class CustodyEvent:
    event_ref: str
    artifact_ref: str
    sequence: int
    actor_ref: str
    actor_role: EvidenceRole
    kind: CustodyEventKind
    occurred_at_utc: str
    clock_source_ref: str
    predecessor_event_ref: str = ""
    evidence_ref: str = ""
    sha256: str = ""


@dataclass(frozen=True, slots=True)
class DependencyRecord:
    dependency_ref: str
    description: str
    dependencies: tuple[str, ...] = ()
    evidence_refs: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ExperimentEvidenceBundle:
    bundle_ref: str
    trials: tuple[TrialEvidenceRecord, ...]
    artifacts: tuple[EvidenceArtifact, ...]
    custody_events: tuple[CustodyEvent, ...]
    dependencies: tuple[DependencyRecord, ...]
    role_assignments: tuple[tuple[EvidenceRole, str], ...]
    assignment_key_custodian_ref: str
    key_reveal_at_utc: str
    protocol_ref: str
    frozen_analysis_ref: str
    randomization_protocol_ref: str
    independent_reviewer_ref: str
    leakage_audit_ref: str
    clock_source_refs: tuple[str, ...]
    channel_inventory_complete_claimed: bool
    external_anchor_refs: tuple[str, ...] = ()
    external_evidence_refs: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class TrialEvidenceAudit:
    trial_ref: str
    eligible_within_declared_boundary: bool
    issues: tuple[str, ...]
    warnings: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class EvidenceAssessment:
    classification: EvidenceClassification
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    trial_audits: tuple[TrialEvidenceAudit, ...]
    duplicate_identity_tokens: tuple[str, ...]
    duplicate_queries: tuple[str, ...]
    unresolved_dependencies: tuple[str, ...]
    dependency_cycles: tuple[tuple[str, ...], ...]
    sealed_before_key_reveal: bool
    externally_anchored_claim_supported: bool
    scientific_truth_established: bool = False
    primary_trial_authorized: bool = False


def _utc(value: str) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            return None
        return parsed
    except (TypeError, ValueError):
        return None


def _duplicates(values: Iterable[str]) -> tuple[str, ...]:
    seen: set[str] = set()
    repeated: set[str] = set()
    for value in values:
        if value in seen:
            repeated.add(value)
        seen.add(value)
    return tuple(sorted(repeated))


def _dependency_audit(records: tuple[DependencyRecord, ...]) -> tuple[tuple[str, ...], tuple[tuple[str, ...], ...]]:
    by_ref = {item.dependency_ref: item for item in records}
    unresolved: set[str] = set()
    graph: dict[str, tuple[str, ...]] = {}
    for item in records:
        if not item.dependency_ref:
            unresolved.add("<empty dependency reference>")
        graph[item.dependency_ref] = item.dependencies
        for ref in item.dependencies:
            if ref not in by_ref:
                unresolved.add(ref)
    visiting: list[str] = []
    visited: set[str] = set()
    cycles: set[tuple[str, ...]] = set()

    def visit(node: str) -> None:
        if node in visiting:
            cycle = visiting[visiting.index(node):] + [node]
            cycles.add(tuple(cycle))
            return
        if node in visited or node not in graph:
            return
        visiting.append(node)
        for child in graph[node]:
            visit(child)
        visiting.pop()
        visited.add(node)

    for node in graph:
        visit(node)
    return tuple(sorted(unresolved)), tuple(sorted(cycles))


def assess_experiment_evidence(bundle: ExperimentEvidenceBundle) -> EvidenceAssessment:
    """Audit supplied records; caller assertions are never treated as authentication."""
    blockers: list[str] = []
    warnings: list[str] = []
    trial_issues: dict[str, list[str]] = {t.trial_ref: [] for t in bundle.trials}
    trial_warnings: dict[str, list[str]] = {t.trial_ref: [] for t in bundle.trials}

    def block(message: str, trial_ref: str = "") -> None:
        blockers.append(message)
        if trial_ref in trial_issues:
            trial_issues[trial_ref].append(message)

    def warn(message: str, trial_ref: str = "") -> None:
        warnings.append(message)
        if trial_ref in trial_warnings:
            trial_warnings[trial_ref].append(message)

    trial_refs = [t.trial_ref for t in bundle.trials]
    artifact_refs = [a.artifact_ref for a in bundle.artifacts]
    event_refs = [e.event_ref for e in bundle.custody_events]
    dependency_refs = [d.dependency_ref for d in bundle.dependencies]
    for label, values in (("trial", trial_refs), ("artifact", artifact_refs),
                          ("custody event", event_refs), ("dependency", dependency_refs)):
        if not values:
            block(f"No {label} records supplied.")
        for duplicate in _duplicates(values):
            block(f"Duplicate {label} reference: {duplicate}")

    artifacts = {a.artifact_ref: a for a in bundle.artifacts}
    events_by_artifact: dict[str, list[CustodyEvent]] = {}
    for event in bundle.custody_events:
        events_by_artifact.setdefault(event.artifact_ref, []).append(event)
    artifact_ids = set(artifacts)
    event_ids = set(event_refs)
    external_refs = set(bundle.external_anchor_refs) | set(bundle.external_evidence_refs)
    key_reveal = _utc(bundle.key_reveal_at_utc)
    if key_reveal is None:
        block("Key-reveal timestamp is missing, invalid, or lacks an explicit timezone.")

    # Role separation: an actor identity may occupy only one privileged role.
    role_map: dict[str, set[EvidenceRole]] = {}
    for role, actor in bundle.role_assignments:
        if not actor:
            block(f"Empty actor identity assigned to role {role.value}.")
            continue
        role_map.setdefault(actor, set()).add(role)
    for actor, roles in role_map.items():
        if len(roles) > 1:
            block(f"Privileged role conflict for actor {actor}: {','.join(sorted(r.value for r in roles))}.")
    for role in EvidenceRole:
        actors = [actor for assigned_role, actor in bundle.role_assignments if assigned_role == role]
        if len(actors) != 1:
            block(f"Exactly one declared actor is required for role {role.value}.")
    if not bundle.assignment_key_custodian_ref:
        block("Assignment-key custodian is not identified.")
    elif bundle.assignment_key_custodian_ref in {
        actor for role, actor in bundle.role_assignments if role != EvidenceRole.KEY_CUSTODIAN
    }:
        block("Assignment-key custodian overlaps another privileged role.")
    if not bundle.independent_reviewer_ref:
        block("Independent reviewer reference is missing.")
    if not bundle.protocol_ref or not bundle.frozen_analysis_ref or not bundle.randomization_protocol_ref:
        block("Protocol, frozen analysis, and randomization references are all required.")
    if not bundle.leakage_audit_ref:
        block("Leakage-audit evidence reference is missing.")
    if not bundle.channel_inventory_complete_claimed:
        block("Declared channel/dependency inventory is incomplete.")

    unresolved, cycles = _dependency_audit(bundle.dependencies)
    if unresolved:
        block("Unresolved dependency references: " + ", ".join(unresolved))
    if cycles:
        block("Dependency graph contains cycles.")
    for item in bundle.dependencies:
        for ref in item.evidence_refs:
            if ref not in artifact_ids and ref not in external_refs:
                block(f"Dependency {item.dependency_ref} has unresolved evidence reference {ref}.")

    # Custody events are checked per artifact and must form a single predecessor chain.
    for artifact in bundle.artifacts:
        if not _DIGEST.fullmatch(artifact.sha256):
            block(f"Artifact {artifact.artifact_ref} has an invalid SHA-256 digest.", artifact.trial_ref)
        if artifact.created_sequence < 1:
            block(f"Artifact {artifact.artifact_ref} has a non-positive creation sequence.", artifact.trial_ref)
        created = _utc(artifact.created_at_utc)
        if created is None:
            block(f"Artifact {artifact.artifact_ref} has an invalid or timezone-free creation timestamp.", artifact.trial_ref)
        if artifact.trial_ref not in set(trial_refs):
            block(f"Orphan artifact {artifact.artifact_ref} references unknown trial {artifact.trial_ref}.")
        for ref in artifact.evidence_refs:
            if ref not in artifact_ids and ref not in external_refs:
                block(f"Artifact {artifact.artifact_ref} has unresolved evidence reference {ref}.")
        evs = sorted(events_by_artifact.get(artifact.artifact_ref, []), key=lambda e: e.sequence)
        if not evs:
            block(f"Artifact {artifact.artifact_ref} has no custody events.", artifact.trial_ref)
            continue
        if [e.sequence for e in evs] != list(range(1, len(evs) + 1)):
            block(f"Artifact {artifact.artifact_ref} custody sequence is not contiguous.", artifact.trial_ref)
        previous = ""
        kinds: list[CustodyEventKind] = []
        prior_time: datetime | None = None
        for event in evs:
            if event.event_ref not in event_ids:
                block(f"Unknown custody event reference {event.event_ref}.", artifact.trial_ref)
            if event.predecessor_event_ref != previous:
                block(f"Broken custody predecessor chain at {event.event_ref}.", artifact.trial_ref)
            previous = event.event_ref
            kinds.append(event.kind)
            timestamp = _utc(event.occurred_at_utc)
            if timestamp is None:
                block(f"Custody event {event.event_ref} has an invalid or timezone-free timestamp.", artifact.trial_ref)
            elif prior_time is not None and timestamp < prior_time:
                block(f"Custody timestamps move backwards for artifact {artifact.artifact_ref}.", artifact.trial_ref)
            prior_time = timestamp or prior_time
            if event.clock_source_ref not in bundle.clock_source_refs:
                block(f"Custody event {event.event_ref} uses an undeclared clock source.", artifact.trial_ref)
            if event.kind == CustodyEventKind.HASH and event.sha256 != artifact.sha256:
                block(f"Custody hash does not match artifact digest for {artifact.artifact_ref}.", artifact.trial_ref)
            if event.kind == CustodyEventKind.EXTERNAL_ANCHOR and event.evidence_ref not in external_refs:
                block(f"External anchor event {event.event_ref} lacks a declared external anchor reference.", artifact.trial_ref)
        if kinds[0] != CustodyEventKind.CREATE:
            block(f"Artifact {artifact.artifact_ref} custody chain does not begin with CREATE.", artifact.trial_ref)
        if CustodyEventKind.HASH not in kinds or CustodyEventKind.SEAL not in kinds:
            block(f"Artifact {artifact.artifact_ref} lacks HASH or SEAL custody event.", artifact.trial_ref)
        if not artifact.declared_sealed:
            block(f"Artifact {artifact.artifact_ref} is not declared sealed.", artifact.trial_ref)
        if CustodyEventKind.KEY_REVEAL in kinds:
            block(f"Artifact {artifact.artifact_ref} custody chain includes a key-reveal event.", artifact.trial_ref)
        if key_reveal is not None and prior_time is not None and prior_time >= key_reveal:
            block(f"Artifact {artifact.artifact_ref} has custody activity at or after key reveal.", artifact.trial_ref)

    # All event references must resolve, and event actors must match declared role identities.
    declared_role_actor = {role: actor for role, actor in bundle.role_assignments}
    declared_roles = set(declared_role_actor)
    for artifact in bundle.artifacts:
        if artifact.producer_role not in declared_roles:
            block(f"Artifact {artifact.artifact_ref} producer role is not declared.", artifact.trial_ref)
    for event in bundle.custody_events:
        if event.artifact_ref not in artifact_ids:
            block(f"Custody event {event.event_ref} references missing artifact {event.artifact_ref}.")
        if event.evidence_ref and event.evidence_ref not in artifact_ids and event.evidence_ref not in external_refs:
            block(f"Custody event {event.event_ref} has unresolved evidence reference.")
        if event.actor_ref != declared_role_actor.get(event.actor_role):
            block(f"Custody event {event.event_ref} actor does not match declared role assignment.")
    for event in bundle.custody_events:
        if event.predecessor_event_ref and event.predecessor_event_ref not in event_ids:
            block(f"Custody event {event.event_ref} has an unresolved predecessor.")

    seen_tokens: dict[str, str] = {}
    seen_queries: dict[str, str] = {}
    for trial in bundle.trials:
        if not trial.trial_ref or not trial.identity_token_ref or not trial.query_ref:
            block("Trial, identity-token, and query references must be non-empty.", trial.trial_ref)
        if trial.identity_token_ref in seen_tokens:
            block(f"Identity token reused by trials {seen_tokens[trial.identity_token_ref]} and {trial.trial_ref}.", trial.trial_ref)
        else:
            seen_tokens[trial.identity_token_ref] = trial.trial_ref
        if trial.query_ref in seen_queries:
            block(f"Query reused by trials {seen_queries[trial.query_ref]} and {trial.trial_ref}.", trial.trial_ref)
        else:
            seen_queries[trial.query_ref] = trial.trial_ref
        if not trial.assignment_commitment_ref:
            block("Opaque assignment commitment reference is missing.", trial.trial_ref)
        if trial.response not in {"BLUE", "RED", "ABSTAIN"}:
            block("Response must be BLUE, RED, or ABSTAIN.", trial.trial_ref)
        if not trial.output_artifact_ref or trial.output_artifact_ref not in artifacts:
            block("Raw output artifact is missing or unresolved.", trial.trial_ref)
        else:
            artifact = artifacts[trial.output_artifact_ref]
            if artifact.trial_ref != trial.trial_ref or artifact.kind != ArtifactKind.RAW_OUTPUT:
                block("Output artifact is not a RAW_OUTPUT artifact for this trial.", trial.trial_ref)
            if trial.output_sha256 != artifact.sha256:
                block("Trial output digest differs from its artifact digest.", trial.trial_ref)
        recorded = _utc(trial.recorded_at_utc)
        if recorded is None:
            block("Trial record timestamp is invalid or lacks an explicit timezone.", trial.trial_ref)
        elif trial.output_artifact_ref in artifacts:
            artifact_time = _utc(artifacts[trial.output_artifact_ref].created_at_utc)
            if artifact_time is not None and artifact_time > recorded:
                block("Output artifact was created after its trial record.", trial.trial_ref)
        if recorded is not None and key_reveal is not None and recorded >= key_reveal:
            block("Trial record was recorded at or after key reveal.", trial.trial_ref)
        for ref in trial.provenance_refs:
            if ref not in artifact_ids and ref not in external_refs:
                block(f"Trial provenance reference {ref} is unresolved.", trial.trial_ref)
        if trial.deviations:
            warn("Protocol deviations recorded: " + ", ".join(trial.deviations), trial.trial_ref)
        if trial.response == "ABSTAIN":
            warn("ABSTAIN is retained as a distinct response and is incorrect in the preregistered primary scoring.", trial.trial_ref)

    if not bundle.clock_source_refs:
        block("No clock source is declared.")
    if not bundle.external_anchor_refs:
        warn("No external anchor is declared; local hash chains can be rewritten or truncated by an actor controlling the full record.")
    if bundle.external_anchor_refs:
        warn("External anchor references are declarations only; their authenticity and independent custody are not verified.")
    warn("SHA-256 commits to bytes only; this model has no payload bytes and does not authenticate authorship, trusted time, secrecy, or truth.")
    warn("Role separation, blinding, clock quality, channel completeness, and external custody are supplied claims, not independently authenticated facts.")
    warn("The dependency inventory is finite; unobserved channels may remain.")
    warn("No evidence assessment authorizes or executes the primary experiment.")

    trial_audits = tuple(
        TrialEvidenceAudit(ref, not trial_issues[ref], tuple(trial_issues[ref]), tuple(trial_warnings[ref]))
        for ref in trial_refs
    )
    sealed = bool(bundle.artifacts) and key_reveal is not None and all(
        any(
            event.kind == CustodyEventKind.SEAL
            and _utc(event.occurred_at_utc) is not None
            and _utc(event.occurred_at_utc) < key_reveal
            for event in events_by_artifact.get(artifact.artifact_ref, [])
        )
        for artifact in bundle.artifacts
    )
    anchored = bool(bundle.external_anchor_refs) and any(
        e.kind == CustodyEventKind.EXTERNAL_ANCHOR and e.evidence_ref in external_refs
        for e in bundle.custody_events
    )
    classification = (
        EvidenceClassification.INELIGIBLE if blockers
        else EvidenceClassification.ELIGIBLE_WITHIN_DECLARED_BOUNDARY
    )
    return EvidenceAssessment(
        classification=classification,
        blockers=tuple(dict.fromkeys(blockers)),
        warnings=tuple(dict.fromkeys(warnings)),
        trial_audits=trial_audits,
        duplicate_identity_tokens=_duplicates(t.identity_token_ref for t in bundle.trials),
        duplicate_queries=_duplicates(t.query_ref for t in bundle.trials),
        unresolved_dependencies=unresolved,
        dependency_cycles=cycles,
        sealed_before_key_reveal=sealed and key_reveal is not None,
        externally_anchored_claim_supported=anchored,
    )
