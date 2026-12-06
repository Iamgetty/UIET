"""Explicit correspondence ledger for UIET STEP-025.

This is a conventional, in-memory relational control. It tests whether the
software model keeps identity-to-information associations distinct when
payloads are equal, and makes reassignment/branching explicit. It is not a
storage-independent correspondence mechanism.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class Correspondence:
    correspondence_id: str
    identity: str
    information: bytes
    revision: int
    parent_correspondence_id: str | None = None


class CorrespondenceLedger:
    """In-memory identity/correspondence model with explicit bindings.

    The identity index and correspondence records are ordinary information-
    bearing state. Keeping them separate makes the relationship inspectable;
    it does not make the relationship independent of representation.
    """

    def __init__(self) -> None:
        self._by_identity: dict[str, str] = {}
        self._correspondences: dict[str, Correspondence] = {}
        self._next_id = 1

    def _new_id(self) -> str:
        value = f"corr-{self._next_id:08d}"
        self._next_id += 1
        return value

    def associate(self, identity: str, information: bytes) -> Correspondence:
        if not identity:
            raise ValueError("identity must not be empty")
        if not isinstance(information, bytes) or not information:
            raise ValueError("information must be non-empty bytes")
        if identity in self._by_identity:
            raise ValueError("identity already has an active correspondence")
        correspondence_id = self._new_id()
        item = Correspondence(correspondence_id, identity, bytes(information), 0)
        self._correspondences[correspondence_id] = item
        self._by_identity[identity] = correspondence_id
        return item

    def resolve(self, identity: str) -> Correspondence | None:
        correspondence_id = self._by_identity.get(identity)
        if correspondence_id is None:
            return None
        item = self._correspondences[correspondence_id]
        return Correspondence(
            correspondence_id=item.correspondence_id,
            identity=identity,
            information=item.information,
            revision=item.revision,
            parent_correspondence_id=item.parent_correspondence_id,
        )

    def evolve(self, identity: str, information: bytes) -> Correspondence:
        if not isinstance(information, bytes) or not information:
            raise ValueError("information must be non-empty bytes")
        current = self.resolve(identity)
        if current is None:
            raise KeyError("identity has no active correspondence")
        updated = Correspondence(
            correspondence_id=current.correspondence_id,
            identity=current.identity,
            information=bytes(information),
            revision=current.revision + 1,
            parent_correspondence_id=current.parent_correspondence_id,
        )
        self._correspondences[current.correspondence_id] = updated
        return updated

    def unbind(self, identity: str) -> Correspondence | None:
        """Remove identity addressability while retaining the relation record."""
        correspondence_id = self._by_identity.pop(identity, None)
        if correspondence_id is None:
            return None
        return self._correspondences[correspondence_id]

    def bind_existing(self, identity: str, correspondence_id: str) -> Correspondence:
        """Explicitly bind an identity to an existing correspondence record."""
        if not identity:
            raise ValueError("identity must not be empty")
        if identity in self._by_identity:
            raise ValueError("identity already has an active correspondence")
        item = self._correspondences.get(correspondence_id)
        if item is None:
            raise KeyError("unknown correspondence")
        bound = Correspondence(
            correspondence_id=item.correspondence_id,
            identity=identity,
            information=item.information,
            revision=item.revision,
            parent_correspondence_id=item.parent_correspondence_id,
        )
        self._by_identity[identity] = correspondence_id
        return bound

    def branch(self, source_identity: str, new_identity: str) -> Correspondence:
        """Create a distinct successor record linked to its source record."""
        if not new_identity:
            raise ValueError("new identity must not be empty")
        if new_identity in self._by_identity:
            raise ValueError("new identity already has an active correspondence")
        source = self.resolve(source_identity)
        if source is None:
            raise KeyError("source identity has no active correspondence")
        child_id = self._new_id()
        child = Correspondence(
            correspondence_id=child_id,
            identity=new_identity,
            information=source.information,
            revision=0,
            parent_correspondence_id=source.correspondence_id,
        )
        self._correspondences[child_id] = child
        self._by_identity[new_identity] = child_id
        return child

    def correspondence_record(self, correspondence_id: str) -> Correspondence | None:
        return self._correspondences.get(correspondence_id)

    @property
    def active_identity_count(self) -> int:
        return len(self._by_identity)

    @property
    def retained_correspondence_count(self) -> int:
        return len(self._correspondences)

    @property
    def declared_dependencies(self) -> tuple[str, ...]:
        return (
            "identity_to_correspondence_index",
            "correspondence_records",
            "process_memory",
            "program_implementation",
        )

    def snapshot(self) -> Mapping[str, Correspondence]:
        """Return a detached read-only snapshot of retained correspondence."""
        from types import MappingProxyType

        return MappingProxyType(dict(self._correspondences))
