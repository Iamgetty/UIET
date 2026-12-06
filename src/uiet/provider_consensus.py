"""STEP-041 cross-provider checkpoint comparison and key trust policy.

Provider names are caller declarations, not proof of organizational independence.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Sequence

from .anchor_provider import AnchorProvider, CheckpointAuthenticator, SignedCheckpoint


class ProviderStatus(str, Enum):
    VALID = "VALID"
    UNAVAILABLE = "UNAVAILABLE"
    INVALID = "INVALID"
    EQUIVOCATION = "EQUIVOCATION"


class ConsensusStatus(str, Enum):
    QUORUM_AGREEMENT = "QUORUM_AGREEMENT"
    EQUIVOCATION = "EQUIVOCATION"
    INSUFFICIENT_QUORUM = "INSUFFICIENT_QUORUM"
    INVALID_REPORT = "INVALID_REPORT"
    KEY_REVOKED = "KEY_REVOKED"
    INDETERMINATE = "INDETERMINATE"


@dataclass(frozen=True, slots=True)
class KeyPolicy:
    authenticator: CheckpointAuthenticator
    revoked: bool = False


@dataclass(frozen=True, slots=True)
class ProviderObservation:
    provider_id: str
    status: ProviderStatus
    latest: SignedCheckpoint | None
    history: tuple[SignedCheckpoint, ...]
    issues: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ConsensusResult:
    status: ConsensusStatus
    anchor_id: str
    quorum: int
    agreeing_provider_ids: tuple[str, ...]
    unavailable_provider_ids: tuple[str, ...]
    invalid_provider_ids: tuple[str, ...]
    latest_event_count: int | None
    latest_head_sha256: str | None
    observations: tuple[ProviderObservation, ...]
    issues: tuple[str, ...]
    warnings: tuple[str, ...]
    provider_independence_established: bool = False
    trusted_timestamp_established: bool = False
    storage_independent_existence_established: bool = False


def _checkpoint_identity(signed: SignedCheckpoint) -> tuple[object, ...]:
    cp = signed.checkpoint
    return (
        cp.anchor_id,
        cp.event_count,
        cp.head_sha256,
        cp.registry_export_sha256,
    )


def _verify_provider(
    provider_id: str,
    provider: AnchorProvider,
    *,
    anchor_id: str,
    trusted_keys: Mapping[str, KeyPolicy],
) -> ProviderObservation:
    try:
        history = provider.history(anchor_id)
        latest = provider.latest(anchor_id)
    except Exception as exc:
        return ProviderObservation(
            provider_id, ProviderStatus.UNAVAILABLE, None, (),
            (f"Provider query failed: {type(exc).__name__}.",),
        )

    issues: list[str] = []
    revoked_seen = False
    previous_count = -1
    seen_at_count: dict[int, tuple[object, ...]] = {}
    equivocated = False
    for index, signed in enumerate(history, start=1):
        policy = trusted_keys.get(signed.key_id)
        if policy is None:
            issues.append(f"Checkpoint {index} uses an untrusted key ID.")
            continue
        if policy.revoked:
            revoked_seen = True
            issues.append(f"Checkpoint {index} uses revoked key ID {signed.key_id!r}.")
            continue
        if not policy.authenticator.verify(signed):
            issues.append(f"Checkpoint {index} has an invalid signature.")
            continue
        cp = signed.checkpoint
        if cp.anchor_id != anchor_id:
            issues.append(f"Checkpoint {index} belongs to a different anchor.")
        if cp.event_count <= previous_count:
            issues.append(f"Checkpoint {index} does not strictly advance event count.")
        previous_count = cp.event_count
        identity = _checkpoint_identity(signed)
        prior = seen_at_count.get(cp.event_count)
        if prior is not None and prior != identity:
            equivocated = True
            issues.append(f"Provider equivocated at event count {cp.event_count}.")
        seen_at_count[cp.event_count] = identity

    if history and (latest is None or latest != history[-1]):
        issues.append("Provider latest value disagrees with the end of its history.")
    if not history and latest is not None:
        issues.append("Provider returned a latest checkpoint with empty history.")
    if latest is not None:
        policy = trusted_keys.get(latest.key_id)
        if policy is None or policy.revoked or not policy.authenticator.verify(latest):
            issues.append("Provider latest checkpoint is not authenticated by an active trusted key.")
            revoked_seen = revoked_seen or bool(policy and policy.revoked)

    if equivocated:
        return ProviderObservation(
            provider_id, ProviderStatus.EQUIVOCATION, latest, tuple(history), tuple(issues)
        )
    if issues:
        return ProviderObservation(
            provider_id, ProviderStatus.INVALID, latest, tuple(history), tuple(issues)
        )
    if not history:
        return ProviderObservation(
            provider_id, ProviderStatus.INVALID, latest, tuple(history),
            ("Provider returned no checkpoint history.",),
        )
    return ProviderObservation(
        provider_id, ProviderStatus.VALID, latest, tuple(history), ()
    )


def compare_checkpoint_providers(
    providers: Mapping[str, AnchorProvider],
    *,
    anchor_id: str,
    trusted_keys: Mapping[str, KeyPolicy],
    quorum: int,
) -> ConsensusResult:
    """Compare authenticated histories; quorum is a policy threshold, not truth proof."""
    warnings = (
        "Provider IDs are caller-supplied labels; distinct labels do not prove independent operators, infrastructure, or ownership.",
        "A quorum proves agreement among the authenticated reports available to this call, not scientific truth or correctness.",
        "Declared checkpoint timestamps are not trusted timestamps.",
        "A compromised trusted key can authenticate fabricated checkpoints until its revocation is independently effective.",
        "No result establishes storage-independent information existence.",
    )
    if not anchor_id.strip() or not providers:
        return ConsensusResult(
            ConsensusStatus.INDETERMINATE, anchor_id, quorum, (), (), (), None, None,
            (), ("Anchor ID and at least one provider are required.",), warnings,
        )
    if len(set(providers)) != len(providers) or any(not key.strip() for key in providers):
        return ConsensusResult(
            ConsensusStatus.INDETERMINATE, anchor_id, quorum, (), (), (), None, None,
            (), ("Provider identifiers must be non-empty and unique.",), warnings,
        )
    if quorum < 1 or quorum > len(providers):
        return ConsensusResult(
            ConsensusStatus.INDETERMINATE, anchor_id, quorum, (), (), (), None, None,
            (), ("Quorum must be between one and the number of configured providers.",), warnings,
        )

    observations = tuple(
        _verify_provider(pid, provider, anchor_id=anchor_id, trusted_keys=trusted_keys)
        for pid, provider in providers.items()
    )
    unavailable = tuple(o.provider_id for o in observations if o.status == ProviderStatus.UNAVAILABLE)
    invalid = tuple(o.provider_id for o in observations if o.status == ProviderStatus.INVALID)
    valid = tuple(o for o in observations if o.status == ProviderStatus.VALID)

    by_count: dict[int, set[tuple[object, ...]]] = {}
    internal_conflicts: dict[str, set[int]] = {}
    for observation in observations:
        provider_counts: dict[int, set[tuple[object, ...]]] = {}
        for signed in observation.history:
            cp = signed.checkpoint
            identity = _checkpoint_identity(signed)
            provider_counts.setdefault(cp.event_count, set()).add(identity)
            if observation.status == ProviderStatus.VALID:
                by_count.setdefault(cp.event_count, set()).add(identity)
        conflicting = {
            count for count, identities in provider_counts.items()
            if len(identities) > 1
        }
        if conflicting:
            internal_conflicts[observation.provider_id] = conflicting
    internal_equivocators = tuple(
        observation.provider_id for observation in observations
        if observation.status == ProviderStatus.EQUIVOCATION
    ) or tuple(internal_conflicts)
    if internal_equivocators:
        return ConsensusResult(
            ConsensusStatus.EQUIVOCATION, anchor_id, quorum, (), unavailable, invalid,
            None, None, observations,
            (f"Provider(s) presented conflicting authenticated checkpoints within their own history: {internal_equivocators}.",),
            warnings,
        )

    conflict_counts = sorted(count for count, identities in by_count.items() if len(identities) > 1)
    if conflict_counts:
        return ConsensusResult(
            ConsensusStatus.EQUIVOCATION, anchor_id, quorum, (), unavailable, invalid,
            None, None, observations,
            (f"Authenticated providers report conflicting checkpoint identities at event count(s): {conflict_counts}.",),
            warnings,
        )

    if len(valid) < quorum:
        status = ConsensusStatus.KEY_REVOKED if any(
            "revoked key" in issue.lower() for observation in observations for issue in observation.issues
        ) else ConsensusStatus.INSUFFICIENT_QUORUM
        return ConsensusResult(
            status, anchor_id, quorum, (), unavailable, invalid, None, None,
            observations, ("Not enough valid provider histories to meet quorum.",), warnings,
        )

    highest_count = max(o.latest.checkpoint.event_count for o in valid if o.latest)
    highest = [
        o for o in valid
        if o.latest is not None and o.latest.checkpoint.event_count == highest_count
    ]
    identity_set = {_checkpoint_identity(o.latest) for o in highest}
    if len(identity_set) > 1:
        return ConsensusResult(
            ConsensusStatus.EQUIVOCATION, anchor_id, quorum, (), unavailable, invalid,
            highest_count, None, observations,
            ("Providers disagree on the latest checkpoint at the highest reported event count.",),
            warnings,
        )

    winning_identity = next(iter(identity_set))
    agreeing = tuple(
        o.provider_id for o in valid
        if o.latest is not None and _checkpoint_identity(o.latest) == winning_identity
    )
    if len(agreeing) < quorum:
        return ConsensusResult(
            ConsensusStatus.INSUFFICIENT_QUORUM, anchor_id, quorum, agreeing,
            unavailable, invalid, highest_count, winning_identity[2], observations,
            ("Valid histories do not provide the required quorum for the highest checkpoint.",),
            warnings,
        )

    return ConsensusResult(
        ConsensusStatus.QUORUM_AGREEMENT, anchor_id, quorum, agreeing,
        unavailable, invalid, highest_count, winning_identity[2], observations, (), warnings,
    )
