"""Controlled dependency-ablation harness for UIET STEP-023.

This harness distinguishes recovery of bytes from identity-specific
addressability. It uses a conventional reversible chain and reports ABSTAIN
when required recovery inputs are missing. It does not test carrier-free
existence or run the primary blinded experiment.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
import hashlib
import hmac
from typing import Mapping

from uiet.dynamic_binary import _keystream


class RecoveryStatus(str, Enum):
    RECOVERED = "RECOVERED"
    ABSTAIN = "ABSTAIN"


@dataclass(frozen=True)
class RecoveryRecord:
    identity: str | None
    representation: bytes | None
    key: bytes | None
    nonce_seed: bytes | None
    generation: int | None


@dataclass(frozen=True)
class AblationResult:
    intervention: str
    recovery_status: RecoveryStatus
    recovered_information: bytes | None
    identity_addressable: bool
    explanation: str


def _nonce_for(key: bytes, seed: bytes, generation: int) -> bytes:
    return hmac.new(
        key, seed + generation.to_bytes(8, "big"), hashlib.sha256
    ).digest()[:16]


def recover(record: RecoveryRecord) -> bytes:
    """Recover original bytes or raise ValueError for a missing dependency."""
    if record.representation is None:
        raise ValueError("current representation is missing")
    if record.key is None:
        raise ValueError("transformation key is missing")
    if record.nonce_seed is None:
        raise ValueError("nonce seed is missing")
    if record.generation is None:
        raise ValueError("generation count is missing")
    if record.generation < 0:
        raise ValueError("generation count cannot be negative")

    value = bytes(record.representation)
    for generation in range(record.generation, 0, -1):
        stream = _keystream(
            record.key,
            _nonce_for(record.key, record.nonce_seed, generation),
            len(value),
        )
        value = bytes(a ^ b for a, b in zip(value, stream))
    return value


def address_identity(
    directory: Mapping[str, RecoveryRecord], identity: str | None
) -> RecoveryRecord | None:
    """Resolve an identity to its record; no fuzzy or content-based fallback."""
    if not identity:
        return None
    return directory.get(identity)


def evaluate_ablation(
    baseline: RecoveryRecord,
    directory: Mapping[str, RecoveryRecord],
    *,
    intervention: str,
    remove: tuple[str, ...] = (),
) -> AblationResult:
    """Remove named components in an isolated record copy and evaluate both tasks."""
    allowed = {"representation", "key", "nonce_seed", "generation", "identity"}
    unknown = set(remove) - allowed
    if unknown:
        raise ValueError(f"unknown ablation components: {sorted(unknown)}")
    changes = {name: None for name in remove}
    candidate = replace(baseline, **changes)
    addressed = address_identity(directory, candidate.identity)
    try:
        value = recover(candidate)
    except ValueError as exc:
        return AblationResult(
            intervention=intervention,
            recovery_status=RecoveryStatus.ABSTAIN,
            recovered_information=None,
            identity_addressable=addressed is not None,
            explanation=str(exc),
        )
    return AblationResult(
        intervention=intervention,
        recovery_status=RecoveryStatus.RECOVERED,
        recovered_information=value,
        identity_addressable=addressed is not None,
        explanation=(
            "bytes recovered; identity association remains addressable"
            if addressed is not None
            else "bytes recovered, but identity association is not addressable"
        ),
    )


def run_standard_ablation_suite(
    baseline: RecoveryRecord,
) -> tuple[AblationResult, ...]:
    """Run one-at-a-time removals plus intact control.

    The directory is the explicit identity-to-record mapping. Removing the
    identity field tests association/addressability separately from byte
    recovery. The directory itself is not silently recreated.
    """
    directory = (
        {baseline.identity: baseline} if baseline.identity is not None else {}
    )
    cases = (
        ("INTACT", ()),
        ("REMOVE_CURRENT_REPRESENTATION", ("representation",)),
        ("REMOVE_KEY", ("key",)),
        ("REMOVE_NONCE_SEED", ("nonce_seed",)),
        ("REMOVE_GENERATION_COUNT", ("generation",)),
        ("REMOVE_IDENTITY_LABEL", ("identity",)),
    )
    return tuple(
        evaluate_ablation(
            baseline, directory, intervention=name, remove=removed
        )
        for name, removed in cases
    )
