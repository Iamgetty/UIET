"""STEP-067: compare three operational models of informational continuity.

The models are deliberately explicit about surviving information-bearing
dependencies. Successful reconstruction is not treated as carrier-free
existence or as evidence for UIET's ontological proposition.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Sequence


class MechanismClass(str, Enum):
    SHARED_REPRESENTATION = "SHARED_REPRESENTATION"
    SHARED_CORRESPONDENCE = "SHARED_CORRESPONDENCE"
    INDEPENDENT_RECONSTRUCTION = "INDEPENDENT_RECONSTRUCTION"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    CONTRADICTORY_EVIDENCE = "CONTRADICTORY_EVIDENCE"


@dataclass(frozen=True, slots=True)
class MechanismAssessment:
    classification: MechanismClass
    recovered_payload: bytes | None
    observer_recoveries: tuple[tuple[str, bytes | None], ...]
    dependencies: tuple[str, ...]
    limitations: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RepresentationFragment:
    observer_id: str
    representation_id: str
    offset: int
    data: bytes


@dataclass(frozen=True, slots=True)
class IdentityCorrespondence:
    observer_id: str
    identity_id: str
    target_ref: str


@dataclass(frozen=True, slots=True)
class BinaryConstraint:
    """One GF(2) equation: parity(coefficients & payload_bits) == value."""
    coefficients: int
    value: int


@dataclass(frozen=True, slots=True)
class ObserverConstraintSet:
    observer_id: str
    equations: tuple[BinaryConstraint, ...]


def assess_shared_representation(
    *, payload_length: int, fragments: Sequence[RepresentationFragment],
) -> MechanismAssessment:
    """Reconstruct collectively from distributed fragments of one representation."""
    if not isinstance(payload_length, int) or isinstance(payload_length, bool) or payload_length < 1:
        raise ValueError("Payload length must be a positive integer.")
    if not fragments or any(
        not item.observer_id.strip() or not item.representation_id.strip()
        or not isinstance(item.offset, int) or isinstance(item.offset, bool)
        or item.offset < 0 or not isinstance(item.data, bytes) or not item.data
        or item.offset + len(item.data) > payload_length
        for item in fragments
    ):
        return _empty(MechanismClass.INSUFFICIENT_EVIDENCE,
                      "Fragments are missing or malformed.")
    representation_ids = {item.representation_id for item in fragments}
    if len(representation_ids) != 1:
        return _empty(MechanismClass.CONTRADICTORY_EVIDENCE,
                      "Fragments do not identify one shared representation.")
    output = bytearray(payload_length)
    seen = bytearray(payload_length)
    for item in fragments:
        for index, byte in enumerate(item.data, item.offset):
            if seen[index] and output[index] != byte:
                return _empty(MechanismClass.CONTRADICTORY_EVIDENCE,
                              "Overlapping fragments disagree.")
            output[index] = byte
            seen[index] = 1
    if not all(seen):
        return _empty(MechanismClass.INSUFFICIENT_EVIDENCE,
                      "The observer group does not cover the complete representation.")
    payload = bytes(output)
    observers = tuple(sorted({item.observer_id for item in fragments}))
    return MechanismAssessment(
        MechanismClass.SHARED_REPRESENTATION, payload,
        tuple((observer, None) for observer in observers),
        (f"representation:{next(iter(representation_ids))}",),
        ("Recovery is collective: no individual observer is shown to possess the full payload.",
         "The fragments are themselves a distributed information-bearing representation.",
         "This is not storage-independent existence."),
    )


def assess_shared_correspondence(
    *, identity_id: str, correspondences: Sequence[IdentityCorrespondence],
    resolver_records: Mapping[str, bytes],
) -> MechanismAssessment:
    """Resolve multiple identity links through one explicitly retained resolver."""
    if not identity_id.strip() or not correspondences:
        return _empty(MechanismClass.INSUFFICIENT_EVIDENCE,
                      "An identity and at least one correspondence are required.")
    if any(not item.observer_id.strip() or item.identity_id != identity_id
           or not item.target_ref.strip() for item in correspondences):
        return _empty(MechanismClass.CONTRADICTORY_EVIDENCE,
                      "A correspondence is malformed or binds another identity.")
    targets = {item.target_ref for item in correspondences}
    if len(targets) != 1:
        return _empty(MechanismClass.CONTRADICTORY_EVIDENCE,
                      "Observers' identity links resolve to conflicting targets.")
    target = next(iter(targets))
    payload = resolver_records.get(target)
    if not isinstance(payload, bytes) or not payload:
        return _empty(MechanismClass.INSUFFICIENT_EVIDENCE,
                      "The shared correspondence exists, but its resolver payload is unavailable.")
    observers = tuple(sorted({item.observer_id for item in correspondences}))
    return MechanismAssessment(
        MechanismClass.SHARED_CORRESPONDENCE, payload,
        tuple((observer, payload) for observer in observers),
        (f"identity:{identity_id}", f"resolver:{target}"),
        ("The identity link is not the payload; the external resolver carries the payload.",
         "Resolver availability and integrity are necessary dependencies.",
         "This is not storage-independent existence."),
    )


def assess_independent_reconstruction(
    *, payload_bit_length: int,
    observer_constraints: Sequence[ObserverConstraintSet],
) -> MechanismAssessment:
    """Require each observer's own equations to uniquely determine the payload."""
    if (not isinstance(payload_bit_length, int) or isinstance(payload_bit_length, bool)
            or payload_bit_length < 1 or payload_bit_length > 4096
            or not observer_constraints):
        raise ValueError("A bit length from 1 to 4096 and observer constraints are required.")
    if any(not item.observer_id.strip() for item in observer_constraints):
        return _empty(MechanismClass.CONTRADICTORY_EVIDENCE,
                      "Observer identifiers must be non-empty.")
    if len({item.observer_id for item in observer_constraints}) != len(observer_constraints):
        return _empty(MechanismClass.CONTRADICTORY_EVIDENCE,
                      "Observer identifiers must be unique.")
    recoveries: list[tuple[str, bytes | None]] = []
    for item in observer_constraints:
        solved = _solve_unique(item.equations, payload_bit_length)
        if solved is None:
            recoveries.append((item.observer_id, None))
        else:
            recoveries.append((item.observer_id, _bits_to_bytes(solved, payload_bit_length)))
    successful = [value for _, value in recoveries if value is not None]
    if len(successful) != len(recoveries):
        return MechanismAssessment(
            MechanismClass.INSUFFICIENT_EVIDENCE, None, tuple(recoveries),
            tuple(f"constraints:{observer}" for observer, value in recoveries if value is not None),
            ("At least one observer's equations are inconsistent or underdetermined.",
             "No exact independent reconstruction is established for every observer."),
        )
    if len(set(successful)) != 1:
        return MechanismAssessment(
            MechanismClass.CONTRADICTORY_EVIDENCE, None, tuple(recoveries),
            tuple(f"constraints:{observer}" for observer, _ in recoveries),
            ("Observers independently recover different payloads.",),
        )
    payload = successful[0]
    return MechanismAssessment(
        MechanismClass.INDEPENDENT_RECONSTRUCTION, payload, tuple(recoveries),
        tuple(f"constraints:{observer}" for observer, _ in recoveries),
        ("Each observer's own constraint set uniquely determines the same payload.",
         "The constraints themselves carry enough information to determine the payload.",
         "This demonstrates reconstruction from distinct encodings, not absence of information-bearing state.",
         "The model does not establish a non-conventional or storage-free substrate."),
    )


def _solve_unique(equations: Sequence[BinaryConstraint], bit_length: int) -> int | None:
    if not equations:
        return None
    mask = (1 << bit_length) - 1
    rows: list[list[int]] = []
    for equation in equations:
        if (not isinstance(equation, BinaryConstraint)
            or not isinstance(equation.coefficients, int)
            or isinstance(equation.coefficients, bool)
            or equation.coefficients < 0 or equation.coefficients & ~mask
            or equation.value not in (0, 1)):
            return None
        rows.append([equation.coefficients, equation.value])
    pivot_row = 0
    pivots: list[int] = []
    for column in range(bit_length):
        selected = next((i for i in range(pivot_row, len(rows))
                         if (rows[i][0] >> column) & 1), None)
        if selected is None:
            continue
        rows[pivot_row], rows[selected] = rows[selected], rows[pivot_row]
        pivot_mask, pivot_value = rows[pivot_row]
        for index in range(len(rows)):
            if index != pivot_row and ((rows[index][0] >> column) & 1):
                rows[index][0] ^= pivot_mask
                rows[index][1] ^= pivot_value
        pivots.append(column)
        pivot_row += 1
        if pivot_row == len(rows):
            break
    if any(coefficients == 0 and value == 1 for coefficients, value in rows):
        return None
    if len(pivots) != bit_length:
        return None
    solution = 0
    for row_index, column in enumerate(pivots):
        if rows[row_index][1]:
            solution |= 1 << column
    return solution


def _bits_to_bytes(value: int, bit_length: int) -> bytes:
    byte_length = (bit_length + 7) // 8
    return value.to_bytes(byte_length, "little")


def _empty(classification: MechanismClass, limitation: str) -> MechanismAssessment:
    return MechanismAssessment(classification, None, (), (), (limitation,))
