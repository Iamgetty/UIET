"""A minimal, explicitly in-memory UIET reference engine.

This module models identity, association, authorization, evolution, and
manifestation as separate operations. It does not implement or prove
storage-independent information existence.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Literal
from uuid import uuid4

Permission = Literal["read", "write"]


class UIETError(Exception):
    """Base exception for the UIET research engine."""


class IdentityNotFound(UIETError):
    """Raised when an identity is not registered in this engine."""


class AssociationNotFound(UIETError):
    """Raised when an information association is not known."""


class AccessDenied(UIETError):
    """Raised when an operation is not authorized."""


@dataclass(frozen=True, slots=True)
class Identity:
    """An identity used to address associations in an experiment."""

    identity_id: str
    label: str | None = None


@dataclass(frozen=True, slots=True)
class InformationAssociation:
    """Public metadata for an identity-to-information relationship."""

    association_id: str
    owner_identity_id: str
    revision: int


@dataclass(slots=True)
class _AssociationState:
    association_id: str
    owner_identity_id: str
    information: Any
    revision: int = 1


class UIETEngine:
    """In-memory reference implementation of the initial UIET operations.

    All state is process-local. Restarting the process destroys identities,
    associations, and grants. This is a test harness, not a storage-free system.
    """

    def __init__(self) -> None:
        self._identities: dict[str, Identity] = {}
        self._associations: dict[str, _AssociationState] = {}
        self._grants: dict[tuple[str, str], set[Permission]] = {}

    def create_identity(self, label: str | None = None) -> Identity:
        """Create an identity independently of any information association."""
        identity = Identity(identity_id=str(uuid4()), label=label)
        self._identities[identity.identity_id] = identity
        return identity

    def recognize(self, identity_id: str) -> Identity:
        """Recognize a registered identity without granting data access."""
        identity = self._identities.get(identity_id)
        if identity is None:
            raise IdentityNotFound(f"Unknown identity: {identity_id}")
        return identity

    def establish_association(
        self, identity_id: str, information: Any
    ) -> InformationAssociation:
        """Associate an information value with an existing identity."""
        self.recognize(identity_id)
        association_id = str(uuid4())
        self._associations[association_id] = _AssociationState(
            association_id=association_id,
            owner_identity_id=identity_id,
            information=deepcopy(information),
        )
        self._grants[(identity_id, association_id)] = {"read", "write"}
        return self.describe_association(association_id)

    def describe_association(self, association_id: str) -> InformationAssociation:
        """Return association metadata, never the associated information."""
        state = self._associations.get(association_id)
        if state is None:
            raise AssociationNotFound(f"Unknown association: {association_id}")
        return InformationAssociation(
            association_id=state.association_id,
            owner_identity_id=state.owner_identity_id,
            revision=state.revision,
        )

    def grant_access(
        self,
        owner_identity_id: str,
        recipient_identity_id: str,
        association_id: str,
        permission: Permission,
    ) -> None:
        """Grant read or write access to another recognized identity."""
        if permission not in ("read", "write"):
            raise ValueError("Permission must be 'read' or 'write'.")
        self.recognize(owner_identity_id)
        self.recognize(recipient_identity_id)
        state = self._associations.get(association_id)
        if state is None:
            raise AssociationNotFound(f"Unknown association: {association_id}")
        if state.owner_identity_id != owner_identity_id:
            raise AccessDenied("Only the association owner can grant access.")
        self._grants.setdefault((recipient_identity_id, association_id), set()).add(
            permission
        )

    def authorize(
        self, identity_id: str, association_id: str, permission: Permission
    ) -> bool:
        """Check permission separately from identity recognition."""
        self.recognize(identity_id)
        if permission not in ("read", "write"):
            raise ValueError("Permission must be 'read' or 'write'.")
        if association_id not in self._associations:
            raise AssociationNotFound(f"Unknown association: {association_id}")
        return permission in self._grants.get((identity_id, association_id), set())

    def evolve_information(
        self, identity_id: str, association_id: str, new_information: Any
    ) -> InformationAssociation:
        """Replace an information value while preserving association identity."""
        if not self.authorize(identity_id, association_id, "write"):
            raise AccessDenied("Write access is required to evolve information.")
        state = self._associations[association_id]
        state.information = deepcopy(new_information)
        state.revision += 1
        return self.describe_association(association_id)

    def manifest(self, identity_id: str, association_id: str) -> Any:
        """Return a defensive copy after recognition and read authorization."""
        self.recognize(identity_id)
        if not self.authorize(identity_id, association_id, "read"):
            raise AccessDenied("Read access is required to manifest information.")
        return deepcopy(self._associations[association_id].information)
