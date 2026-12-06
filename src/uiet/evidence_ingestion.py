"""STEP-036 external evidence ingestion boundary.

Verifies submitted bytes against a claimed SHA-256 digest, records declared
provenance, optionally verifies an HMAC-SHA256 signer, and records a separate
human review decision. Hash/HMAC checks do not establish scientific truth.
"""
from __future__ import annotations

import hashlib
import hmac
import re
from dataclasses import dataclass
from enum import Enum
from typing import Mapping


_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_HEX_RE = re.compile(r"^[0-9a-f]+$")
MAX_ARTIFACT_BYTES = 10 * 1024 * 1024


class IngestionStatus(str, Enum):
    RECEIVED = "RECEIVED"
    INTEGRITY_VERIFIED = "INTEGRITY_VERIFIED"
    AUTHENTICATED = "AUTHENTICATED"
    QUARANTINED = "QUARANTINED"
    REVIEW_ACCEPTED = "REVIEW_ACCEPTED"
    REVIEW_REJECTED = "REVIEW_REJECTED"
    REVIEW_ABSTAINED = "REVIEW_ABSTAINED"


class ReviewDecision(str, Enum):
    ACCEPT_FOR_RESEARCH = "ACCEPT_FOR_RESEARCH"
    REJECT = "REJECT"
    ABSTAIN = "ABSTAIN"


@dataclass(frozen=True, slots=True)
class EvidenceArtifact:
    artifact_id: str
    content: bytes
    claimed_sha256: str
    collector_id: str
    operator_id: str
    evaluator_id: str
    custody_ref: str
    collected_at_utc: str
    media_type: str = "application/octet-stream"
    signer_id: str | None = None
    hmac_sha256: str | None = None


@dataclass(frozen=True, slots=True)
class ReviewRecord:
    reviewer_id: str
    decision: ReviewDecision
    rationale: str
    reviewed_at_utc: str


@dataclass(frozen=True, slots=True)
class IngestionResult:
    artifact_id: str
    status: IngestionStatus
    computed_sha256: str
    integrity_verified: bool
    signer_authenticated: bool
    provenance_complete: bool
    reviewer_independent: bool | None
    review_decision: ReviewDecision | None
    issues: tuple[str, ...]
    warnings: tuple[str, ...]
    scientific_truth_established: bool = False
    primary_trial_authorized: bool = False


def sign_hmac_sha256(content: bytes, secret: bytes) -> str:
    """Create a symmetric test/integration signature; keep secrets out of artifacts."""
    if not secret:
        raise ValueError("HMAC secret must not be empty")
    return hmac.new(secret, content, hashlib.sha256).hexdigest()


def ingest_evidence(
    artifact: EvidenceArtifact,
    *,
    trusted_signers: Mapping[str, bytes] | None = None,
    review: ReviewRecord | None = None,
    previously_seen_ids: frozenset[str] = frozenset(),
) -> IngestionResult:
    """Validate one external artifact without accepting its scientific claim."""
    issues: list[str] = []
    warnings = [
        "SHA-256 verifies byte equality against the submitted digest, not origin or scientific validity.",
        "Provenance and custody fields are declarations until independently corroborated.",
        "A valid HMAC authenticates possession of a shared secret, not a unique human identity.",
        "Review acceptance means accepted for research consideration, not scientific truth or primary-trial authorization.",
    ]

    artifact_id = artifact.artifact_id.strip()
    if not artifact_id:
        issues.append("Artifact identifier is empty.")
    if artifact_id in previously_seen_ids:
        issues.append("Artifact identifier has already been ingested.")
    if not isinstance(artifact.content, bytes):
        issues.append("Artifact content must be raw bytes.")
        content = b""
    else:
        content = artifact.content
    if len(content) > MAX_ARTIFACT_BYTES:
        issues.append("Artifact exceeds the 10 MiB ingestion limit.")
    computed = hashlib.sha256(content).hexdigest()
    digest_syntax_ok = bool(_SHA256_RE.fullmatch(artifact.claimed_sha256 or ""))
    integrity_ok = digest_syntax_ok and hmac.compare_digest(computed, artifact.claimed_sha256)
    if not digest_syntax_ok:
        issues.append("Claimed SHA-256 must be 64 lowercase hexadecimal characters.")
    elif not integrity_ok:
        issues.append("Artifact bytes do not match the claimed SHA-256 digest.")

    provenance_fields = (
        artifact.collector_id,
        artifact.operator_id,
        artifact.evaluator_id,
        artifact.custody_ref,
        artifact.collected_at_utc,
        artifact.media_type,
    )
    provenance_ok = all(isinstance(value, str) and value.strip() for value in provenance_fields)
    if not provenance_ok:
        issues.append("Required provenance metadata is incomplete.")

    signer_authenticated = False
    if artifact.signer_id is not None or artifact.hmac_sha256 is not None:
        if not artifact.signer_id or not artifact.hmac_sha256:
            issues.append("Signer ID and HMAC signature must be supplied together.")
        elif not _HEX_RE.fullmatch(artifact.hmac_sha256) or len(artifact.hmac_sha256) != 64:
            issues.append("HMAC-SHA256 signature must be 64 lowercase hexadecimal characters.")
        else:
            secret = (trusted_signers or {}).get(artifact.signer_id)
            if secret is None:
                issues.append("Signer is not in the trusted signer registry.")
            elif not secret:
                issues.append("Trusted signer secret is empty.")
            else:
                expected = sign_hmac_sha256(content, secret)
                signer_authenticated = hmac.compare_digest(expected, artifact.hmac_sha256)
                if not signer_authenticated:
                    issues.append("HMAC signature verification failed.")

    reviewer_independent: bool | None = None
    if review is not None:
        reviewer_independent = bool(
            review.reviewer_id.strip()
            and review.reviewer_id not in {
                artifact.collector_id,
                artifact.operator_id,
                artifact.evaluator_id,
            }
        )
        if not reviewer_independent:
            issues.append("Reviewer must be non-empty and distinct from collector, operator, and evaluator.")
        if not review.rationale.strip() or not review.reviewed_at_utc.strip():
            issues.append("Review rationale and review timestamp are required.")

    # Any integrity/provenance/authentication/reviewer defect quarantines the item.
    if issues:
        status = IngestionStatus.QUARANTINED
    elif review is None:
        status = IngestionStatus.AUTHENTICATED if signer_authenticated else IngestionStatus.INTEGRITY_VERIFIED
    elif review.decision is ReviewDecision.ACCEPT_FOR_RESEARCH:
        status = IngestionStatus.REVIEW_ACCEPTED
    elif review.decision is ReviewDecision.REJECT:
        status = IngestionStatus.REVIEW_REJECTED
    else:
        status = IngestionStatus.REVIEW_ABSTAINED

    return IngestionResult(
        artifact_id=artifact_id,
        status=status,
        computed_sha256=computed,
        integrity_verified=integrity_ok,
        signer_authenticated=signer_authenticated,
        provenance_complete=provenance_ok,
        reviewer_independent=reviewer_independent,
        review_decision=review.decision if review is not None else None,
        issues=tuple(issues),
        warnings=tuple(warnings),
        scientific_truth_established=False,
        primary_trial_authorized=False,
    )
