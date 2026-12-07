# UIET STEP-081 — Dependency-aware identity mechanism diversity

**Date:** 2026-12-07  
**Type:** Multi-mechanism evidence agreement and dependency-ablation audit  
**Status:** Implemented on research branch; CI verification pending.

## Research question

When multiple mechanisms claim continuity for the same identity and payload, do they provide distinct evidence, or do they quietly depend on the same underlying information-bearing state?

## Hypothesis

Mechanism labels alone are insufficient to establish independent corroboration. A useful audit must compare identity and payload agreement, mechanism diversity, and declared dependency overlap. Removing one evidence item should reveal whether multi-mechanism corroboration survives.

## Implementation

Added `src/uiet/mechanism_diversity_audit.py`:

- Defines three mechanism classes: cryptographic, distributed-relational, and independent-observation.
- Binds each evidence item to identity and payload SHA-256 digests.
- Includes a canonical unkeyed metadata digest to detect accidental or adversarial alteration of the supplied evidence record.
- Compares identity and payload agreement across evidence items.
- Reports pairwise dependency intersections and shared dependency identifiers.
- Distinguishes multi-mechanism evidence with disjoint declared dependencies from evidence with declared shared dependencies.
- Implements leave-one-evidence-item-out ablation to test whether the classification survives removal.
- Reports missing mechanism classes and explicit limitations.

Added `tests/test_mechanism_diversity_audit.py` with 20 deterministic tests covering three- and two-mechanism agreement, dependency overlap, duplicate mechanism labels, identity/payload conflict, empty and malformed inventories, duplicate IDs/dependencies, metadata tampering, pairwise intersections, ablation with and without redundant evidence, factory validation, digest binding, and limitation disclosure.

## Interpretation

This step makes a key distinction: three differently named mechanisms do not automatically constitute three independent sources. If their declared dependencies overlap, the evidence is classified as dependent. If two or more mechanism classes agree and their declared dependency identifiers are disjoint, the result is classified as multi-mechanism independent within this supplied model.

That classification is deliberately limited. Dependency identifiers are supplied by the caller. Disjoint labels do not prove independent operators, beneficial ownership, infrastructure, causal origins, or absence of hidden common dependencies. The metadata digest is unkeyed and is not authentication. The audit is therefore a dependency-inventory and ablation instrument, not proof of real-world independence.

## Limitations and non-claims

- No cryptographic signature verification is performed by this module; it compares supplied evidence metadata.
- No external identity authority, independent witness network, trusted time, or physical system is involved.
- A finite inventory cannot prove exhaustive absence of other channels or hidden state.
- No total-erasure continuity, carrier-free persistence, storage-independent existence, or validation of the UIET ontological proposition is demonstrated.

## Experimental status

Deterministic software over synthetic evidence records only. No external experiment or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

## Related files

- `src/uiet/mechanism_diversity_audit.py`
- `tests/test_mechanism_diversity_audit.py`
- `docs/experiments/UIET_STEP_081_MECHANISM_DIVERSITY_v0.1.md`
- `docs/RESEARCH_LOG.md`

**Branch:** `research/phase-1-core-model`
