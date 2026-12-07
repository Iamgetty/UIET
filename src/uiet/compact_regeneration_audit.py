"""STEP-078: compact regeneration schedules versus explicit transform history.

A deterministic HMAC-based schedule derives per-round XOR masks from a compact
seed and round index. The audit tests whether that compact dependency set is
sufficient to reverse a sequence without retaining each generated mask.
This is a synthetic model, not an encryption protocol.
"""
from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from enum import Enum


SCHEDULE_ID = "uiet.hmac-sha256-xor-schedule.v1"
_DOMAIN = b"UIET-STEP-078-REGENERATION-SCHEDULE\x00"


class RegenerationStatus(str, Enum):
    EXACT_RECOVERY = "EXACT_RECOVERY"
    RECOVERY_MISMATCH = "RECOVERY_MISMATCH"
    INSUFFICIENT_DEPENDENCY = "INSUFFICIENT_DEPENDENCY"
    UNSUPPORTED_SCHEDULE = "UNSUPPORTED_SCHEDULE"


@dataclass(frozen=True, slots=True)
class CompactSchedule:
    schedule_id: str
    seed: bytes
    rounds: int


@dataclass(frozen=True, slots=True)
class RegenerationAudit:
    status: RegenerationStatus
    recovered_payload: bytes | None
    exact_recovery: bool
    target_digest_sha256: str
    terminal_digest_sha256: str
    schedule_digest_sha256: str | None
    dependencies: tuple[str, ...]
    limitations: tuple[str, ...]


def _validate_payload(payload: bytes, name: str) -> None:
    if not isinstance(payload, bytes) or not payload:
        raise ValueError(f"{name} must be non-empty bytes.")


def _validate_schedule(schedule: CompactSchedule) -> str | None:
    if not isinstance(schedule, CompactSchedule):
        raise ValueError("schedule must be a CompactSchedule.")
    if schedule.schedule_id != SCHEDULE_ID:
        return "Unsupported schedule identifier."
    if not isinstance(schedule.seed, bytes) or len(schedule.seed) < 16:
        return "A seed of at least 16 bytes is required."
    if not isinstance(schedule.rounds, int) or isinstance(schedule.rounds, bool):
        return "Round count must be an integer."
    if schedule.rounds < 0 or schedule.rounds > 100_000:
        return "Round count is outside the supported bound."
    return None


def _mask(seed: bytes, round_index: int, length: int) -> bytes:
    output = bytearray()
    block_index = 0
    while len(output) < length:
        message = _DOMAIN + round_index.to_bytes(8, "big") + block_index.to_bytes(8, "big")
        output.extend(hmac.new(seed, message, hashlib.sha256).digest())
        block_index += 1
    return bytes(output[:length])


def regenerate_representation(payload: bytes, schedule: CompactSchedule) -> bytes:
    """Apply all deterministic round masks without storing individual masks."""
    _validate_payload(payload, "payload")
    problem = _validate_schedule(schedule)
    if problem:
        raise ValueError(problem)
    current = payload
    for index in range(schedule.rounds):
        mask = _mask(schedule.seed, index, len(current))
        current = bytes(left ^ right for left, right in zip(current, mask))
    return current


def recover_representation(terminal_payload: bytes, schedule: CompactSchedule) -> bytes:
    """Regenerate masks from the compact schedule and invert all rounds."""
    _validate_payload(terminal_payload, "terminal_payload")
    problem = _validate_schedule(schedule)
    if problem:
        raise ValueError(problem)
    current = terminal_payload
    for index in range(schedule.rounds - 1, -1, -1):
        mask = _mask(schedule.seed, index, len(current))
        current = bytes(left ^ right for left, right in zip(current, mask))
    return current


def audit_compact_regeneration(
    *, target_payload: bytes, terminal_payload: bytes, schedule: CompactSchedule,
) -> RegenerationAudit:
    _validate_payload(target_payload, "target_payload")
    _validate_payload(terminal_payload, "terminal_payload")
    target_digest = hashlib.sha256(target_payload).hexdigest()
    terminal_digest = hashlib.sha256(terminal_payload).hexdigest()
    dependencies = ("target payload bytes", "terminal payload bytes",
                    "schedule identifier", "seed bytes", "round count")
    limitations = (
        "The HMAC seed, schedule identifier, and round count are information-bearing dependencies.",
        "A compact schedule replaces explicit per-round masks; it does not eliminate the information needed to regenerate them.",
        "The HMAC construction is used as a deterministic pseudorandom schedule in a synthetic audit, not as a reviewed encryption or key-management protocol.",
        "The audit assumes the supplied schedule is the intended schedule; it does not discover unknown schedules or prove exhaustive absence of alternate state.",
        "No physical erasure, distributed execution, trusted custody, carrier-free persistence, or storage-independent existence is tested.",
    )
    problem = _validate_schedule(schedule)
    if problem:
        status = (RegenerationStatus.UNSUPPORTED_SCHEDULE
                  if isinstance(schedule, CompactSchedule)
                  and schedule.schedule_id != SCHEDULE_ID
                  else RegenerationStatus.INSUFFICIENT_DEPENDENCY)
        return RegenerationAudit(status, None, False, target_digest, terminal_digest,
                                 None, dependencies, (problem, *limitations))
    recovered = recover_representation(terminal_payload, schedule)
    generated = regenerate_representation(target_payload, schedule)
    schedule_material = (
        schedule.schedule_id.encode("utf-8") + b"\x00" + schedule.seed
        + schedule.rounds.to_bytes(8, "big")
    )
    schedule_digest = hashlib.sha256(schedule_material).hexdigest()
    exact = recovered == target_payload and generated == terminal_payload
    return RegenerationAudit(
        RegenerationStatus.EXACT_RECOVERY if exact else RegenerationStatus.RECOVERY_MISMATCH,
        recovered, exact, target_digest, terminal_digest, schedule_digest,
        dependencies, limitations,
    )
