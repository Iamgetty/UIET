"""STEP-043 witness governance and collusion-resistance policy model.

Control-domain labels are declared governance metadata, not cryptographic proof
of separate ownership or control. This module evaluates those declarations.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Sequence

from .transparency_gossip import WitnessAuthenticator, WitnessedTreeHead


class WitnessQuorumStatus(str, Enum):
    ACCEPTED_INDEPENDENT_QUORUM = "ACCEPTED_INDEPENDENT_QUORUM"
    INSUFFICIENT_SIGNATURE_QUORUM = "INSUFFICIENT_SIGNATURE_QUORUM"
    INSUFFICIENT_ADMINISTRATIVE_DIVERSITY = "INSUFFICIENT_ADMINISTRATIVE_DIVERSITY"
    INSUFFICIENT_KEY_CUSTODY_DIVERSITY = "INSUFFICIENT_KEY_CUSTODY_DIVERSITY"
    INSUFFICIENT_INFRASTRUCTURE_DIVERSITY = "INSUFFICIENT_INFRASTRUCTURE_DIVERSITY"
    COMPROMISED_QUORUM = "COMPROMISED_QUORUM"
    INVALID_POLICY = "INVALID_POLICY"


@dataclass(frozen=True, slots=True)
class WitnessTrustRecord:
    witness_id: str
    administrator_domain: str
    key_custody_domain: str
    infrastructure_domain: str
    key_fingerprint: str
    revoked: bool = False


@dataclass(frozen=True, slots=True)
class WitnessDiversityPolicy:
    signature_quorum: int
    minimum_administrator_domains: int
    minimum_key_custody_domains: int
    minimum_infrastructure_domains: int


@dataclass(frozen=True, slots=True)
class WitnessQuorumAssessment:
    status: WitnessQuorumStatus
    valid_witness_ids: tuple[str, ...]
    eligible_witness_ids: tuple[str, ...]
    administrative_domain_count: int
    key_custody_domain_count: int
    infrastructure_domain_count: int
    issues: tuple[str, ...]
    declared_independence_only: bool = True
    cryptographic_independence_established: bool = False
    organizational_independence_established: bool = False
    storage_independent_existence_established: bool = False


def assess_witness_quorum(
    witnessed: WitnessedTreeHead,
    *,
    authenticators: Mapping[str, WitnessAuthenticator],
    trust_records: Sequence[WitnessTrustRecord],
    policy: WitnessDiversityPolicy,
    compromised_administrator_domains: frozenset[str] = frozenset(),
    compromised_key_custody_domains: frozenset[str] = frozenset(),
    compromised_infrastructure_domains: frozenset[str] = frozenset(),
) -> WitnessQuorumAssessment:
    """Assess a signature quorum after applying declared diversity and compromise rules."""
    thresholds = (
        policy.signature_quorum,
        policy.minimum_administrator_domains,
        policy.minimum_key_custody_domains,
        policy.minimum_infrastructure_domains,
    )
    if any(value < 1 for value in thresholds):
        return WitnessQuorumAssessment(
            WitnessQuorumStatus.INVALID_POLICY, (), (), 0, 0, 0,
            ("All quorum and diversity thresholds must be positive.",),
        )

    records: dict[str, WitnessTrustRecord] = {}
    issues: list[str] = []
    for record in trust_records:
        fields = (
            record.witness_id, record.administrator_domain,
            record.key_custody_domain, record.infrastructure_domain,
            record.key_fingerprint,
        )
        if any(not value.strip() for value in fields):
            issues.append("Trust records require non-empty IDs, domains, and key fingerprints.")
            continue
        if record.witness_id in records:
            issues.append(f"Duplicate trust record for witness {record.witness_id!r}.")
            continue
        records[record.witness_id] = record

    valid: list[str] = []
    seen: set[str] = set()
    for signature in witnessed.signatures:
        witness_id = signature.witness_id
        if witness_id in seen:
            continue
        seen.add(witness_id)
        record = records.get(witness_id)
        authenticator = authenticators.get(witness_id)
        if record is None or authenticator is None or record.revoked:
            continue
        if authenticator.verify(witnessed.head, signature):
            valid.append(witness_id)

    # A repeated key fingerprint is treated as one key-custody domain even if
    # administrators declared different custody labels.
    fingerprint_to_witnesses: dict[str, list[str]] = {}
    for witness_id in valid:
        fingerprint_to_witnesses.setdefault(records[witness_id].key_fingerprint, []).append(witness_id)

    compromised: set[str] = set()
    for witness_id in valid:
        record = records[witness_id]
        if (
            record.administrator_domain in compromised_administrator_domains
            or record.key_custody_domain in compromised_key_custody_domains
            or record.infrastructure_domain in compromised_infrastructure_domains
        ):
            compromised.add(witness_id)

    eligible = [witness_id for witness_id in valid if witness_id not in compromised]
    admin_domains = {records[item].administrator_domain for item in eligible}
    key_domains = {
        records[item].key_custody_domain for item in eligible
    }
    infra_domains = {records[item].infrastructure_domain for item in eligible}
    unique_fingerprints = {records[item].key_fingerprint for item in eligible}

    counts = (len(admin_domains), len(unique_fingerprints), len(infra_domains))
    if len(eligible) < policy.signature_quorum:
        status = (
            WitnessQuorumStatus.COMPROMISED_QUORUM
            if compromised and len(valid) >= policy.signature_quorum
            else WitnessQuorumStatus.INSUFFICIENT_SIGNATURE_QUORUM
        )
        issues.append("Eligible signatures do not meet the configured signature quorum.")
    elif counts[0] < policy.minimum_administrator_domains:
        status = WitnessQuorumStatus.INSUFFICIENT_ADMINISTRATIVE_DIVERSITY
        issues.append("Eligible witnesses do not span enough declared administrative domains.")
    elif counts[1] < policy.minimum_key_custody_domains:
        status = WitnessQuorumStatus.INSUFFICIENT_KEY_CUSTODY_DIVERSITY
        issues.append("Eligible witnesses do not use enough distinct key fingerprints.")
    elif counts[2] < policy.minimum_infrastructure_domains:
        status = WitnessQuorumStatus.INSUFFICIENT_INFRASTRUCTURE_DIVERSITY
        issues.append("Eligible witnesses do not span enough declared infrastructure domains.")
    else:
        status = WitnessQuorumStatus.ACCEPTED_INDEPENDENT_QUORUM
        issues.append(
            "Quorum satisfies declared diversity metadata; actual independence is not authenticated."
        )

    return WitnessQuorumAssessment(
        status, tuple(valid), tuple(eligible), counts[0], counts[1], counts[2],
        tuple(issues),
    )
