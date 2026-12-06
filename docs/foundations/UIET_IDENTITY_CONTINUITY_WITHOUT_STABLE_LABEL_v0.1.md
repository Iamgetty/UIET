# UIET STEP-053 — Identity continuity without a stable identity label

**Date:** 2026-12-06  
**Status:** Implemented; CI verification pending  
**Branch:** `research/phase-1-core-model`

## Research question

Can identity continuity be assessed when a label changes, is reused, or disappears, without substituting a hidden permanent identifier for the label?

## Distinctions

This stage separates five questions:

1. **Label continuity:** whether two observations carry the same displayed name or token.
2. **Credential continuity:** whether a cryptographic credential or authorized transition links them.
3. **Relational continuity:** whether independently described relations connect the observations.
4. **Referent continuity:** whether the observations concern the same underlying entity.
5. **Recognition continuity:** whether an observer can resolve the entity across observations.

None entails all the others. Equal labels are not evidence of identity, and a changed or absent label does not by itself disprove continuity.

## Implemented model

Added `src/uiet/identity_graph.py` and `tests/test_identity_graph.py`.

The model uses local observation-stage handles. These handles identify nodes in a bounded assessment only; they are not persistent identity IDs. Labels are descriptive metadata and are excluded from the continuity rule.

Evidence families are direct causal connection, mutual recognition, shared relation, authorized attestation, label match, and contradiction. Label match is deliberately non-supporting. An edge is only marked `SUPPORTED_WITHIN_MODEL` when at least two positive evidence families appear across at least two declared independence domains. The domain labels are supplied assertions; the code cannot establish that their operators, infrastructure, or information sources are genuinely independent.

Contradictions mark an edge contested. Multiple supported successors produce `AMBIGUOUS_SUCCESSORS`; multiple supported predecessors converging on one successor produce `MERGE_AMBIGUITY`. The algorithm does not select a winner by name, arrival order, or score. Missing evidence yields `INDETERMINATE`, not proof of discontinuity.

## Research outcomes and falsification pressure

The model can represent a transition despite a changed or missing label, and refuses to infer continuity from a reused label. It also represents split-like ambiguity and merge ambiguity. This is a formal evidence-accounting model, not discovery of a label-free identity invariant.

The threshold is a declared research policy, not a theorem. Two evidence families may share a hidden cause or common administrator. Independence-domain strings can be falsely declared. Direct causal claims and mutual recognition may themselves carry the identity information they are meant to establish. Therefore the implementation does not prove referent continuity, observer-independent identity, or information existence without representation.

## Limitations

- Stage references remain necessary to address observations within the assessment; they are local handles, not a solution to total erasure.
- Evidence provenance and independence are asserted, not externally authenticated.
- No trusted time, causal measurement instrument, external witness, or adversarial channel audit is included.
- No semantic identity criterion is derived from first principles.
- No primary UIET-EXP-001 assignments or trials were generated or executed.
- No claim of storage-independent information existence is established.

## Decision and next step

STEP-054 should examine information continuity when the representation itself changes or disappears. It must distinguish semantic preservation from byte-level lineage and from a decoder or relational key that quietly retains the information.
