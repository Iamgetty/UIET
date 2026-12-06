"""STEP-046 multi-peer evidence collection and fork visibility."""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass
from enum import Enum
from typing import Mapping
from .revocation_gossip import HistoryValidation, PeerHistoryEnvelope, RevocationHistory, validate_history
from .witness_lifecycle import HMACKey, revocation_digest

def _canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\\n").encode("utf-8")

def _history_evidence_digest(history: RevocationHistory) -> str:
    statements = [{"statement_digest": revocation_digest(s),
        "signatures": [{"key_id": x.key_id, "signature_hex": x.signature_hex} for x in s.signatures]}
        for s in history.statements]
    return hashlib.sha256(_canonical({"authority_id": history.authority_id, "statements": statements})).hexdigest()

class ObservationStatus(str, Enum):
    OBSERVED_VALID = "OBSERVED_VALID"
    OBSERVED_INVALID = "OBSERVED_INVALID"

class PeerVisibility(str, Enum):
    CONSISTENT_OBSERVATIONS = "CONSISTENT_OBSERVATIONS"
    CONFLICTING_OBSERVATIONS = "CONFLICTING_OBSERVATIONS"

@dataclass(frozen=True, slots=True)
class PeerObservation:
    peer_id: str
    envelope: PeerHistoryEnvelope
    peer_declared_at: str | None = None
    locally_observed_at: str | None = None
    declared_admin_domain: str | None = None

@dataclass(frozen=True, slots=True)
class ObservationEvent:
    sequence: int
    observation_id: str
    observation: PeerObservation
    status: ObservationStatus
    history_digest: str
    previous_sha256: str
    event_sha256: str

@dataclass(frozen=True, slots=True)
class ObservationRegistry:
    events: tuple[ObservationEvent, ...] = ()
    @property
    def head_sha256(self) -> str:
        return self.events[-1].event_sha256 if self.events else "0" * 64

@dataclass(frozen=True, slots=True)
class RegistryVerification:
    valid: bool
    event_count: int
    head_sha256: str
    issues: tuple[str, ...]

@dataclass(frozen=True, slots=True)
class BranchGroup:
    authority_id: str
    history_digest: str
    peer_ids: tuple[str, ...]
    observation_count: int

@dataclass(frozen=True, slots=True)
class PeerAssessment:
    peer_id: str
    visibility: PeerVisibility
    observed_history_digests: tuple[str, ...]

@dataclass(frozen=True, slots=True)
class MultiPeerAssessment:
    branch_groups: tuple[BranchGroup, ...]
    peer_assessments: tuple[PeerAssessment, ...]
    invalid_observation_ids: tuple[str, ...]
    unknown_peer_ids: tuple[str, ...]
    fork_detected: bool
    winner_selected: bool = False
    peer_independence_established: bool = False
    withholding_inferred: bool = False

def _observation_id(observation: PeerObservation, history_digest: str) -> str:
    return hashlib.sha256(_canonical({
        "peer_id": observation.peer_id, "history_digest": history_digest,
        "peer_declared_at": observation.peer_declared_at,
        "locally_observed_at": observation.locally_observed_at,
        "declared_admin_domain": observation.declared_admin_domain})).hexdigest()

def _event_digest(sequence: int, observation_id: str, observation: PeerObservation,
                  status: ObservationStatus, history_digest: str, previous_sha256: str) -> str:
    return hashlib.sha256(_canonical({
        "sequence": sequence, "observation_id": observation_id,
        "peer_id": observation.peer_id, "authority_id": observation.envelope.history.authority_id,
        "status": status.value, "history_digest": history_digest,
        "peer_declared_at": observation.peer_declared_at,
        "locally_observed_at": observation.locally_observed_at,
        "declared_admin_domain": observation.declared_admin_domain,
        "previous_sha256": previous_sha256})).hexdigest()

def append_observation(registry: ObservationRegistry, observation: PeerObservation, *,
                       trusted_signers: Mapping[str, HMACKey], quorum: int) -> ObservationRegistry:
    """Append an observation; exact duplicates are idempotent."""
    if not observation.peer_id.strip():
        raise ValueError("Peer ID must be non-empty.")
    if observation.envelope.peer_id != observation.peer_id:
        raise ValueError("Observation peer ID must match its envelope.")
    history = observation.envelope.history
    history_digest = _history_evidence_digest(history)
    observation_id = _observation_id(observation, history_digest)
    if any(e.observation_id == observation_id for e in registry.events):
        return registry
    validation = validate_history(history, trusted_signers=trusted_signers, quorum=quorum)
    status = ObservationStatus.OBSERVED_VALID if validation.status is HistoryValidation.VALID else ObservationStatus.OBSERVED_INVALID
    sequence, previous = len(registry.events) + 1, registry.head_sha256
    digest = _event_digest(sequence, observation_id, observation, status, history_digest, previous)
    event = ObservationEvent(sequence, observation_id, observation, status, history_digest, previous, digest)
    return ObservationRegistry(registry.events + (event,))

def verify_observation_registry(registry: ObservationRegistry, *,
                                expected_head_sha256: str | None = None) -> RegistryVerification:
    issues, previous, seen = [], "0" * 64, set()
    for seq, event in enumerate(registry.events, 1):
        history_digest = _history_evidence_digest(event.observation.envelope.history)
        expected_id = _observation_id(event.observation, history_digest)
        if event.sequence != seq: issues.append(f"Event sequence mismatch at position {seq}.")
        if event.observation_id != expected_id: issues.append(f"Observation ID mismatch at sequence {seq}.")
        if event.observation_id in seen: issues.append(f"Duplicate observation ID at sequence {seq}.")
        seen.add(event.observation_id)
        if event.history_digest != history_digest: issues.append(f"History digest mismatch at sequence {seq}.")
        if event.previous_sha256 != previous: issues.append(f"Previous digest mismatch at sequence {seq}.")
        expected = _event_digest(event.sequence, event.observation_id, event.observation,
                                 event.status, event.history_digest, event.previous_sha256)
        if event.event_sha256 != expected: issues.append(f"Event digest mismatch at sequence {seq}.")
        previous = event.event_sha256
    if expected_head_sha256 is not None and registry.head_sha256 != expected_head_sha256:
        issues.append("Registry head does not match externally retained expected head.")
    return RegistryVerification(not issues, len(registry.events), registry.head_sha256, tuple(issues))

def assess_multi_peer_observations(registry: ObservationRegistry, *,
                                   expected_peer_ids: tuple[str, ...] = ()) -> MultiPeerAssessment:
    grouped, counts, peer_digests, invalid = {}, {}, {}, []
    for event in registry.events:
        if event.status is ObservationStatus.OBSERVED_INVALID:
            invalid.append(event.observation_id)
            continue
        authority = event.observation.envelope.history.authority_id
        key = (authority, event.history_digest)
        grouped.setdefault(key, []).append(event.observation.peer_id)
        counts[key] = counts.get(key, 0) + 1
        peer_digests.setdefault(event.observation.peer_id, set()).add(f"{authority}:{event.history_digest}")
    branches = tuple(sorted((BranchGroup(a, d, tuple(sorted(set(ps))), counts[(a,d)])
        for (a,d), ps in grouped.items()), key=lambda x: (x.authority_id, x.history_digest)))
    peers = tuple(sorted((PeerAssessment(pid,
        PeerVisibility.CONFLICTING_OBSERVATIONS if len(ds)>1 else PeerVisibility.CONSISTENT_OBSERVATIONS,
        tuple(sorted(ds))) for pid, ds in peer_digests.items()), key=lambda x: x.peer_id))
    unknown = tuple(sorted(set(expected_peer_ids) - set(peer_digests)))
    per_authority = {}
    for branch in branches: per_authority[branch.authority_id] = per_authority.get(branch.authority_id, 0) + 1
    return MultiPeerAssessment(branches, peers, tuple(sorted(invalid)), unknown,
        any(n > 1 for n in per_authority.values()))
