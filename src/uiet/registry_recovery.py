"""STEP-040 registry recovery against independently retrieved anchor history.

Recovery validates a transferred snapshot against the provider's complete,
authenticated checkpoint history. The in-memory provider remains a test double.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .anchor_provider import AnchorProvider, CheckpointAuthenticator, verify_anchor_history
from .evidence_transfer import (
    HeadCheckpoint,
    TransferVerification,
    import_registry,
    verify_transferred_registry,
)


class RecoveryStatus(str, Enum):
    RECOVERED_CURRENT = "RECOVERED_CURRENT"
    STALE_SNAPSHOT = "STALE_SNAPSHOT"
    CONFLICTING_HISTORY = "CONFLICTING_HISTORY"
    CORRUPT_SNAPSHOT = "CORRUPT_SNAPSHOT"
    INDETERMINATE = "INDETERMINATE"


@dataclass(frozen=True, slots=True)
class RecoveryResult:
    status: RecoveryStatus
    recovered_event_count: int | None
    recovered_head_sha256: str | None
    latest_event_count: int | None
    matched_checkpoint_count: int | None
    issues: tuple[str, ...]
    warnings: tuple[str, ...]
    provider_independence_established: bool = False
    trusted_timestamp_established: bool = False
    storage_independent_existence_established: bool = False


def recover_registry(
    exported_registry: bytes,
    *,
    anchor_id: str,
    provider: AnchorProvider,
    authenticator: CheckpointAuthenticator,
) -> RecoveryResult:
    """Recover only when the snapshot matches the latest valid anchored checkpoint.

    Provider errors or missing history produce INDETERMINATE, never a claim that
    the registry or information no longer exists.
    """
    warnings = (
        "Recovery demonstrates consistency with supplied checkpoint history, not storage-independent existence.",
        "The provider may be unavailable, incomplete, or controlled by an adversary; its independence is not established here.",
        "HMAC authenticates shared-secret possession, not unique real-world identity.",
        "Declared checkpoint times are not trusted timestamps.",
    )
    try:
        history = provider.history(anchor_id)
        latest = provider.latest(anchor_id)
    except Exception as exc:
        return RecoveryResult(
            RecoveryStatus.INDETERMINATE, None, None, None, None,
            (f"Anchor provider unavailable: {type(exc).__name__}.",), warnings,
        )

    if not history:
        return RecoveryResult(
            RecoveryStatus.INDETERMINATE, None, None,
            latest.checkpoint.event_count if latest else None, 0,
            ("No retained checkpoint history is available for this anchor.",), warnings,
        )

    history_check = verify_anchor_history(
        provider, anchor_id=anchor_id, authenticator=authenticator
    )
    if not history_check.valid or latest is None:
        return RecoveryResult(
            RecoveryStatus.INDETERMINATE, None, None,
            history_check.latest_event_count, None,
            history_check.issues or ("Anchor history has no usable latest checkpoint.",),
            warnings,
        )

    try:
        registry = import_registry(exported_registry)
    except (TypeError, ValueError) as exc:
        return RecoveryResult(
            RecoveryStatus.CORRUPT_SNAPSHOT, None, None,
            latest.checkpoint.event_count, None,
            (f"Transferred snapshot failed structural or chain verification: {exc}",),
            warnings,
        )

    snapshot_count = len(registry.events)
    snapshot_head = registry.head_sha256
    matching_indices = [
        index for index, signed in enumerate(history)
        if (
            signed.checkpoint.event_count == snapshot_count
            and signed.checkpoint.head_sha256 == snapshot_head
            and verify_transferred_registry(exported_registry, signed.checkpoint).valid
        )
    ]

    latest_checkpoint = latest.checkpoint
    if matching_indices and matching_indices[-1] < len(history) - 1:
        return RecoveryResult(
            RecoveryStatus.STALE_SNAPSHOT, snapshot_count, snapshot_head,
            latest_checkpoint.event_count, len(matching_indices),
            ("Snapshot matches an authentic earlier checkpoint but not the latest retained checkpoint.",),
            warnings,
        )

    if (
        snapshot_count > latest_checkpoint.event_count
        or (
            snapshot_count == latest_checkpoint.event_count
            and (
                snapshot_head != latest_checkpoint.head_sha256
                or not verify_transferred_registry(exported_registry, latest_checkpoint).valid
            )
        )
        or (
            snapshot_count < latest_checkpoint.event_count
            and not matching_indices
        )
    ):
        return RecoveryResult(
            RecoveryStatus.CONFLICTING_HISTORY, snapshot_count, snapshot_head,
            latest_checkpoint.event_count, len(matching_indices),
            ("Snapshot does not correspond to the latest checkpoint or any retained earlier checkpoint.",),
            warnings,
        )

    if not matching_indices or matching_indices[-1] != len(history) - 1:
        return RecoveryResult(
            RecoveryStatus.INDETERMINATE, snapshot_count, snapshot_head,
            latest_checkpoint.event_count, len(matching_indices),
            ("Snapshot could not be matched unambiguously to the latest retained checkpoint.",),
            warnings,
        )

    return RecoveryResult(
        RecoveryStatus.RECOVERED_CURRENT, snapshot_count, snapshot_head,
        latest_checkpoint.event_count, len(matching_indices), (), warnings,
    )
