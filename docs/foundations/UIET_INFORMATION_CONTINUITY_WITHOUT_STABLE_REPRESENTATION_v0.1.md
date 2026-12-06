# UIET STEP-054 — Information continuity without stable representation

**Date:** 2026-12-06  
**Status:** Implemented; CI verification pending  
**Branch:** `research/phase-1-core-model`

## Research question

Can information remain continuous when its binary representation changes or disappears, and how can such continuity be distinguished from byte preservation, reversible encoding, semantic agreement, or unsupported assertion?

## Four different claims

1. **Byte identity:** two observations have the same byte digest. This says nothing by itself about meaning or where bytes are held.
2. **Reversible representational lineage:** a declared transformation connects two different representations and a verified inverse recovers the predecessor under listed dependencies.
3. **Semantic correspondence:** a declared semantic criterion passes across representations. This does not prove exact recovery or universal preservation of meaning.
4. **Independent existence:** information exists without depending on any information-bearing representation or equivalent relation. STEP-054 does not demonstrate this claim.

## Implementation

Added `src/uiet/representation_continuity.py` and `tests/test_representation_continuity.py`.

The evaluator binds evidence to exact predecessor and successor observation references. It validates SHA-256 digest syntax and distinguishes:

- `SAME_BYTES`
- `REVERSIBLE_LINEAGE`
- `SEMANTIC_CORRESPONDENCE`
- `ASSERTION_ONLY`
- `INDETERMINATE`
- `CONTRADICTED`

Reversible lineage requires changed representations, a named mechanism, an asserted verified inverse, and a non-empty dependency inventory. The dependency inventory is surfaced rather than hidden. Semantic validation requires a named criterion and a passing result. Semantic success alone never sets the reversible-lineage flag. Contradiction overrides positive claims.

## What the model exposes

A changing representation can preserve recoverability while still depending on a key, nonce, generation counter, algorithm, or other state. A successful decode therefore does not establish that information existed independently of its representation.

Likewise, a semantic test may preserve selected properties while discarding other distinctions. Any claim of semantic continuity is conditional on the criterion's scope, evaluator independence, and sensitivity to information loss.

## Limitations

- The evaluator consumes evidence claims; it does not itself execute or independently verify the inverse transformation.
- SHA-256 digest equality is treated as byte equality under collision-resistance assumptions.
- Evidence-domain and dependency declarations are supplied, not externally authenticated or proven exhaustive.
- The model does not define meaning independently of observers or evaluation criteria.
- It does not establish continuity after total removal of all representations, mechanisms, relations, and state.
- It does not establish storage-independent information existence or authorize the primary blinded experiment.

## Decision and next step

STEP-055 should examine relational persistence: whether a relationship can preserve distinguishability without being an equivalent information-bearing representation. It must identify what the relation itself encodes, and what would make it experimentally different from a hidden record, key, causal trace, or decoder.
