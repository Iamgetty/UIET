"""STEP-045 peer exchange and evidence-preserving revocation fork reconciliation.

This is a deterministic protocol model, not a network gossip implementation.
It validates complete signed histories and compares their common prefixes without
choosing a winner between valid conflicting branches.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Sequence

from .witness_lifecycle import (
    HMACKey, RevocationStatement, RevocationView, RevocationStatus,
    observe_revocation, revocation_digest,
)


class HistoryValidation(str, Enum):
    VALID = "VALID"
    INVALID_OR_INCOMPLETE = "INVALID_OR_INCOMPLETE"


class ReconciliationStatus(str, Enum):
    SAME_HISTORY = "SAME_HISTORY"
    LOCAL_IS_PREFIX = "LOCAL_IS_PREFIX"
    REMOTE_IS_PREFIX = "REMOTE_IS_PREFIX"
    FORK_CONFIRMED = "FORK_CONFIRMED"
    INVALID_LOCAL_HISTORY = "INVALID_LOCAL_HISTORY"
    INVALID_REMOTE_HISTORY = "INVALID_REMOTE_HISTORY"
    DIFFERENT_AUTHORITY = "DIFFERENT_AUTHORITY"


@dataclass(frozen=True, slots=True)
class RevocationHistory:
    authority_id: str
    statements: tuple[RevocationStatement, ...] = ()


@dataclass(frozen=True, slots=True)
class ValidatedHistory:
    status: HistoryValidation
    history: RevocationHistory
    view: RevocationView
    statement_digests: tuple[str, ...]
    issues: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class PeerHistoryEnvelope:
    peer_id: str
    history: RevocationHistory


@dataclass(frozen=True, slots=True)
class ReconciliationResult:
    status: ReconciliationStatus
    common_prefix_length: int
    first_conflicting_sequence: int | None
    local_digest_at_conflict: str | None
    remote_digest_at_conflict: str | None
    local_history: RevocationHistory
    remote_history: RevocationHistory
    issues: tuple[str, ...]
    winner_selected: bool = False
    arrival_order_used: bool = False
    highest_sequence_used_as_authority: bool = False


def validate_history(history: RevocationHistory, *,
                     trusted_signers: Mapping[str, HMACKey],
                     quorum: int) -> ValidatedHistory:
    view = RevocationView(history.authority_id)
    digests: list[str] = []
    issues: list[str] = []
    for expected_sequence, statement in enumerate(history.statements, start=1):
        if statement.authority_id != history.authority_id:
            issues.append(f"Statement {expected_sequence} has a different authority ID.")
            return ValidatedHistory(HistoryValidation.INVALID_OR_INCOMPLETE,
                                    history, view, tuple(digests), tuple(issues))
        result = observe_revocation(view, statement,
                                    trusted_signers=trusted_signers, quorum=quorum)
        if result.status not in (RevocationStatus.ACCEPTED_INITIAL,
                                 RevocationStatus.ACCEPTED_ADVANCED):
            issues.extend(result.issues or (f"Statement {expected_sequence} was not accepted.",))
            return ValidatedHistory(HistoryValidation.INVALID_OR_INCOMPLETE,
                                    history, view, tuple(digests), tuple(issues))
        if statement.sequence != expected_sequence:
            issues.append(f"Expected sequence {expected_sequence}, received {statement.sequence}.")
            return ValidatedHistory(HistoryValidation.INVALID_OR_INCOMPLETE,
                                    history, view, tuple(digests), tuple(issues))
        digests.append(revocation_digest(statement))
        view = result.view
    return ValidatedHistory(HistoryValidation.VALID, history, view,
                            tuple(digests), tuple(issues))


def reconcile_histories(local: RevocationHistory, remote: RevocationHistory, *,
                        trusted_signers: Mapping[str, HMACKey],
                        quorum: int) -> ReconciliationResult:
    if local.authority_id != remote.authority_id:
        return ReconciliationResult(
            ReconciliationStatus.DIFFERENT_AUTHORITY, 0, None, None, None,
            local, remote, ("Histories have different authority identifiers.",))
    left = validate_history(local, trusted_signers=trusted_signers, quorum=quorum)
    if left.status is not HistoryValidation.VALID:
        return ReconciliationResult(
            ReconciliationStatus.INVALID_LOCAL_HISTORY, 0, None, None, None,
            local, remote, left.issues)
    right = validate_history(remote, trusted_signers=trusted_signers, quorum=quorum)
    if right.status is not HistoryValidation.VALID:
        return ReconciliationResult(
            ReconciliationStatus.INVALID_REMOTE_HISTORY, 0, None, None, None,
            local, remote, right.issues)

    common = 0
    for local_digest, remote_digest in zip(left.statement_digests, right.statement_digests):
        if local_digest != remote_digest:
            break
        common += 1
    if common < min(len(left.statement_digests), len(right.statement_digests)):
        return ReconciliationResult(
            ReconciliationStatus.FORK_CONFIRMED, common, common + 1,
            left.statement_digests[common], right.statement_digests[common],
            local, remote,
            ("Both branches validate under the supplied trust policy; preserve both. "
             "No automatic branch selection is justified.",))
    if len(left.statement_digests) == len(right.statement_digests):
        status = ReconciliationStatus.SAME_HISTORY
    elif len(left.statement_digests) < len(right.statement_digests):
        status = ReconciliationStatus.LOCAL_IS_PREFIX
    else:
        status = ReconciliationStatus.REMOTE_IS_PREFIX
    return ReconciliationResult(
        status, common, None, None, None, local, remote,
        ("Histories share the verified prefix. A longer valid history is an extension, "
         "not proof of greater legitimacy or truth.",))


def exchange_peer_history(local: RevocationHistory, envelope: PeerHistoryEnvelope, *,
                          trusted_signers: Mapping[str, HMACKey],
                          quorum: int) -> ReconciliationResult:
    """Validate and compare a peer's complete history; never mutate local history."""
    return reconcile_histories(local, envelope.history,
                               trusted_signers=trusted_signers, quorum=quorum)
