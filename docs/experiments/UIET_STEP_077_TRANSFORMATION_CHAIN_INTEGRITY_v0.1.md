# UIET STEP-077 — Transformation-chain integrity and hidden dependencies

**Date:** 2026-12-06  
**Type:** Deterministic audit of continuous reversible binary transformations, intermediate-state commitments, and dependency loss  
**Status:** Implemented and verified on research branch; full GitHub Actions suite passed (950 tests).

## Research question

Can a target remain exactly recoverable while its binary representation changes through a sequence of transformations, and which parts of that sequence must remain available for continuity to be demonstrated?

## Hypothesis

A declared sequence of reversible transformations can map an initial byte string through changing intermediate representations to a terminal representation. Exact recovery should be demonstrable when the operation order, transformation parameters, intermediate commitments, initial state, and terminal state are all available. Removing a necessary parameter or stage should prevent verification or recovery.

## Implementation

Added `src/uiet/transformation_chain_audit.py`:

- `TransformationInstruction` declares a stage ID, operation, and parameter.
- Supported reversible operations: repeating-key XOR, left rotation, and byte reversal.
- `build_transformation_chain` applies instructions and records SHA-256 commitments to every intermediate output.
- `audit_transformation_chain` independently recomputes each stage, checks its digest and terminal bytes, then applies inverse operations in reverse order.
- Outcomes distinguish `VERIFIED_RECOVERY`, `INVALID_CHAIN`, and `INSUFFICIENT_DEPENDENCY`.
- The audit reports stage IDs, initial and terminal digests, and explicit dependencies including XOR keys, rotation amounts, operation order, and intermediate digests.

Added `tests/test_transformation_chain_audit.py` with 14 deterministic tests covering mixed transformation chains, intermediate digest tampering, terminal mismatch, missing and incorrect keys, missing rotation amounts, reordered or removed stages, malformed digests, identity chains, duplicate IDs, invalid payloads, and reverse-stage recovery.

## Interpretation and limitations

This experiment demonstrates a bounded computational model of persistence through changing representations. The original bytes are recoverable from the terminal representation only because the declared inverse transformations and their parameters remain available. The keys, rotation amounts, stage ordering, intermediate digests, initial payload, and terminal payload are information-bearing dependencies in this model.

Intermediate SHA-256 digests detect divergence relative to the supplied chain; they do not prove external custody, trusted time, or that no alternate representation exists. The three transformations are illustrative and do not model arbitrary continuous processes, distributed networks, physical hardware, or sub-millisecond timing. No unknown transformation discovery, physical erasure, carrier-free persistence, or independent informational substrate is demonstrated.

A future discriminating experiment must compare (a) a complete transformation chain, (b) the same terminal representation with one required parameter removed, (c) a stage removed or reordered, and (d) a control where an independent exact copy survives. It must also inventory all information-bearing state before making any claim about absence.

## Experimental status

Deterministic software over synthetic byte strings only. No physical erasure, external system experiment, or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

## Related files

- `src/uiet/transformation_chain_audit.py`
- `tests/test_transformation_chain_audit.py`
- `docs/experiments/UIET_STEP_077_TRANSFORMATION_CHAIN_INTEGRITY_v0.1.md`
- `docs/RESEARCH_LOG.md`

**Branch:** `research/phase-1-core-model`
