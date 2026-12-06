"""STEP-055: audit whether relational persistence is another information carrier.

The evaluator separates a relation that merely links existing states from a
relation that carries payload and from recovery that depends on external
resolvers, keys, or other declared dependencies. It does not infer an
independent informational substrate from an unlocated or opaque relation.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RelationalClass(str, Enum):
    LINK_ONLY = "LINK_ONLY"
    LINK_ONLY_UNRESOLVED = "LINK_ONLY_UNRESOLVED"
    RELATION_PAYLOAD_BEARING = "RELATION_PAYLOAD_BEARING"
    EXTERNAL_RESOLVER_DEPENDENT = "EXTERNAL_RESOLVER_DEPENDENT"
    KEY_DEPENDENT = "KEY_DEPENDENT"
    OTHER_DEPENDENCY = "OTHER_DEPENDENCY"
    CLAIMED_RECOVERY_UNVERIFIED = "CLAIMED_RECOVERY_UNVERIFIED"
    RECOVERY_DEPENDENCIES_MISSING = "RECOVERY_DEPENDENCIES_MISSING"
    AMBIGUOUS_TARGET = "AMBIGUOUS_TARGET"
    INDETERMINATE = "INDETERMINATE"
    CONTRADICTED = "CONTRADICTED"


@dataclass(frozen=True, slots=True)
class RelationState:
    relation_ref: str
    source_ref: str
    target_refs: tuple[str, ...]
    payload: bytes | None = None


@dataclass(frozen=True, slots=True)
class RelationEvidence:
    evidence_ref: str
    relation_ref: str
    dependency_refs: tuple[str, ...] = ()
    dependency_inventory_complete: bool = False
    recovery_mechanism_id: str | None = None
    exact_recovery_claimed: bool = False
    exact_recovery_verified: bool = False
    external_resolver_ref: str | None = None
    key_ref: str | None = None
    contradiction: bool = False


@dataclass(frozen=True, slots=True)
class RelationalPersistenceAssessment:
    classification: RelationalClass
    relationship_exists: bool
    addressable: bool
    exact_payload_recoverable: bool
    relation_is_payload_bearing: bool
    dependencies: tuple[str, ...]
    limitations: tuple[str, ...]


def assess_relational_persistence(
    relation: RelationState,
    candidate_target_refs: tuple[str, ...],
    evidence: RelationEvidence | None,
    *,
    available_dependency_refs: tuple[str, ...] = (),
) -> RelationalPersistenceAssessment:
    """Classify relation, addressability, and recovery without conflating them.

    A link to a candidate target makes that target addressable; it does not
    reproduce the target's payload. A payload stored on the relation is itself
    an information-bearing representation. Claimed recovery through a key,
    resolver, or other dependency remains dependent on those declared states.
    """
    if (not relation.relation_ref.strip() or not relation.source_ref.strip()
            or not relation.target_refs
            or any(not ref.strip() for ref in relation.target_refs)):
        raise ValueError("Relation and endpoint references must be non-empty.")
    if len(set(relation.target_refs)) != len(relation.target_refs):
        raise ValueError("Relation target references must be unique.")
    if len(set(candidate_target_refs)) != len(candidate_target_refs):
        raise ValueError("Candidate target references must be unique.")
    if any(not ref.strip() for ref in candidate_target_refs):
        raise ValueError("Candidate target references must be non-empty.")
    if evidence is not None and (
        not evidence.evidence_ref.strip() or evidence.relation_ref != relation.relation_ref
    ):
        raise ValueError("Evidence must identify and bind the assessed relation.")

    dependencies = set(evidence.dependency_refs if evidence else ())
    if evidence and evidence.external_resolver_ref:
        dependencies.add(evidence.external_resolver_ref)
    if evidence and evidence.key_ref:
        dependencies.add(evidence.key_ref)
    if any(not item.strip() for item in dependencies):
        raise ValueError("Dependency references must be non-empty.")
    normalized_dependencies = tuple(sorted(dependencies))
    available = set(available_dependency_refs)

    def result(classification: RelationalClass, *, addressable: bool = False,
               recoverable: bool = False, payload_bearing: bool = False,
               limitations: tuple[str, ...]) -> RelationalPersistenceAssessment:
        return RelationalPersistenceAssessment(
            classification, True, addressable, recoverable, payload_bearing,
            normalized_dependencies, limitations,
        )

    if evidence and evidence.contradiction:
        return result(
            RelationalClass.CONTRADICTED,
            limitations=("Contradictory evidence blocks a positive persistence classification.",),
        )

    if len(relation.target_refs) > 1:
        return result(
            RelationalClass.AMBIGUOUS_TARGET,
            limitations=("The relation points to multiple targets; no unique target is selected.",),
        )

    addressable = relation.target_refs[0] in set(candidate_target_refs)

    if relation.payload is not None:
        if not isinstance(relation.payload, bytes):
            raise ValueError("Relation payload must be bytes when supplied.")
        if not relation.payload:
            raise ValueError("An explicitly supplied relation payload must not be empty.")
        return result(
            RelationalClass.RELATION_PAYLOAD_BEARING,
            addressable=addressable,
            recoverable=True,
            payload_bearing=True,
            limitations=(
                "The relation itself contains payload bytes and is therefore an "
                "information-bearing representation, not evidence of storage-free persistence.",
            ),
        )

    if evidence is None:
        return result(
            RelationalClass.LINK_ONLY if addressable else RelationalClass.LINK_ONLY_UNRESOLVED,
            addressable=addressable,
            limitations=(
                "A link can address an already identified target but cannot reconstruct "
                "the target payload. No independent persistence mechanism is established.",
            ),
        )

    if evidence.exact_recovery_claimed:
        if not evidence.recovery_mechanism_id or not evidence.dependency_inventory_complete:
            return result(
                RelationalClass.CLAIMED_RECOVERY_UNVERIFIED,
                addressable=addressable,
                limitations=(
                    "Recovery is claimed without a named mechanism and complete dependency inventory.",
                ),
            )
        if not evidence.exact_recovery_verified:
            return result(
                RelationalClass.CLAIMED_RECOVERY_UNVERIFIED,
                addressable=addressable,
                limitations=(
                    "The supplied evidence does not verify exact recovery; a claim is not a result.",
                ),
            )
        missing = dependencies - available
        if missing:
            return result(
                RelationalClass.RECOVERY_DEPENDENCIES_MISSING,
                addressable=addressable,
                limitations=(
                    "Exact recovery cannot be accepted because declared dependencies are unavailable: "
                    + ", ".join(sorted(missing)),
                ),
            )
        if evidence.external_resolver_ref:
            classification = RelationalClass.EXTERNAL_RESOLVER_DEPENDENT
        elif evidence.key_ref:
            classification = RelationalClass.KEY_DEPENDENT
        elif dependencies:
            classification = RelationalClass.OTHER_DEPENDENCY
        else:
            classification = RelationalClass.INDETERMINATE
        if classification is RelationalClass.INDETERMINATE:
            return result(
                classification,
                addressable=addressable,
                limitations=(
                    "A recovery claim with no declared dependency or independently specified "
                    "mechanism cannot be distinguished from an unsupported assertion.",
                ),
            )
        return result(
            classification,
            addressable=addressable,
            recoverable=True,
            limitations=(
                "Recovery remains conditional on the declared external information-bearing "
                "dependencies; it does not demonstrate independent relational persistence.",
            ),
        )

    if evidence.external_resolver_ref:
        return result(
            RelationalClass.EXTERNAL_RESOLVER_DEPENDENT,
            addressable=addressable,
            limitations=("The relation requires an external resolver to obtain the target payload.",),
        )
    if evidence.key_ref:
        return result(
            RelationalClass.KEY_DEPENDENT,
            addressable=addressable,
            limitations=("The relation requires a key state; the key is an information dependency.",),
        )
    if dependencies:
        return result(
            RelationalClass.OTHER_DEPENDENCY,
            addressable=addressable,
            limitations=("The relation depends on additional declared state; its independence is unestablished.",),
        )
    return result(
        RelationalClass.LINK_ONLY if addressable else RelationalClass.LINK_ONLY_UNRESOLVED,
        addressable=addressable,
        limitations=(
            "The relation contains no payload and no recovery mechanism. Addressability, "
            "where present, is not payload recovery.",
        ),
    )
