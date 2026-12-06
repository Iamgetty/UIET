# UIET STEP-034 — Synthetic Dependency Intervention Matrix v0.1

**Date:** 2026-12-06  
**Status:** Implemented on research branch; full CI verification pending.

## Research question

Do recoverability, identity-specific addressability, and lineage depend on the same declared state, or can they respond independently when selected dependencies are removed?

## Implementation

Added `src/uiet/intervention_runner.py`.

The fixture explicitly separates:
- evaluator-held reference bytes;
- current binary representation;
- decoder key;
- identity label and identity index;
- current state and process availability;
- declared history/lineage.

The matrix runs seven cases: intact; representation removed; decoder removed; identity index removed; process state removed; history removed; and representation plus decoder removed.

Each case independently reports three outcomes:
- **Recoverability:** can the declared representation be decoded and match the evaluator reference?
- **Addressability:** does the declared identity index map the identity label to the expected record?
- **Lineage:** does the declared history contain a predecessor sequence ending at the current state?

The outcomes are `ESTABLISHED_WITHIN_MODEL`, `NOT_ESTABLISHED`, or `ABSTAIN`. Process-state removal forces abstention rather than treating unavailable evaluation as evidence of absence.

## Interpretation

The synthetic fixture demonstrates separability by construction. Removing the representation or decoder blocks recovery while leaving addressability and lineage intact. Removing the identity index blocks addressability while the value can still be decoded. Removing history blocks lineage while the other two dimensions remain available. Removing process state prevents all three evaluations.

These are expected consequences of the explicit model dependencies, not an empirical discovery about information outside the model. In particular, a value recovered from the representation-plus-key path is conventional representation-dependent recovery.

## Limitations and safeguards

- Interventions replace fields in immutable in-memory copies; no physical, secure, or independently verified erasure occurs.
- The evaluator reference remains available to the test harness for comparison.
- The declared channel inventory is finite and cannot establish absence of unknown channels.
- The XOR transform is pedagogical only, not secure cryptography.
- No primary assignments or UIET-EXP-001 trial were generated or run.
- The report never asserts storage-independent existence, verifies physical removal, or authorizes the primary trial.

## Tests

Added `tests/test_intervention_runner.py` with 11 tests covering the intact baseline, each dimension-specific intervention, combined removal, immutable fixture behavior, mismatched reference data, and non-authorization safeguards.

## Next step

STEP-035 should add a machine-readable cross-step report that aligns these intervention outcomes with STEP-032 evidence/control gates. Eligibility for independent review must remain distinct from proof or authorization.
