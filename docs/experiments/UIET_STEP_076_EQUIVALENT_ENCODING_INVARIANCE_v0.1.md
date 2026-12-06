# UIET STEP-076 — Equivalent encoding invariance

**Date:** 2026-12-06  
**Type:** Metamorphic comparison of fragment and GF(2) encodings  
**Status:** Implemented and verified on research branch; full GitHub Actions suite passed.

## Research question

When several distinct binary encodings are asserted to represent the same target information, do the existing recovery evaluators recover the exact same target from each encoding?

## Scope and hypothesis

This step tests two bounded encoding families independently:

1. Fragment encodings with different partition boundaries and fragment ordering.
2. GF(2) equation systems with different bases, row ordering, duplicate rows and redundant linear combinations.

The hypothesis is that each valid encoding in a family will recover the same exact target if it is complete and uniquely decodable under its evaluator. An incomplete, inconsistent or underdetermined encoding must not be counted as a successful equivalent encoding.

## Implementation

Added `src/uiet/equivalent_encoding_audit.py`:
- `FragmentEncodingVariant` groups a caller-declared fragment encoding.
- `ConstraintEncodingVariant` groups a caller-declared per-observer equation system.
- `audit_equivalent_encodings` evaluates each variant using STEP-067's existing shared-representation or independent-reconstruction evaluator.
- The report includes classifications, recovered payloads, exact-target flags, family-level recovery and agreement booleans, and SHA-256 of the target.

Added 12 deterministic tests in `tests/test_equivalent_encoding_audit.py`.

## Tests and adversarial cases

- Different fragment boundaries reconstructing the same bytes.
- Fragment ordering changes.
- Missing fragment coverage.
- Conflicting overlaps.
- Different full-rank GF(2) bases for the same payload.
- Equation reordering, duplicate equations and redundant XOR combinations.
- Underdetermined equation systems.
- A second observer with insufficient equations.
- Duplicate variant identifiers, invalid target, 512-byte constraint bound, and empty variant families.

## Interpretation and limitations

The audit checks recovery, not equivalence itself. The caller supplies the claim that variants are intended to encode the same target; the audit tests whether each evaluator actually recovers that exact target. The GF(2) family is bounded to 4096 target bits, and every observer must have a consistent full-rank system. Fragment encodings must satisfy the shared-representation evaluator's one-representation and complete-coverage rules.

The tests show only that different explicit encodings can recover the same bytes under the declared algorithms. Fragment bytes and equation coefficients remain information-bearing state. This is not evidence that information persists without any carrier, that the candidate universe is complete, or that UIET's ontological proposition is true.

## Experimental status

Deterministic software over synthetic fixtures only. No physical erasure, external system experiment, or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

## Related files

- `src/uiet/equivalent_encoding_audit.py`
- `tests/test_equivalent_encoding_audit.py`
- `docs/experiments/UIET_STEP_076_EQUIVALENT_ENCODING_INVARIANCE_v0.1.md`
- `docs/RESEARCH_LOG.md`

**Branch:** `research/phase-1-core-model`
