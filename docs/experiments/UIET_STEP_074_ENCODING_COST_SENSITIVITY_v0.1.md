# UIET STEP-074 — Adversarial encoding-cost sensitivity

**Date:** 2026-12-06  
**Type:** Sensitivity analysis of STEP-073 minimum-recovery-state rankings  
**Status:** Implemented and CI-verified on research branch (914 tests passed; run 47710882195).

## Research question

Does the minimum recovery-state subset remain the same when the accounting convention changes, or can arbitrary labels, metadata conventions and representation overhead change the apparent winner?

## Implementation

Added `src/uiet/encoding_cost_sensitivity.py`. It enumerates the same finite non-empty component subsets as STEP-073, retains only subsets that recover the exact target under the STEP-073 route evaluators, and independently ranks them under three explicit accounting models:

1. **PRIMITIVE_LOWER_BOUND** — counts payload bytes and equation coefficient/value bits, deliberately omitting labels and structural references. It is not a self-describing executable encoding.
2. **FIXED_REFERENCE** — adds declared fixed-width 32-bit observer/representation references and fragment offset/length integer fields.
3. **RAW_LABEL_UTF8** — adds the UTF-8 bit lengths of caller-selected component, observer and representation labels to the structural model.

The output reports each model's minimum cost, all tied minimum component sets, exhaustive subset count, and whether the winning component sets are identical across all models.

## Tests

Added `tests/test_encoding_cost_sensitivity.py` with 13 deterministic tests covering stable and changing rankings, identifier-renaming invariance under fixed references, label-length sensitivity under raw-label accounting, fragment structural overhead, equation costs, no-recovery cases, ties, exhaustive enumeration, component and solver bounds, and invalid targets.

## Interpretation

A minimum measured under one accounting convention is not automatically a property of the information itself. In particular, charging the literal UTF-8 spelling of caller-selected labels can change a ranking even when the recoverable payload and operational route are unchanged. Fixed-width references avoid that particular spelling artefact but still depend on a chosen reference width and metadata model. The primitive lower-bound model intentionally omits information needed to interpret a distributed encoding, so it cannot be treated as a deployable storage cost.

The sensitivity result is therefore diagnostic: it reveals which conclusions are robust to the selected cost conventions and which are artefacts of the accounting model. None of these costs is Shannon entropy, a universal lower bound, a physical storage measurement, or evidence of storage-independent existence.

## Experimental status

Deterministic software over synthetic fixtures only. No physical erasure, external system test or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

## Related files

- `src/uiet/encoding_cost_sensitivity.py`
- `tests/test_encoding_cost_sensitivity.py`
- `docs/experiments/UIET_STEP_074_ENCODING_COST_SENSITIVITY_v0.1.md`
- `docs/RESEARCH_LOG.md`

**Branch:** `research/phase-1-core-model`
