"""Millisecond-step dynamic binary persistence reference model.

This is an intentionally conventional control: ciphertext, nonce, key, and
current logical location are explicit information-bearing state. It tests
representation turnover; it does not implement storage-independent existence.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
from typing import Final

LOCATIONS: Final[tuple[str, ...]] = ("A", "B", "C", "D", "E", "F")


class RepresentationError(ValueError):
    """Raised when a representation cannot be decoded or validated."""


@dataclass(frozen=True)
class BinarySnapshot:
    identity: str
    generation: int
    location: str
    nonce: bytes
    representation: bytes

    @property
    def bit_string(self) -> str:
        return "".join(f"{byte:08b}" for byte in self.representation)


def _keystream(key: bytes, nonce: bytes, length: int) -> bytes:
    """Derive a deterministic XOR stream using HMAC-SHA256 counter blocks."""
    if not key:
        raise ValueError("key must not be empty")
    output = bytearray()
    counter = 0
    while len(output) < length:
        block = hmac.new(
            key, nonce + counter.to_bytes(8, "big"), hashlib.sha256
        ).digest()
        output.extend(block)
        counter += 1
    return bytes(output[:length])


def _xor(left: bytes, right: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(left, right))


class DynamicBinaryModel:
    """One-current-representation model with millisecond logical ticks.

    The key is deliberately held by this object. The identity-to-current-state
    mapping, nonce, ciphertext, and key are all conventional continuity
    dependencies and must be treated as such in research interpretation.
    """

    def __init__(
        self, identity: str, information: bytes, key: bytes, *, nonce_seed: bytes
    ) -> None:
        if not identity:
            raise ValueError("identity must not be empty")
        if not information:
            raise ValueError("information must not be empty")
        if len(key) < 16:
            raise ValueError("key must contain at least 16 bytes")
        if len(nonce_seed) < 8:
            raise ValueError("nonce_seed must contain at least 8 bytes")
        self._identity = identity
        self._key = bytes(key)
        self._information_length = len(information)
        self._generation = 0
        self._location_index = 0
        self._nonce_seed = bytes(nonce_seed)
        self._snapshot = self._encode(information, self._nonce_for(0), 0)

    def _nonce_for(self, generation: int) -> bytes:
        return hmac.new(
            self._key,
            self._nonce_seed + generation.to_bytes(8, "big"),
            hashlib.sha256,
        ).digest()[:16]

    def _encode(self, information: bytes, nonce: bytes, generation: int) -> BinarySnapshot:
        stream = _keystream(self._key, nonce, len(information))
        return BinarySnapshot(
            identity=self._identity,
            generation=generation,
            location=LOCATIONS[self._location_index],
            nonce=nonce,
            representation=_xor(information, stream),
        )

    def read(self) -> bytes:
        """Recover information from the current ciphertext and key."""
        state = self._snapshot
        stream = _keystream(self._key, state.nonce, len(state.representation))
        information = _xor(state.representation, stream)
        if len(information) != self._information_length:
            raise RepresentationError("decoded information length mismatch")
        return information

    def tick(self) -> BinarySnapshot:
        """Advance exactly one logical millisecond and replace the state."""
        information = self.read()
        next_generation = self._generation + 1
        self._location_index = (self._location_index + 1) % len(LOCATIONS)
        next_state = self._encode(
            information, self._nonce_for(next_generation), next_generation
        )
        if next_state.representation == self._snapshot.representation:
            raise RepresentationError("representation did not change")
        self._generation = next_generation
        self._snapshot = next_state
        return self.snapshot()

    def snapshot(self) -> BinarySnapshot:
        """Return an immutable copy of the current representation metadata."""
        state = self._snapshot
        return BinarySnapshot(
            identity=state.identity,
            generation=state.generation,
            location=state.location,
            nonce=bytes(state.nonce),
            representation=bytes(state.representation),
        )

    @property
    def identity(self) -> str:
        return self._identity

    @property
    def generation(self) -> int:
        return self._generation
