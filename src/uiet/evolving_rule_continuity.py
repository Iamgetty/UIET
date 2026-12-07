"""STEP-079: continuity across generations of evolving regeneration rules.

Each generation derives a new rule seed from the previous generation's seed.
The generation seed is ephemeral: it is recomputed during audit rather than
stored as a per-generation record. This tests compact recursive rule evolution,
not independence from the root seed or generation history.
"""
from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from enum import Enum


EVOLUTION_ID = "uiet.recursive-rule-evolution.v1"
_EVOLUTION_DOMAIN = b"UIET-STEP-079-RULE-EVOLUTION\x00"
_MASK_DOMAIN = b"UIET-STEP-079-GENERATION-MASK\x00"
_MAX_GENERATIONS = 100_000


class EvolutionStatus(str, Enum):
    EXACT_RECOVERY = "EXACT_RECOVERY"
    RECOVERY_MISMATCH = "RECOVERY_MISMATCH"
    INSUFFICIENT_DEPENDENCY = "INSUFFICIENT_DEPENDENCY"
    UNSUPPORTED_EVOLUTION = "UNSUPPORTED_EVOLUTION"


@dataclass(frozen=True, slots=True)
class EvolvingRule:
    evolution_id: str
    root_seed: bytes
    generations: int


@dataclass(frozen=True, slots=True)
class GenerationCommitment:
    generation: int
    output_digest_sha256: str


@dataclass(frozen=True, slots=True)
class EvolutionAudit:
    status: EvolutionStatus
    recovered_payload: bytes | None
    exact_recovery: bool
    generation_count: int
    verified_generations: tuple[int, ...]
    target_digest_sha256: str
    terminal_digest_sha256: str
    dependency_digest_sha256: str | None
    dependencies: tuple[str, ...]
    limitations: tuple[str, ...]


def _validate_payload(payload: bytes, name: str) -> None:
    if not isinstance(payload, bytes) or not payload:
        raise ValueError(f"{name} must be non-empty bytes.")


def _validate_rule(rule: EvolvingRule) -> str | None:
    if not isinstance(rule, EvolvingRule):
        raise ValueError("rule must be an EvolvingRule.")
    if rule.evolution_id != EVOLUTION_ID:
        return "Unsupported evolution identifier."
    if not isinstance(rule.root_seed, bytes) or len(rule.root_seed) < 16:
        return "A root seed of at least 16 bytes is required."
    if not isinstance(rule.generations, int) or isinstance(rule.generations, bool):
        return "Generation count must be an integer."
    if rule.generations < 0 or rule.generations > _MAX_GENERATIONS:
        return "Generation count is outside the supported bound."
    return None


def _generation_seed(previous_seed: bytes, generation: int) -> bytes:
    message = _EVOLUTION_DOMAIN + generation.to_bytes(8, "big")
    return hmac.new(previous_seed, message, hashlib.sha256).digest()


def _generation_mask(generation_seed: bytes, generation: int, length: int) -> bytes:
    output = bytearray()
    block = 0
    while len(output) < length:
        message = _MASK_DOMAIN + generation.to_bytes(8, "big") + block.to_bytes(8, "big")
        output.extend(hmac.new(generation_seed, message, hashlib.sha256).digest())
        block += 1
    return bytes(output[:length])


def _xor(left: bytes, right: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(left, right))


def _iter_seeds(rule: EvolvingRule):
    seed = rule.root_seed
    for generation in range(rule.generations):
        seed = _generation_seed(seed, generation)
        yield generation, seed


def evolve_representation(payload: bytes, rule: EvolvingRule) -> tuple[tuple[GenerationCommitment, ...], bytes]:
    """Apply each recursively evolved rule without retaining generation seeds."""
    _validate_payload(payload, "payload")
    problem = _validate_rule(rule)
    if problem:
        raise ValueError(problem)
    current = payload
    commitments: list[GenerationCommitment] = []
    for generation, seed in _iter_seeds(rule):
        current = _xor(current, _generation_mask(seed, generation, len(current)))
        commitments.append(GenerationCommitment(generation, hashlib.sha256(current).hexdigest()))
    return tuple(commitments), current


def recover_evolved_representation(terminal_payload: bytes, rule: EvolvingRule) -> bytes:
    """Recompute all generation seeds, then invert the XOR masks in reverse order."""
    _validate_payload(terminal_payload, "terminal_payload")
    problem = _validate_rule(rule)
    if problem:
        raise ValueError(problem)
    seeds = tuple(_iter_seeds(rule))
    current = terminal_payload
    for generation, seed in reversed(seeds):
        current = _xor(current, _generation_mask(seed, generation, len(current)))
    return current


def audit_evolving_rule_continuity(
    *, target_payload: bytes,
    terminal_payload: bytes,
    rule: EvolvingRule,
    commitments: tuple[GenerationCommitment, ...],
) -> EvolutionAudit:
    _validate_payload(target_payload, "target_payload")
    _validate_payload(terminal_payload, "terminal_payload")
    target_digest = hashlib.sha256(target_payload).hexdigest()
    terminal_digest = hashlib.sha256(terminal_payload).hexdigest()
    dependencies = ("target payload bytes", "terminal payload bytes",
                    "evolution identifier", "root seed", "generation count",
                    "generation-index derivation rule", "mask derivation rule")
    limitations = (
        "Every generation seed is derived from the previous seed; the root seed and evolution algorithm remain information-bearing dependencies.",
        "Generation indices and order are part of the derivation; omitting or changing them changes the evolved rules.",
        "Per-generation commitments detect divergence against supplied records but do not prove external custody or trusted time.",
        "The model uses deterministic HMAC-derived XOR masks on finite byte strings; it is not a reviewed cryptographic storage or key-management protocol.",
        "No physical erasure, independent substrate, exhaustive hidden-state inventory, carrier-free persistence, or storage-independent existence is demonstrated.",
    )
    problem = _validate_rule(rule)
    if problem:
        status = (EvolutionStatus.UNSUPPORTED_EVOLUTION
                  if isinstance(rule, EvolvingRule) and rule.evolution_id != EVOLUTION_ID
                  else EvolutionStatus.INSUFFICIENT_DEPENDENCY)
        return EvolutionAudit(status, None, False, 0, (), target_digest,
                              terminal_digest, None, dependencies, (problem, *limitations))
    if not isinstance(commitments, tuple) or len(commitments) != rule.generations:
        return EvolutionAudit(EvolutionStatus.INSUFFICIENT_DEPENDENCY, None, False,
                              rule.generations, (), target_digest, terminal_digest,
                              None, dependencies,
                              ("A complete ordered generation commitment sequence is required.", *limitations))
    if any(not isinstance(item, GenerationCommitment) for item in commitments):
        raise ValueError("Commitments must contain GenerationCommitment instances.")

    current = target_payload
    verified: list[int] = []
    seeds = tuple(_iter_seeds(rule))
    for expected, (generation, seed) in enumerate(seeds):
        record = commitments[expected]
        if record.generation != generation:
            return EvolutionAudit(EvolutionStatus.RECOVERY_MISMATCH, None, False,
                                  rule.generations, tuple(verified), target_digest,
                                  terminal_digest, None, dependencies,
                                  ("Generation order or index does not match the derived rule sequence.", *limitations))
        current = _xor(current, _generation_mask(seed, generation, len(current)))
        digest = hashlib.sha256(current).hexdigest()
        if not isinstance(record.output_digest_sha256, str) or digest != record.output_digest_sha256:
            return EvolutionAudit(EvolutionStatus.RECOVERY_MISMATCH, None, False,
                                  rule.generations, tuple(verified), target_digest,
                                  terminal_digest, None, dependencies,
                                  (f"Generation {generation} commitment mismatch.", *limitations))
        verified.append(generation)

    recovered = recover_evolved_representation(terminal_payload, rule)
    exact = recovered == target_payload and current == terminal_payload
    material = (rule.evolution_id.encode("utf-8") + b"\x00" + rule.root_seed
                + rule.generations.to_bytes(8, "big"))
    dependency_digest = hashlib.sha256(material).hexdigest()
    return EvolutionAudit(
        EvolutionStatus.EXACT_RECOVERY if exact else EvolutionStatus.RECOVERY_MISMATCH,
        recovered, exact, rule.generations, tuple(verified), target_digest,
        terminal_digest, dependency_digest, dependencies, limitations,
    )
