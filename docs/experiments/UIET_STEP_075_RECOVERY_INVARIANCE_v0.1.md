# UIET STEP-075 — Recovery invariance under representation changes

**Date:** 2026-12-06  
**Type:** Metamorphic tests of recovery-evaluator invariance  
**Status:** Implemented and CI-verified on research branch (924 tests passed; run 47711654110).

## Research question

Which changes to a finite recovery fixture should leave exact-recovery conclusions unchanged, and which apparent invariances are properties of the evaluator rather than evidence for an independent informational substrate?

## Hypothesis

For a fixed target and valid supplied components, reordering the components, renaming component identifiers only, adding an unrelated direct byte candidate, and duplicating one component under a fresh identifier should not change the set of recovery routes. A failure of one of these metamorphic checks indicates order sensitivity, identifier leakage, or an evaluator edge case requiring investigation.

## Implementation

Added `src/uiet/recovery_invariance.py` with `audit_recovery_invariance`. It compares baseline routes with:
- all component permutations when the fixture has at most seven components;
- four deterministic orderings for larger fixtures (original, reverse, identifier-sorted, and one-position rotation);
- component-ID-only renaming;
- injection of an unrelated direct byte candidate;
- duplication of the first component under a fresh ID.

The report records the baseline and variant routes, whether each comparison is invariant, the number of orderings evaluated, and whether permutation coverage was exhaustive or sampled.

## Tests

Added `tests/test_recovery_invariance.py` with 10 deterministic tests for direct recovery, fragment reconstruction and overlap, GF(2) reconstruction, conflicting fragments, no-recovery fixtures, empty candidate universes, the sampled-order bound, invalid targets, and the inherited component bound.

## Interpretation and limitations

These are metamorphic software tests, not physical experiments. They test only the existing exact-recovery evaluator and a finite caller-supplied candidate universe. Exhaustive order coverage is limited to seven components; larger inputs receive only four deterministic orderings. The duplicate test checks one specific duplication transformation, not every possible redundancy pattern.

The transformations deliberately preserve observer IDs, representation IDs, offsets, lengths, payloads and equations. Removing those fields is not a superficial renaming: those fields can be necessary to interpret or reconstruct the target. Metadata ablation should therefore be measured separately and interpreted as a dependency intervention, not as an invariance requirement.

Passing results establish robustness to the tested fixture transformations only. They do not establish exhaustive channel inventory, absence of hidden state, physical persistence, storage-independent existence, or UIET's ontological proposition.

## Experimental status

Deterministic software over synthetic fixtures only. No physical erasure, external system test or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

## Related files

- `src/uiet/recovery_invariance.py`
- `tests/test_recovery_invariance.py`
- `docs/experiments/UIET_STEP_075_RECOVERY_INVARIANCE_v0.1.md`
- `docs/RESEARCH_LOG.md`

**Branch:** `research/phase-1-core-model`
