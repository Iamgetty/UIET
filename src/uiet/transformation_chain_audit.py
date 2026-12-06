"""STEP-077: audit continuity across changing binary representations.

The model verifies a declared sequence of reversible byte transformations.
It makes each transformation parameter and intermediate digest explicit so
that hidden dependencies can be tested rather than treated as free.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
from typing import Sequence


class TransformOperation(str, Enum):
    XOR = "xor"
    ROTATE_LEFT = "rotate_left"
    REVERSE = "reverse"


class ChainStatus(str, Enum):
    VERIFIED_RECOVERY = "VERIFIED_RECOVERY"
    INVALID_CHAIN = "INVALID_CHAIN"
    INSUFFICIENT_DEPENDENCY = "INSUFFICIENT_DEPENDENCY"


@dataclass(frozen=True, slots=True)
class TransformationInstruction:
    stage_id: str
    operation: TransformOperation
    parameter: bytes | int | None = None


@dataclass(frozen=True, slots=True)
class TransformationStage:
    stage_id: str
    operation: TransformOperation
    parameter: bytes | int | None
    output_digest_sha256: str


@dataclass(frozen=True, slots=True)
class TransformationChainAudit:
    status: ChainStatus
    recovered_payload: bytes | None
    exact_initial_recovery: bool
    verified_stage_ids: tuple[str, ...]
    initial_digest_sha256: str
    terminal_digest_sha256: str
    dependencies: tuple[str, ...]
    limitations: tuple[str, ...]


def build_transformation_chain(
    *, initial_payload: bytes,
    instructions: Sequence[TransformationInstruction],
) -> tuple[tuple[TransformationStage, ...], bytes]:
    """Create stage digests and terminal bytes for a declared forward chain."""
    _validate_payload(initial_payload, "initial_payload")
    _validate_instruction_ids(instructions)
    current = initial_payload
    stages: list[TransformationStage] = []
    for instruction in instructions:
        current = _apply(current, instruction.operation, instruction.parameter)
        stages.append(TransformationStage(
            instruction.stage_id, instruction.operation, instruction.parameter,
            sha256(current).hexdigest(),
        ))
    return tuple(stages), current


def audit_transformation_chain(
    *, initial_payload: bytes,
    stages: Sequence[TransformationStage],
    terminal_payload: bytes,
) -> TransformationChainAudit:
    """Verify forward continuity and invert the terminal representation."""
    _validate_payload(initial_payload, "initial_payload")
    _validate_payload(terminal_payload, "terminal_payload")
    if any(not isinstance(item, TransformationStage) for item in stages):
        raise ValueError("Stages must be TransformationStage instances.")
    ids = [item.stage_id for item in stages]
    if any(not isinstance(value, str) or not value.strip() for value in ids):
        raise ValueError("Stage identifiers must be non-empty strings.")
    if len(ids) != len(set(ids)):
        raise ValueError("Stage identifiers must be unique.")

    dependencies = ["initial payload bytes", "terminal payload bytes"]
    current = initial_payload
    verified: list[str] = []
    for stage in stages:
        dependencies.extend((f"operation:{stage.stage_id}", f"output-digest:{stage.stage_id}"))
        if stage.operation is TransformOperation.XOR:
            dependencies.append(f"xor-key:{stage.stage_id}")
            if not isinstance(stage.parameter, bytes) or not stage.parameter:
                return _result(ChainStatus.INSUFFICIENT_DEPENDENCY, None, False,
                               verified, initial_payload, terminal_payload,
                               dependencies, "A required XOR key is absent or invalid.")
        elif stage.operation is TransformOperation.ROTATE_LEFT:
            dependencies.append(f"rotation-amount:{stage.stage_id}")
            if (not isinstance(stage.parameter, int) or isinstance(stage.parameter, bool)
                    or stage.parameter < 0):
                return _result(ChainStatus.INSUFFICIENT_DEPENDENCY, None, False,
                               verified, initial_payload, terminal_payload,
                               dependencies, "A required rotation amount is absent or invalid.")
        elif stage.operation is TransformOperation.REVERSE:
            if stage.parameter is not None:
                return _result(ChainStatus.INVALID_CHAIN, None, False, verified,
                               initial_payload, terminal_payload, dependencies,
                               "Reverse stages must not carry a parameter.")
        else:
            return _result(ChainStatus.INVALID_CHAIN, None, False, verified,
                           initial_payload, terminal_payload, dependencies,
                           "The chain contains an unsupported transformation.")
        if not _valid_digest(stage.output_digest_sha256):
            return _result(ChainStatus.INVALID_CHAIN, None, False, verified,
                           initial_payload, terminal_payload, dependencies,
                           "A stage output digest is malformed.")
        current = _apply(current, stage.operation, stage.parameter)
        if sha256(current).hexdigest() != stage.output_digest_sha256:
            return _result(ChainStatus.INVALID_CHAIN, None, False, verified,
                           initial_payload, terminal_payload, dependencies,
                           f"Stage {stage.stage_id} output does not match its committed digest.")
        verified.append(stage.stage_id)

    if current != terminal_payload:
        return _result(ChainStatus.INVALID_CHAIN, None, False, verified,
                       initial_payload, terminal_payload, dependencies,
                       "Computed chain output does not equal the supplied terminal representation.")

    recovered = terminal_payload
    for stage in reversed(stages):
        recovered = _invert(recovered, stage.operation, stage.parameter)
    exact = recovered == initial_payload
    if not exact:
        return _result(ChainStatus.INVALID_CHAIN, recovered, False, verified,
                       initial_payload, terminal_payload, dependencies,
                       "Inverse transformations did not recover the exact initial bytes.")
    return _result(ChainStatus.VERIFIED_RECOVERY, recovered, True, verified,
                   initial_payload, terminal_payload, dependencies,
                   "Recovery depends on the complete declared transformation sequence and its parameters.")


def _apply(payload: bytes, operation: TransformOperation, parameter: bytes | int | None) -> bytes:
    if operation is TransformOperation.XOR:
        if not isinstance(parameter, bytes) or not parameter:
            raise ValueError("XOR requires a non-empty byte key.")
        return bytes(value ^ parameter[index % len(parameter)]
                     for index, value in enumerate(payload))
    if operation is TransformOperation.ROTATE_LEFT:
        if not isinstance(parameter, int) or isinstance(parameter, bool) or parameter < 0:
            raise ValueError("Rotation requires a non-negative integer.")
        amount = parameter % len(payload)
        return payload[amount:] + payload[:amount]
    if operation is TransformOperation.REVERSE:
        if parameter is not None:
            raise ValueError("Reverse does not accept a parameter.")
        return payload[::-1]
    raise ValueError("Unsupported transformation operation.")


def _invert(payload: bytes, operation: TransformOperation, parameter: bytes | int | None) -> bytes:
    if operation is TransformOperation.XOR:
        return _apply(payload, operation, parameter)
    if operation is TransformOperation.ROTATE_LEFT:
        amount = parameter % len(payload)
        return payload[-amount:] + payload[:-amount] if amount else payload
    if operation is TransformOperation.REVERSE:
        return payload[::-1]
    raise ValueError("Unsupported transformation operation.")


def _validate_payload(payload: bytes, name: str) -> None:
    if not isinstance(payload, bytes) or not payload:
        raise ValueError(f"{name} must be non-empty bytes.")


def _validate_instruction_ids(instructions: Sequence[TransformationInstruction]) -> None:
    if any(not isinstance(item, TransformationInstruction) for item in instructions):
        raise ValueError("Instructions must be TransformationInstruction instances.")
    ids = [item.stage_id for item in instructions]
    if any(not isinstance(value, str) or not value.strip() for value in ids):
        raise ValueError("Stage identifiers must be non-empty strings.")
    if len(ids) != len(set(ids)):
        raise ValueError("Stage identifiers must be unique.")


def _valid_digest(value: str) -> bool:
    if not isinstance(value, str) or len(value) != 64:
        return False
    try:
        bytes.fromhex(value)
    except ValueError:
        return False
    return value == value.lower()


def _result(status, recovered, exact, verified, initial, terminal, dependencies, reason):
    return TransformationChainAudit(
        status, recovered, exact, tuple(verified),
        sha256(initial).hexdigest(), sha256(terminal).hexdigest(),
        tuple(dict.fromkeys(dependencies)),
        (
            reason,
            "Intermediate SHA-256 digests detect changes relative to this declared chain; they are not trusted timestamps or proof of external custody.",
            "The model treats keys, operation metadata, digests, initial bytes and terminal bytes as information-bearing dependencies.",
            "A valid chain demonstrates reversible recovery within this finite software model, not carrier-free or storage-independent existence.",
            "No physical erasure, unknown-transform discovery, external system test, or primary blinded trial is performed.",
        ),
    )
