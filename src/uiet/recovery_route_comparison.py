"""STEP-072: distinguish direct representation from reconstruction routes.

All routes are evaluated against the same exact target. The evaluator reports
which supplied evidence class enables recovery; it does not infer ontology.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Sequence

from .channel_inventory_audit import ChannelArtifact, InventoryAudit, audit_channel_inventory
from .continuity_mechanism_comparison import (
    MechanismClass, ObserverConstraintSet, assess_independent_reconstruction,
)


class RecoveryRoute(str, Enum):
    DIRECT_DECLARED_REPRESENTATION = "DIRECT_DECLARED_REPRESENTATION"
    DIRECT_UNDECLARED_CHANNEL = "DIRECT_UNDECLARED_CHANNEL"
    CONSTRAINT_RECONSTRUCTION = "CONSTRAINT_RECONSTRUCTION"
    NO_EXACT_RECOVERY = "NO_EXACT_RECOVERY"
    CONFLICTING_RECOVERIES = "CONFLICTING_RECOVERIES"


@dataclass(frozen=True, slots=True)
class RouteFinding:
    route: RecoveryRoute
    recovered_exact_target: bool
    evidence_refs: tuple[str, ...]
    explanation: str


@dataclass(frozen=True, slots=True)
class RecoveryRouteComparison:
    target_digest_sha256: str
    findings: tuple[RouteFinding, ...]
    exact_recovery_routes: tuple[RecoveryRoute, ...]
    inventory_audit: InventoryAudit
    constraint_classification: MechanismClass
    constraint_recovered_payload: bytes | None
    dependencies: tuple[str, ...]
    limitations: tuple[str, ...]


def compare_recovery_routes(
    *,
    target_payload: bytes,
    declared_channel_ids: Sequence[str],
    candidate_artifacts: Sequence[ChannelArtifact],
    observer_constraints: Sequence[ObserverConstraintSet] = (),
) -> RecoveryRouteComparison:
    """Compare direct byte availability with reconstruction from supplied equations."""
    if not isinstance(target_payload, bytes) or not target_payload:
        raise ValueError("Target payload must be non-empty bytes.")

    inventory = audit_channel_inventory(
        target_payload=target_payload,
        declared_channel_ids=declared_channel_ids,
        candidate_artifacts=candidate_artifacts,
    )
    findings: list[RouteFinding] = []
    for item in inventory.findings:
        if not item.matches_target:
            continue
        if item.status.value == "DECLARED":
            route = RecoveryRoute.DIRECT_DECLARED_REPRESENTATION
            explanation = "A supplied declared artifact already contains the exact target bytes."
        elif item.status.value == "UNDECLARED_DISCOVERED":
            route = RecoveryRoute.DIRECT_UNDECLARED_CHANNEL
            explanation = "A supplied undeclared, observable artifact contains the exact target bytes."
        else:
            continue
        findings.append(RouteFinding(route, True, (item.channel_id,), explanation))

    constraint_classification = MechanismClass.INSUFFICIENT_EVIDENCE
    reconstructed = None
    constraint_dependencies: tuple[str, ...] = ()
    if observer_constraints:
        bit_length = len(target_payload) * 8
        assessment = assess_independent_reconstruction(
            payload_bit_length=bit_length,
            observer_constraints=observer_constraints,
        )
        constraint_classification = assessment.classification
        reconstructed = assessment.recovered_payload
        constraint_dependencies = assessment.dependencies
        if reconstructed == target_payload:
            findings.append(RouteFinding(
                RecoveryRoute.CONSTRAINT_RECONSTRUCTION, True,
                tuple(f"constraints:{item.observer_id}" for item in observer_constraints),
                "The supplied equations uniquely reconstruct the exact target; the equations carry determining information.",
            ))
        elif reconstructed is not None:
            findings.append(RouteFinding(
                RecoveryRoute.CONFLICTING_RECOVERIES, False,
                tuple(f"constraints:{item.observer_id}" for item in observer_constraints),
                "The equations uniquely reconstruct bytes different from the target.",
            ))

    exact_routes = tuple(dict.fromkeys(
        item.route for item in findings if item.recovered_exact_target
    ))
    if not exact_routes:
        findings.append(RouteFinding(
            RecoveryRoute.NO_EXACT_RECOVERY, False, (),
            "No supplied observable artifact or complete constraint set recovered the exact target.",
        ))
    if len(exact_routes) > 1:
        findings.append(RouteFinding(
            RecoveryRoute.CONFLICTING_RECOVERIES, False, (),
            "Multiple distinct evidence routes independently recover the target; this is route multiplicity, not a contradiction.",
        ))

    dependencies = tuple(
        [f"artifact:{item.channel_id}" for item in candidate_artifacts]
        + list(constraint_dependencies)
    )
    return RecoveryRouteComparison(
        inventory.target_digest_sha256, tuple(findings), exact_routes,
        inventory, constraint_classification, reconstructed, dependencies,
        (
            "The evaluator sees only the finite artifacts and equations supplied by the caller.",
            "Constraint reconstruction is not information-free: the equations encode enough information to determine the target.",
            "An undeclared channel can invalidate a claim that declared dependencies were exhaustive.",
            "Failure to recover from supplied evidence does not prove that no other channel or mechanism exists.",
            "No conclusion about storage-independent existence or ontology follows from these simulations.",
        ),
    )
