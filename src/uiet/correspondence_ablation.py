"""STEP-026: explicit correspondence survival and ablation challenge.

This operates on a declared software snapshot. It is not a physical-erasure
test and makes no claim of storage-independent correspondence.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum


class Result(str, Enum):
    RECOVERED = "RECOVERED"
    ABSENT = "ABSENT"
    ABSTAIN = "ABSTAIN"


@dataclass(frozen=True)
class ChallengeState:
    identity_label: str | None
    correspondence_id: str | None
    information: bytes | None
    parent_correspondence_id: str | None
    index_present: bool = True
    record_present: bool = True
    process_present: bool = True


@dataclass(frozen=True)
class ChallengeOutcome:
    identity: Result
    information: Result
    correspondence: Result
    addressable: bool
    lineage: Result
    explanation: str


def capture_state(identity: str, correspondence_id: str, information: bytes,
                  parent_correspondence_id: str | None = None) -> ChallengeState:
    if not identity or not correspondence_id:
        raise ValueError("identity and correspondence ID must not be empty")
    if not isinstance(information, bytes) or not information:
        raise ValueError("information must be non-empty bytes")
    return ChallengeState(identity, correspondence_id, bytes(information),
                          parent_correspondence_id)


def intervene(state: ChallengeState, *, remove_identity_label: bool = False,
              remove_index: bool = False, remove_record: bool = False,
              remove_information: bool = False, remove_lineage: bool = False,
              remove_process: bool = False) -> ChallengeState:
    """Return an isolated ablated copy; the source state remains unchanged."""
    return replace(
        state,
        identity_label=None if remove_identity_label else state.identity_label,
        correspondence_id=None if remove_index else state.correspondence_id,
        information=None if remove_information else state.information,
        parent_correspondence_id=None if remove_lineage else state.parent_correspondence_id,
        index_present=state.index_present and not remove_index,
        record_present=state.record_present and not remove_record,
        process_present=state.process_present and not remove_process,
    )


def evaluate(state: ChallengeState, queried_identity: str) -> ChallengeOutcome:
    """Evaluate only declared fields; missing evidence never triggers inference."""
    if not state.process_present:
        return ChallengeOutcome(Result.ABSTAIN, Result.ABSTAIN, Result.ABSTAIN,
                                False, Result.ABSTAIN,
                                "Process state is outside the surviving boundary.")
    identity_ok = state.identity_label == queried_identity
    identity_result = (Result.RECOVERED if identity_ok else
                       Result.ABSENT if state.identity_label is None else Result.ABSTAIN)
    addressable = bool(identity_ok and state.index_present and
                       state.record_present and state.correspondence_id)
    information_result = (Result.RECOVERED
                          if state.record_present and state.information is not None
                          else Result.ABSENT)
    correspondence_result = Result.RECOVERED if addressable else Result.ABSTAIN
    lineage_result = (Result.RECOVERED if state.record_present and
                      state.parent_correspondence_id is not None else Result.ABSENT)
    explanation = (
        "Identity, information, correspondence, addressability, and lineage are "
        "evaluated separately. No fallback lookup or guessed value is used."
    )
    if not state.index_present:
        explanation += " Identity index absent."
    if not state.record_present:
        explanation += " Correspondence record absent."
    if state.information is None:
        explanation += " Information value absent."
    return ChallengeOutcome(identity_result, information_result,
                            correspondence_result, addressable,
                            lineage_result, explanation)


def standard_intervention_suite(state: ChallengeState) -> dict[str, ChallengeOutcome]:
    """Run one-factor ablations plus intact control."""
    cases = {
        "intact": {},
        "identity_label_removed": {"remove_identity_label": True},
        "index_removed": {"remove_index": True},
        "record_removed": {"remove_record": True},
        "information_removed": {"remove_information": True},
        "lineage_removed": {"remove_lineage": True},
        "process_removed": {"remove_process": True},
    }
    query = state.identity_label or ""
    return {name: evaluate(intervene(state, **changes), query)
            for name, changes in cases.items()}
