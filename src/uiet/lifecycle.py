"""Explicit software lifecycle model for identity and information relationships.

This is an in-memory state-transition reference model. Its event history is
ordinary process-local state and does not demonstrate storage-independent
continuity or an independently persistent correspondence.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from enum import Enum
from typing import Any
from uuid import uuid4


class LifecycleError(Exception):
    """Base class for invalid lifecycle operations."""


class UnknownIdentity(LifecycleError):
    pass


class UnknownRelationship(LifecycleError):
    pass


class InvalidTransition(LifecycleError):
    pass


class RelationshipStatus(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    REVOKED = "revoked"


@dataclass(frozen=True, slots=True)
class IdentityRecord:
    identity_id: str
    created_sequence: int


@dataclass(frozen=True, slots=True)
class RelationshipRecord:
    relationship_id: str
    identity_id: str
    information: Any
    status: RelationshipStatus
    revision: int
    created_sequence: int
    changed_sequence: int


@dataclass(frozen=True, slots=True)
class LifecycleEvent:
    sequence: int
    event_type: str
    identity_id: str
    relationship_id: str | None
    revision: int | None


class IdentityRelationshipLifecycle:
    """Model identity and relationship lifecycle as separate state machines.

    The event list and dictionaries are conventional in-memory representations.
    The model intentionally makes no claim about what exists outside them.
    """

    def __init__(self) -> None:
        self._sequence = 0
        self._identities: dict[str, IdentityRecord] = {}
        self._relationships: dict[str, RelationshipRecord] = {}
        self._events: list[LifecycleEvent] = []

    def _record(
        self,
        event_type: str,
        identity_id: str,
        relationship_id: str | None = None,
        revision: int | None = None,
    ) -> int:
        self._sequence += 1
        self._events.append(
            LifecycleEvent(
                sequence=self._sequence,
                event_type=event_type,
                identity_id=identity_id,
                relationship_id=relationship_id,
                revision=revision,
            )
        )
        return self._sequence

    def create_identity(self) -> IdentityRecord:
        identity_id = str(uuid4())
        sequence = self._record("identity_created", identity_id)
        record = IdentityRecord(identity_id, sequence)
        self._identities[identity_id] = record
        return record

    def recognize_identity(self, identity_id: str) -> IdentityRecord:
        try:
            return self._identities[identity_id]
        except KeyError as exc:
            raise UnknownIdentity(identity_id) from exc

    def create_relationship(self, identity_id: str, information: Any) -> RelationshipRecord:
        self.recognize_identity(identity_id)
        relationship_id = str(uuid4())
        sequence = self._record("relationship_created", identity_id, relationship_id, 1)
        record = RelationshipRecord(
            relationship_id=relationship_id,
            identity_id=identity_id,
            information=deepcopy(information),
            status=RelationshipStatus.ACTIVE,
            revision=1,
            created_sequence=sequence,
            changed_sequence=sequence,
        )
        self._relationships[relationship_id] = record
        return record

    def get_relationship(self, relationship_id: str) -> RelationshipRecord:
        try:
            return self._relationships[relationship_id]
        except KeyError as exc:
            raise UnknownRelationship(relationship_id) from exc

    def evolve_information(self, relationship_id: str, information: Any) -> RelationshipRecord:
        current = self.get_relationship(relationship_id)
        if current.status is not RelationshipStatus.ACTIVE:
            raise InvalidTransition("Only an active relationship can be evolved.")
        revision = current.revision + 1
        sequence = self._record(
            "information_evolved", current.identity_id, relationship_id, revision
        )
        updated = RelationshipRecord(
            relationship_id=current.relationship_id,
            identity_id=current.identity_id,
            information=deepcopy(information),
            status=current.status,
            revision=revision,
            created_sequence=current.created_sequence,
            changed_sequence=sequence,
        )
        self._relationships[relationship_id] = updated
        return updated

    def suspend_relationship(self, relationship_id: str) -> RelationshipRecord:
        current = self.get_relationship(relationship_id)
        if current.status is not RelationshipStatus.ACTIVE:
            raise InvalidTransition("Only an active relationship can be suspended.")
        return self._change_status(current, RelationshipStatus.SUSPENDED, "relationship_suspended")

    def reinstate_relationship(self, relationship_id: str) -> RelationshipRecord:
        current = self.get_relationship(relationship_id)
        if current.status is not RelationshipStatus.SUSPENDED:
            raise InvalidTransition("Only a suspended relationship can be reinstated.")
        return self._change_status(current, RelationshipStatus.ACTIVE, "relationship_reinstated")

    def revoke_relationship(self, relationship_id: str) -> RelationshipRecord:
        current = self.get_relationship(relationship_id)
        if current.status is RelationshipStatus.REVOKED:
            raise InvalidTransition("A revoked relationship cannot be revoked again.")
        return self._change_status(current, RelationshipStatus.REVOKED, "relationship_revoked")

    def _change_status(
        self,
        current: RelationshipRecord,
        status: RelationshipStatus,
        event_type: str,
    ) -> RelationshipRecord:
        sequence = self._record(
            event_type, current.identity_id, current.relationship_id, current.revision
        )
        updated = RelationshipRecord(
            relationship_id=current.relationship_id,
            identity_id=current.identity_id,
            information=deepcopy(current.information),
            status=status,
            revision=current.revision,
            created_sequence=current.created_sequence,
            changed_sequence=sequence,
        )
        self._relationships[current.relationship_id] = updated
        return updated

    def manifest(self, identity_id: str, relationship_id: str) -> Any:
        self.recognize_identity(identity_id)
        relationship = self.get_relationship(relationship_id)
        if relationship.identity_id != identity_id:
            raise InvalidTransition("Identity does not correspond to this relationship.")
        if relationship.status is not RelationshipStatus.ACTIVE:
            raise InvalidTransition("Only active relationships can be manifested.")
        return deepcopy(relationship.information)

    def events(self) -> tuple[LifecycleEvent, ...]:
        return tuple(self._events)

    def relationships_for(self, identity_id: str) -> tuple[RelationshipRecord, ...]:
        self.recognize_identity(identity_id)
        return tuple(
            relationship
            for relationship in self._relationships.values()
            if relationship.identity_id == identity_id
        )
