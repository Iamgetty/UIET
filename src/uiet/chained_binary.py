"""Chained binary regeneration reference model for UIET STEP-022.

Each generation is derived directly from the preceding binary representation.
Only the current representation is retained by the model. Recovery reverses
the transformation chain using the declared key, seed, and generation count.

This is a conventional reversible-transform control, not carrier-free storage.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac

from uiet.dynamic_binary import LOCATIONS, _keystream


class ChainRecoveryError(ValueError):
    """Raised when the declared chain cannot be reversed."""


@dataclass(frozen=True)
class ChainSnapshot:
    identity: str
    generation: int
    location: str
    representation: bytes

    @property
    def bit_string(self) -> str:
        return "".join(f"{byte:08b}" for byte in self.representation)


class ChainedBinaryModel:
    """Reversible chain that transforms representation-to-representation.

    Retained continuity dependencies: current representation, key, nonce
    seed, generation counter, identity, and transformation implementation.
    Historical representations are not retained.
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
        self._nonce_seed = bytes(nonce_seed)
        self._generation = 0
        self._location_index = 0
        self._current = bytes(information)

    def _nonce_for(self, generation: int) -> bytes:
        return hmac.new(
            self._key,
            self._nonce_seed + generation.to_bytes(8, "big"),
            hashlib.sha256,
        ).digest()[:16]

    def tick(self) -> ChainSnapshot:
        """Transform the current representation directly into its successor."""
        next_generation = self._generation + 1
        stream = _keystream(
            self._key, self._nonce_for(next_generation), len(self._current)
        )
        successor = bytes(a ^ b for a, b in zip(self._current, stream))
        if successor == self._current:
            raise ChainRecoveryError("successor representation did not change")
        self._current = successor
        self._generation = next_generation
        self._location_index = (self._location_index + 1) % len(LOCATIONS)
        return self.snapshot()

    def read(self) -> bytes:
        """Reverse every generation to recover the initial information."""
        recovered = self._current
        for generation in range(self._generation, 0, -1):
            stream = _keystream(
                self._key, self._nonce_for(generation), len(recovered)
            )
            recovered = bytes(a ^ b for a, b in zip(recovered, stream))
        return recovered

    def snapshot(self) -> ChainSnapshot:
        return ChainSnapshot(
            identity=self._identity,
            generation=self._generation,
            location=LOCATIONS[self._location_index],
            representation=bytes(self._current),
        )

    @property
    def generation(self) -> int:
        return self._generation

    @property
    def retained_representation_count(self) -> int:
        """The model retains exactly one active representation."""
        return 1
