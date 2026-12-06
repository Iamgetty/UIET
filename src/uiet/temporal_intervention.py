"""STEP-058 temporal intervention and reappearance sequence evaluator.

This deterministic model evaluates supplied synthetic timelines. It does not
observe clocks, channels, replicas, caches, or external systems itself.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum

class TimelineEventKind(str, Enum):
    CHANNEL_INTERVENTION = "CHANNEL_INTERVENTION"
    OBSERVATION = "OBSERVATION"
    MECHANISM_ACTIVITY = "MECHANISM_ACTIVITY"

class TimelineIntervention(str, Enum):
    REMOVE = "REMOVE"
    VERIFY_ABSENCE = "VERIFY_ABSENCE"
    ISOLATE = "ISOLATE"
    RESET = "RESET"
    REINTRODUCE = "REINTRODUCE"

class ObservedAvailability(str, Enum):
    AVAILABLE = "AVAILABLE"
    UNAVAILABLE = "UNAVAILABLE"
    ABSTAIN = "ABSTAIN"

class KnownMechanism(str, Enum):
    DELAYED_REPLICATION = "DELAYED_REPLICATION"
    CACHE_REFILL = "CACHE_REFILL"
    ASYNCHRONOUS_RECOVERY = "ASYNCHRONOUS_RECOVERY"
    RETRY = "RETRY"

class TemporalClassification(str, Enum):
    INELIGIBLE = "INELIGIBLE"
    NO_REAPPEARANCE_OBSERVED = "NO_REAPPEARANCE_OBSERVED"
    REAPPEARANCE_WITH_CHANNEL_PATH = "REAPPEARANCE_WITH_CHANNEL_PATH"
    REAPPEARANCE_WITH_KNOWN_MECHANISM = "REAPPEARANCE_WITH_KNOWN_MECHANISM"
    REAPPEARANCE_UNEXPLAINED_WITHIN_DECLARED_MODEL = "REAPPEARANCE_UNEXPLAINED_WITHIN_DECLARED_MODEL"

@dataclass(frozen=True, slots=True)
class TimelineEvent:
    event_ref: str
    elapsed_ms: int
    kind: TimelineEventKind
    evidence_ref: str
    channel_ref: str | None = None
    intervention: TimelineIntervention | None = None
    resulting_status: str | None = None
    availability: ObservedAvailability | None = None
    mechanism: KnownMechanism | None = None

@dataclass(frozen=True, slots=True)
class TemporalSequence:
    sequence_ref: str
    declared_channel_refs: tuple[str, ...]
    events: tuple[TimelineEvent, ...]
    observation_window_end_ms: int
    inventory_complete_claimed: bool
    independent_reviewer_ref: str
    environment_ref: str

@dataclass(frozen=True, slots=True)
class TemporalAssessment:
    classification: TemporalClassification
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    ordered_event_refs: tuple[str, ...]
    unavailable_observation_refs: tuple[str, ...]
    available_observation_refs: tuple[str, ...]
    reappearance_observation_refs: tuple[str, ...]
    candidate_channel_paths: tuple[str, ...]
    known_mechanisms_observed: tuple[KnownMechanism, ...]
    elapsed_window_ms: int
    independent_continuity_established: bool = False


def assess_temporal_sequence(sequence: TemporalSequence) -> TemporalAssessment:
    blockers, warnings = [], []
    if not sequence.sequence_ref.strip(): blockers.append("Sequence reference is empty.")
    if not sequence.independent_reviewer_ref.strip(): blockers.append("Independent reviewer reference is missing.")
    if not sequence.environment_ref.strip(): blockers.append("Environment reference is missing.")
    if sequence.observation_window_end_ms < 0: blockers.append("Observation window end cannot be negative.")
    if not sequence.inventory_complete_claimed:
        warnings.append("Channel inventory is not claimed complete within the declared boundary.")
    refs = [x.strip() for x in sequence.declared_channel_refs]
    if len(refs) != len(set(refs)): blockers.append("Declared channel references are duplicated.")
    if any(not x for x in refs): blockers.append("A declared channel reference is empty.")
    declared = set(refs)
    event_refs, previous_time = set(), -1
    for event in sequence.events:
        if not event.event_ref.strip(): blockers.append("An event has an empty reference.")
        elif event.event_ref in event_refs: blockers.append(f"Duplicate event reference: {event.event_ref}.")
        event_refs.add(event.event_ref)
        if event.elapsed_ms < 0 or event.elapsed_ms > sequence.observation_window_end_ms:
            blockers.append(f"Event {event.event_ref} falls outside the declared observation window.")
        if event.elapsed_ms < previous_time:
            blockers.append("Events are not supplied in nondecreasing temporal order.")
        previous_time = event.elapsed_ms
        if not event.evidence_ref.strip(): blockers.append(f"Event {event.event_ref} lacks evidence.")
        if event.kind is TimelineEventKind.CHANNEL_INTERVENTION:
            if not event.channel_ref or event.channel_ref not in declared:
                blockers.append(f"Intervention {event.event_ref} references an undeclared channel.")
            if event.intervention is None or not event.resulting_status:
                blockers.append(f"Intervention {event.event_ref} lacks intervention or resulting status.")
            if event.availability is not None or event.mechanism is not None:
                blockers.append(f"Intervention {event.event_ref} contains fields for another event kind.")
        elif event.kind is TimelineEventKind.OBSERVATION:
            if event.availability is None:
                blockers.append(f"Observation {event.event_ref} lacks an availability result.")
            if event.channel_ref is not None or event.intervention is not None or event.mechanism is not None:
                blockers.append(f"Observation {event.event_ref} contains incompatible fields.")
        elif event.kind is TimelineEventKind.MECHANISM_ACTIVITY:
            if event.mechanism is None:
                blockers.append(f"Mechanism event {event.event_ref} lacks a mechanism.")
            if event.channel_ref is not None or event.intervention is not None or event.availability is not None:
                blockers.append(f"Mechanism event {event.event_ref} contains incompatible fields.")

    if not sequence.events: blockers.append("No timeline events were supplied.")
    observations = [x for x in sequence.events if x.kind is TimelineEventKind.OBSERVATION and x.availability is not None]
    unavailable = [x for x in observations if x.availability is ObservedAvailability.UNAVAILABLE]
    available = [x for x in observations if x.availability is ObservedAvailability.AVAILABLE]
    reappearances = []
    channel_paths, mechanisms = set(), set()
    interventions = [x for x in sequence.events if x.kind is TimelineEventKind.CHANNEL_INTERVENTION]
    mechanism_events = [x for x in sequence.events if x.kind is TimelineEventKind.MECHANISM_ACTIVITY]
    for prior in unavailable:
        later = [x for x in available if x.elapsed_ms > prior.elapsed_ms]
        for observation in later:
            if not reappearances or observation.event_ref not in reappearances:
                reappearances.append(observation.event_ref)
            for change in interventions:
                if prior.elapsed_ms < change.elapsed_ms <= observation.elapsed_ms:
                    if change.intervention is TimelineIntervention.REINTRODUCE:
                        channel_paths.add(f"{change.channel_ref}:REINTRODUCED")
                    elif change.intervention in (TimelineIntervention.REMOVE, TimelineIntervention.ISOLATE, TimelineIntervention.RESET):
                        channel_paths.add(f"{change.channel_ref}:{change.intervention.value}")
            for activity in mechanism_events:
                if prior.elapsed_ms < activity.elapsed_ms <= observation.elapsed_ms and activity.mechanism:
                    mechanisms.add(activity.mechanism)

    if blockers:
        classification = TemporalClassification.INELIGIBLE
    elif not reappearances:
        classification = TemporalClassification.NO_REAPPEARANCE_OBSERVED
    elif channel_paths:
        classification = TemporalClassification.REAPPEARANCE_WITH_CHANNEL_PATH
    elif mechanisms:
        classification = TemporalClassification.REAPPEARANCE_WITH_KNOWN_MECHANISM
    else:
        classification = TemporalClassification.REAPPEARANCE_UNEXPLAINED_WITHIN_DECLARED_MODEL

    warnings.extend([
        "An unexplained reappearance is not evidence of storage-independent existence; it may indicate an omitted channel, mechanism, measurement error, or stochastic effect.",
        "Timeline conclusions depend on supplied timestamps and evidence; this evaluator does not authenticate clocks or event provenance.",
        "A finite declared inventory cannot establish the absence of every possible channel.",
        "Temporal ordering and correlation do not by themselves establish causation.",
    ])
    if not sequence.inventory_complete_claimed:
        warnings.append("Interpret reappearance only as unexplained within an incomplete declared model.")
    return TemporalAssessment(
        classification, tuple(blockers), tuple(warnings),
        tuple(x.event_ref for x in sequence.events),
        tuple(x.event_ref for x in unavailable), tuple(x.event_ref for x in available),
        tuple(reappearances), tuple(sorted(channel_paths)),
        tuple(sorted(mechanisms, key=lambda x: x.value)),
        max(0, sequence.observation_window_end_ms), False,
    )
