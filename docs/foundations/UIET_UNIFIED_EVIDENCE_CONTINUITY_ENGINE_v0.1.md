# UIET STEP-035 — Unified Evidence and Continuity Engine v0.1

**Date:** 2026-12-06  
**Status:** Implemented on research branch; full CI verification passed (244 tests).

## Objective

Combine the STEP-033 synthetic control runner, STEP-034 dependency intervention matrix, and STEP-032 evidence/control gate into one reproducible machine-readable report.

## Architecture

1. Execute positive, negative, and leakage controls through the STEP-033 runner.
2. Execute the seven synthetic dependency interventions through STEP-034.
3. Construct an explicit STEP-032 control plan using synthetic evidence records.
4. Mark every synthetic evidence record as `independently_verified=False`.
5. Run the evidence gate. The expected status is INCOMPLETE, never eligible for independent review.
6. Aggregate recoverability, addressability, and lineage outcomes independently.
7. Serialize a canonical JSON report and calculate SHA-256 over the exact UTF-8 bytes including the final newline.

## Key safety property

The engine does not allow its own synthetic observations to become independent evidence by declaration. The generated plan uses a placeholder reviewer and synthetic custody references; evidence records are explicitly unverified. The STEP-032 validator therefore reports INCOMPLETE. This is intentional and tested.

## Interpretation

The unified report makes a distinction between:
- **Model-level behavior:** what the declared synthetic dependencies and controls do.
- **Evidence quality:** whether observations have independently verified evidence and credible custody.
- **Experimental authorization:** a separate decision that this engine never grants.

The intervention matrix can show that dimensions are separable within this model. It cannot establish that a real system has no other channels or that information exists independently of all representations.

## Output and reproducibility

`run_unified_experiment(seed, trial_count)` returns the aggregate report, nested synthetic control summaries, intervention results, evidence gate, dimension totals, canonical JSON, and SHA-256 digest. Identical inputs reproduce identical report bytes.

The public report contains aggregate/control outputs and model-level observations, not the private assignment map or opaque tokens. The digest supports byte-integrity comparison only; it does not prove authorship or trusted time.

## Limitations

- Same-host subprocess and in-memory interventions are not security boundaries.
- No physical erasure, secure deletion, independent host, or external channel measurement occurs.
- Synthetic evidence is not independently verified.
- A finite canary inventory cannot prove that all information-bearing channels are absent.
- No primary assignments or UIET-EXP-001 blinded trial are generated or run.
- The engine always reports primary_trial_authorized=false, physical_removal_verified=false, and storage_independent_existence_established=false.

## Tests

Added nine tests for integration, conservative evidence-gate behavior, separate dimension aggregation, non-authorization, deterministic serialization, digest integrity, privacy boundaries, and input validation.

## Next step

STEP-036 should add a reviewed evidence-ingestion boundary for externally produced artifacts, with explicit provenance, cryptographic verification metadata, reviewer identity separation, and a manual approval state. The software must not equate a supplied signature or evidence reference with independent scientific validation.
