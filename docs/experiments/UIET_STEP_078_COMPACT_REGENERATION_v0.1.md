# UIET STEP-078 — Compact regeneration versus explicit transformation history

**Date:** 2026-12-07  
**Type:** Deterministic comparison of explicit per-stage transform history with compact deterministic regeneration parameters  
**Status:** Implemented and verified on research branch; full GitHub Actions suite passed (966 tests).

## Research question

Can a long sequence of changing binary representations be regenerated from a compact parameter set without retaining every per-stage transformation mask? Which information-bearing dependencies remain necessary?

## Hypothesis

A deterministic schedule can derive each transformation mask from a seed, a schedule identifier, and a round index. If the schedule is deterministic and reversible, the terminal representation can be inverted without storing the generated masks individually. This may reduce retained history, but it does not eliminate the seed, algorithm definition, or round count.

## Implementation

Added `src/uiet/compact_regeneration_audit.py`:

- `CompactSchedule` declares a versioned schedule identifier, seed, and round count.
- A domain-separated HMAC-SHA256 derivation generates each round's XOR mask from the seed and round index.
- `regenerate_representation` applies the sequence without retaining individual masks.
- `recover_representation` regenerates masks in reverse round order and restores the initial bytes.
- `audit_compact_regeneration` checks exact target recovery and confirms that regenerating the target produces the supplied terminal representation.
- Outcomes distinguish exact recovery, mismatch, insufficient dependency, and unsupported schedule.
- The result exposes the compact dependency set and a digest binding the schedule identifier, seed, and round count.

Added `tests/test_compact_regeneration_audit.py` with 16 deterministic tests covering zero/odd/even/many rounds, exact recovery, wrong seed, wrong round count, unsupported schedule, missing/short seed, invalid/bounded round counts, terminal tampering, length preservation, schedule digest binding, dependency disclosure, and empty payloads.

## Interpretation and limitations

This demonstrates that explicit per-round masks need not be retained when they can be regenerated from a compact deterministic schedule. The compact schedule remains an information-bearing dependency: the seed, schedule identifier/algorithm definition, and round count are required. This is compression of transformation history into a regenerable rule, not persistence without information-bearing state.

The HMAC-based construction is a deterministic synthetic mechanism, not a reviewed encryption scheme or key-management protocol. It provides no secrecy claim, key custody, distributed fault tolerance, trusted time, or protection against seed compromise. The model operates on finite byte strings and a bounded round count. It does not demonstrate arbitrary continuous transformation, unknown-schedule discovery, physical erasure, carrier-free persistence, or storage-independent existence.

## Experimental status

Deterministic software over synthetic byte strings only. No physical erasure, external system experiment, or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

## Related files

- `src/uiet/compact_regeneration_audit.py`
- `tests/test_compact_regeneration_audit.py`
- `docs/experiments/UIET_STEP_078_COMPACT_REGENERATION_v0.1.md`
- `docs/RESEARCH_LOG.md`

**Branch:** `research/phase-1-core-model`
