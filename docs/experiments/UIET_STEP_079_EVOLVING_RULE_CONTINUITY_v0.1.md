# UIET STEP-079 — Continuity across generations of evolving regeneration rules

**Date:** 2026-12-07  
**Type:** Deterministic audit of recursively evolving rules and compact generation state  
**Status:** Implemented and verified on research branch; full GitHub Actions suite passed (985 tests).

## Research question

Can a system evolve its own regeneration rule across generations while preserving exact recovery of an initial information state? Can per-generation rules be omitted from retained history, and what dependencies must remain?

## Hypothesis

A generation-specific rule can be derived recursively from the preceding generation's rule state. If the derivation is deterministic, the system need not retain every intermediate seed: it can regenerate the sequence from a root seed, an evolution identifier, and a generation count. Exact recovery should fail verification when the root seed, sequence length, order, or commitments are altered.

## Implementation

Added `src/uiet/evolving_rule_continuity.py`:

- `EvolvingRule` contains a versioned evolution identifier, root seed, and generation count.
- Each generation derives a new seed using domain-separated HMAC-SHA256 over the previous seed and generation index.
- A separate domain derives the generation's XOR mask.
- `evolve_representation` applies each generation without retaining a per-generation seed list and records an output digest for each generation.
- `recover_evolved_representation` regenerates the seed sequence from the root and reverses the masks in reverse generation order.
- `audit_evolving_rule_continuity` verifies each ordered generation commitment, terminal bytes, and exact recovery.
- Outcomes distinguish exact recovery, mismatch, insufficient dependency, and unsupported evolution.

Added `tests/test_evolving_rule_continuity.py` with 19 deterministic tests covering exact recovery, omitted per-generation seed inputs, zero/one/odd/even/many generations, wrong or missing root seed, wrong generation count, unsupported evolution ID, missing/reordered/tampered commitments, terminal tampering, invalid generation bounds, dependency digest changes, and empty payloads.

## Interpretation and limitations

The model shows how per-generation rule state can be recomputed rather than retained as a list. But the recursively evolved rules are not independent of their origin: the root seed, evolution algorithm, generation index/order, and terminal representation remain information-bearing dependencies. The generation commitments are additional verification records; they are not required to derive the masks, but they are required by this audit to verify every intermediate output.

This is a bounded synthetic HMAC/XOR model, not a reviewed cryptographic protocol. It does not show that a rule can evolve without any prior state, that identity correspondence survives total information erasure, or that the process operates in a physical system. No exhaustive hidden-state inventory, physical erasure, carrier-free persistence, storage-independent existence, or ontological proposition is demonstrated.

## Experimental status

Deterministic software over synthetic byte strings only. No physical erasure, external system experiment, or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

## Related files

- `src/uiet/evolving_rule_continuity.py`
- `tests/test_evolving_rule_continuity.py`
- `docs/experiments/UIET_STEP_079_EVOLVING_RULE_CONTINUITY_v0.1.md`
- `docs/RESEARCH_LOG.md`

**Branch:** `research/phase-1-core-model`
