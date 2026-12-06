# UIET STEP-073 — Bounded minimum recovery-state search

**Date:** 2026-12-06  
**Type:** Exhaustive subset search over caller-supplied direct, fragmented, and constraint-bearing state  
**Status:** Implemented on research branch; CI verification pending.

## Research question

When several representations can recover the same exact target, what is the smallest supplied subset of information-bearing components that still permits recovery, and how does that subset differ by recovery route?

## Implementation

Added `src/uiet/recovery_state_minimization.py`.

The evaluator accepts up to 16 explicitly supplied state components and exhaustively enumerates every non-empty subset. It supports:

- Direct byte representations.
- Distributed fragments with explicit representation IDs, offsets and total lengths.
- Per-observer GF(2) equation sets, using the STEP-067 independent reconstruction solver.

For each subset, it tests exact target recovery. It reports the least-cost subset, all equal-cost minima, recovery route(s), candidate count and number of subsets evaluated. The cost estimate counts explicit data bytes plus the metadata needed to interpret each component. Constraint reconstruction is bounded to payloads of at most 512 bytes, matching STEP-067's 4096-bit solver limit.

## Tests

Added `tests/test_recovery_state_minimization.py` with 18 deterministic tests covering direct recovery, complete and incomplete fragments, constraint reconstruction, multiple observers, wrong reconstructions, competing route costs, equal-cost minima, redundant state, conflicting overlaps, representation separation, invalid targets, exhaustive subset counts, component limits, solver bounds, malformed constraint records, and unmodeled metadata rejection.

## Interpretation

This step can identify a minimum-cost recovery subset **within a finite, caller-supplied fixture and the declared abstract encoding-cost model**. It allows us to compare direct representation, distributed fragments and equation-based reconstruction without treating their byte counts as equivalent physical storage.

A minimum within this fixture is not a universal information-theoretic lower bound. The bit estimate is not Shannon entropy, thermodynamic information, physical storage measurement or a proof of carrier-free existence. Metadata and encoding choices affect the estimate. The candidate universe can omit hidden state, channels, keys, caches or mechanisms. Successful recovery demonstrates sufficiency of the selected supplied state only.

## Experimental status

This is deterministic software over synthetic fixtures, not a physical erasure experiment or blinded primary trial. No primary assignments or trials were generated or executed. No external system was contacted. No merge to `main` or deployment occurred.

## Related files

- `src/uiet/recovery_state_minimization.py`
- `tests/test_recovery_state_minimization.py`
- `docs/experiments/UIET_STEP_073_MINIMUM_RECOVERY_STATE_v0.1.md`
- `docs/RESEARCH_LOG.md`

**Branch:** `research/phase-1-core-model`
