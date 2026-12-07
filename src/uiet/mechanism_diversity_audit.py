"""STEP-081: dependency-aware comparison of identity continuity mechanisms.

This is a bounded evidence-inventory model. It distinguishes different labels
from genuinely disjoint declared dependencies, but cannot prove organisational
or causal independence from caller-supplied declarations.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import re
from typing import Sequence


_HEX32 = re.compile(r"^[0-9a-f]{64}$")


class MechanismKind(str, Enum):
    CRYPTOGRAPHIC = "CRYPTOGRAPHIC"
    DISTRIBUTED_RELATIONAL = "DISTRIBUTED_RELATIONAL"
    INDEPENDENT_OBSERVATION = "INDEPENDENT_OBSERVATION"


class DiversityStatus(str, Enum):
    MULTI_MECHANISM_INDEPENDENT = "MULTI_MECHANISM_INDEPENDENT"
    MULTI_MECHANISM_DEPENDENT = "MULTI_MECHANISM_DEPENDENT"
    IDENTITY_CONFLICT = "IDENTITY_CONFLICT"
    PAYLOAD_CONFLICT = "PAYLOAD_CONFLICT"
    INSUFFICIENT_MECHANISMS = "INSUFFICIENT_MECHANISMS"
    INVALID_EVIDENCE = "INVALID_EVIDENCE"


@dataclass(frozen=True, slots=True)
class MechanismEvidence:
    evidence_id: str
    mechanism: MechanismKind
    identity_digest_sha256: str
    payload_digest_sha256: str
    dependency_ids: tuple[str, ...]
    evidence_digest_sha256: str


@dataclass(frozen=True, slots=True)
class MechanismDiversityAudit:
    status: DiversityStatus
    identity_digest_sha256: str | None
    payload_digest_sha256: str | None
    mechanisms: tuple[MechanismKind, ...]
    evidence_ids: tuple[str, ...]
    shared_dependencies: tuple[str, ...]
    dependency_intersections: tuple[tuple[str, tuple[str, ...]], ...]
    missing_mechanisms: tuple[MechanismKind, ...]
    limitations: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class MechanismAblationResult:
    removed_evidence_id: str
    remaining_status: DiversityStatus
    remaining_mechanisms: tuple[MechanismKind, ...]
    lost_multi_mechanism_independence: bool


def evidence_digest(
    *, evidence_id: str, mechanism: MechanismKind,
    identity_digest_sha256: str, payload_digest_sha256: str,
    dependency_ids: tuple[str, ...],
) -> str:
    """Canonical digest of caller-declared evidence metadata (not authentication)."""
    if not isinstance(mechanism, MechanismKind):
        raise ValueError("Unsupported mechanism kind.")
    canonical = (
        "uiet.step081.evidence.v1\n" + evidence_id + "\n"
        + mechanism.value + "\n" + identity_digest_sha256 + "\n"
        + payload_digest_sha256 + "\n"
        + "\n".join(sorted(dependency_ids))
    ).encode("utf-8")
    return sha256(canonical).hexdigest()


def make_mechanism_evidence(
    *, evidence_id: str, mechanism: MechanismKind,
    identity: bytes, payload: bytes, dependency_ids: tuple[str, ...],
) -> MechanismEvidence:
    """Convenience constructor; inputs and dependency labels remain caller supplied."""
    if not isinstance(identity, bytes) or not identity:
        raise ValueError("Identity material must be non-empty bytes.")
    if not isinstance(payload, bytes) or not payload:
        raise ValueError("Payload must be non-empty bytes.")
    identity_digest = sha256(identity).hexdigest()
    payload_digest = sha256(payload).hexdigest()
    digest = evidence_digest(
        evidence_id=evidence_id, mechanism=mechanism,
        identity_digest_sha256=identity_digest,
        payload_digest_sha256=payload_digest,
        dependency_ids=dependency_ids,
    )
    return MechanismEvidence(evidence_id, mechanism, identity_digest,
                             payload_digest, dependency_ids, digest)


def audit_mechanism_diversity(
    evidence: Sequence[MechanismEvidence],
) -> MechanismDiversityAudit:
    required = tuple(MechanismKind)
    limitations = (
        "Mechanism classes and dependency identifiers are caller-declared; labels do not prove different operators, ownership, infrastructure, or causal origins.",
        "Disjoint declared dependency identifiers do not prove real-world independence or absence of hidden common dependencies.",
        "Evidence digests are unkeyed integrity checks over supplied metadata, not signatures or authentication.",
        "Matching identity and payload digests establish agreement within this supplied evidence set, not truth of the payload.",
        "This finite inventory cannot establish exhaustive channel absence, persistence without information-bearing state, carrier-free persistence, or storage-independent existence.",
    )
    if not isinstance(evidence, Sequence) or isinstance(evidence, (str, bytes)) or not evidence:
        return MechanismDiversityAudit(
            DiversityStatus.INSUFFICIENT_MECHANISMS, None, None, (), (), (), (),
            required, ("No evidence supplied.", *limitations),
        )
    if any(not isinstance(item, MechanismEvidence) for item in evidence):
        return MechanismDiversityAudit(
            DiversityStatus.INVALID_EVIDENCE, None, None, (), (), (), (), required,
            ("Evidence entries must be MechanismEvidence instances.", *limitations),
        )
    ids = [item.evidence_id for item in evidence]
    if any(not isinstance(value, str) or not value.strip() for value in ids) or len(set(ids)) != len(ids):
        return MechanismDiversityAudit(
            DiversityStatus.INVALID_EVIDENCE, None, None, (), tuple(ids), (), (), required,
            ("Evidence identifiers must be non-empty and unique.", *limitations),
        )
    for item in evidence:
        if (not isinstance(item.mechanism, MechanismKind)
                or not isinstance(item.identity_digest_sha256, str)
                or not _HEX32.fullmatch(item.identity_digest_sha256)
                or not isinstance(item.payload_digest_sha256, str)
                or not _HEX32.fullmatch(item.payload_digest_sha256)
                or not isinstance(item.dependency_ids, tuple)
                or any(not isinstance(dep, str) or not dep.strip() for dep in item.dependency_ids)
                or len(set(item.dependency_ids)) != len(item.dependency_ids)
                or not isinstance(item.evidence_digest_sha256, str)
                or not _HEX32.fullmatch(item.evidence_digest_sha256)):
            return MechanismDiversityAudit(
                DiversityStatus.INVALID_EVIDENCE, None, None, (), tuple(ids), (), (), required,
                (f"Malformed evidence record: {item.evidence_id}.", *limitations),
            )
        expected = evidence_digest(
            evidence_id=item.evidence_id, mechanism=item.mechanism,
            identity_digest_sha256=item.identity_digest_sha256,
            payload_digest_sha256=item.payload_digest_sha256,
            dependency_ids=item.dependency_ids,
        )
        if expected != item.evidence_digest_sha256:
            return MechanismDiversityAudit(
                DiversityStatus.INVALID_EVIDENCE, None, None, (), tuple(ids), (), (), required,
                (f"Evidence metadata digest mismatch: {item.evidence_id}.", *limitations),
            )
    identities = {item.identity_digest_sha256 for item in evidence}
    payloads = {item.payload_digest_sha256 for item in evidence}
    mechanisms = tuple(sorted({item.mechanism for item in evidence}, key=lambda x: x.value))
    missing = tuple(kind for kind in required if kind not in mechanisms)
    intersections: list[tuple[str, tuple[str, ...]]] = []
    shared: set[str] = set()
    for index, left in enumerate(evidence):
        for right in evidence[index + 1:]:
            overlap = tuple(sorted(set(left.dependency_ids) & set(right.dependency_ids)))
            if overlap:
                intersections.append((f"{left.evidence_id}|{right.evidence_id}", overlap))
                shared.update(overlap)
    if len(identities) != 1:
        status = DiversityStatus.IDENTITY_CONFLICT
    elif len(payloads) != 1:
        status = DiversityStatus.PAYLOAD_CONFLICT
    elif len(mechanisms) < 2:
        status = DiversityStatus.INSUFFICIENT_MECHANISMS
    elif shared:
        status = DiversityStatus.MULTI_MECHANISM_DEPENDENT
    else:
        status = DiversityStatus.MULTI_MECHANISM_INDEPENDENT
    return MechanismDiversityAudit(
        status, next(iter(identities)) if len(identities) == 1 else None,
        next(iter(payloads)) if len(payloads) == 1 else None,
        mechanisms, tuple(ids), tuple(sorted(shared)), tuple(intersections),
        missing, limitations,
    )


def ablate_each_mechanism(
    evidence: Sequence[MechanismEvidence],
) -> tuple[MechanismAblationResult, ...]:
    """Remove each supplied evidence item and recompute the diversity assessment."""
    baseline = audit_mechanism_diversity(evidence)
    results: list[MechanismAblationResult] = []
    for removed in evidence:
        remaining = tuple(item for item in evidence if item.evidence_id != removed.evidence_id)
        audit = audit_mechanism_diversity(remaining)
        results.append(MechanismAblationResult(
            removed.evidence_id, audit.status, audit.mechanisms,
            baseline.status == DiversityStatus.MULTI_MECHANISM_INDEPENDENT
            and audit.status != DiversityStatus.MULTI_MECHANISM_INDEPENDENT,
        ))
    return tuple(results)
