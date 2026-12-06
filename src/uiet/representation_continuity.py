"""STEP-054: classify information continuity across changing representations.

The evaluator separates byte identity, reversible representational lineage,
semantic correspondence, and unsupported assertion. It does not infer
storage-independent existence from successful decoding or semantic agreement.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re


class ContinuityClass(str, Enum):
    SAME_BYTES = "SAME_BYTES"
    REVERSIBLE_LINEAGE = "REVERSIBLE_LINEAGE"
    SEMANTIC_CORRESPONDENCE = "SEMANTIC_CORRESPONDENCE"
    ASSERTION_ONLY = "ASSERTION_ONLY"
    INDETERMINATE = "INDETERMINATE"
    CONTRADICTED = "CONTRADICTED"


@dataclass(frozen=True, slots=True)
class RepresentationState:
    state_ref: str
    sha256: str


@dataclass(frozen=True, slots=True)
class TransformationEvidence:
    evidence_ref: str
    predecessor_ref: str
    successor_ref: str
    mechanism_id: str | None
    inverse_verified: bool
    semantic_criterion_id: str | None
    semantic_validation_passed: bool | None
    dependencies: tuple[str, ...]
    evidence_domain: str
    contradiction: bool = False


@dataclass(frozen=True, slots=True)
class ContinuityAssessment:
    classification: ContinuityClass
    byte_identical: bool
    reversible_lineage_verified: bool
    semantic_correspondence_verified: bool
    dependencies: tuple[str, ...]
    limitations: tuple[str, ...]


_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def assess_representation_transition(
    predecessor: RepresentationState,
    successor: RepresentationState,
    evidence: TransformationEvidence | None,
) -> ContinuityAssessment:
    """Assess one transition without conflating byte, semantic, and existence claims."""
    for state in (predecessor, successor):
        if not state.state_ref.strip() or not _SHA256.fullmatch(state.sha256):
            raise ValueError("State reference and lowercase SHA-256 digest are required.")
    if predecessor.state_ref == successor.state_ref:
        raise ValueError("Predecessor and successor must be distinct observation states.")

    if predecessor.sha256 == successor.sha256:
        return ContinuityAssessment(
            ContinuityClass.SAME_BYTES, True, False, False, (),
            ("Equal digests establish byte equality under SHA-256 assumptions, "
             "not semantic truth or storage-independent existence.",),
        )

    if evidence is None:
        return ContinuityAssessment(
            ContinuityClass.INDETERMINATE, False, False, False, (),
            ("Different digests with no transition evidence do not establish continuity.",),
        )
    if (not evidence.evidence_ref.strip() or not evidence.evidence_domain.strip()
            or evidence.predecessor_ref != predecessor.state_ref
            or evidence.successor_ref != successor.state_ref):
        raise ValueError("Evidence must be identified and bind the exact transition endpoints.")

    if evidence.contradiction:
        return ContinuityAssessment(
            ContinuityClass.CONTRADICTED, False, False, False,
            tuple(sorted(set(evidence.dependencies))),
            ("Contradictory evidence prevents a positive continuity classification.",),
        )

    dependencies = tuple(sorted(set(x.strip() for x in evidence.dependencies if x.strip())))
    if evidence.inverse_verified and evidence.mechanism_id and dependencies:
        return ContinuityAssessment(
            ContinuityClass.REVERSIBLE_LINEAGE, False, True,
            bool(evidence.semantic_criterion_id and evidence.semantic_validation_passed),
            dependencies,
            ("Recovery depends on the declared reversible mechanism and listed state. "
             "This is representational continuity, not carrier-free persistence.",),
        )

    if evidence.semantic_validation_passed is True and evidence.semantic_criterion_id:
        return ContinuityAssessment(
            ContinuityClass.SEMANTIC_CORRESPONDENCE, False, False, True,
            dependencies,
            ("A declared semantic criterion passed; this does not establish exact byte "
             "recovery, identity of meaning under every interpretation, or independent existence.",),
        )

    if evidence.mechanism_id or evidence.dependencies or evidence.inverse_verified:
        return ContinuityAssessment(
            ContinuityClass.INDETERMINATE, False, False, False, dependencies,
            ("A mechanism or dependency was asserted without sufficient verified "
             "inverse or semantic evidence.",),
        )

    return ContinuityAssessment(
        ContinuityClass.ASSERTION_ONLY, False, False, False, (),
        ("A relationship was asserted without an operational mechanism, verified "
         "inverse, semantic criterion, or enumerated dependency.",),
    )
