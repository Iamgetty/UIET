# UIET STEP-067 — Three-mechanism continuity comparison v0.1

## Research question

When observers receive different representations of the same claimed information, what operational evidence distinguishes (A) distributed fragments of one shared representation, (B) shared identity correspondence through a resolver, and (C) independent reconstruction from distinct constraints?

## Operational models

### A. Shared representation

Each observer receives a fragment with a representation identifier and byte offset. The evaluator reconstructs only if the fragments collectively cover the complete byte sequence and overlapping bytes agree. The result is collective; this version does not claim that each observer can independently recover the payload.

### B. Shared correspondence

Each observer supplies an identity-to-target correspondence. All links must bind the requested identity and resolve to one target. The payload must exist in the explicit resolver map. The model intentionally demonstrates that a link is not the target payload: the resolver remains an information-bearing dependency.

### C. Independent reconstruction

Each observer receives a distinct system of linear equations over GF(2). Gaussian elimination checks consistency and full rank. Each observer must independently obtain one unique solution, and all solutions must match. The constraints themselves carry enough information to determine the payload; this is a different encoding, not an absence of information.

## Implementation

- `src/uiet/continuity_mechanism_comparison.py`
- `tests/test_continuity_mechanism_comparison.py`

The evaluator returns a classification, recovered payload where justified, observer-level recoveries, explicit dependency identifiers, and limitations. Missing information produces insufficient evidence; conflicting fragments, targets, or reconstructed values produce contradictory evidence.

## Tests

Fourteen deterministic unit tests cover fragment aggregation and missing coverage, overlap conflicts, representation mismatch, resolver dependency and absence, conflicting correspondence, per-observer full-rank reconstruction, underdetermined and inconsistent systems, distinct equation encodings, conflicting observer results, duplicate observer IDs, and dependency reporting.

## Interpretation

All three mechanisms require surviving information-bearing state:
- fragments encode the payload collectively;
- a resolver stores the payload while correspondence addresses it;
- constraints encode enough bits to uniquely determine it.

The models therefore do not establish carrier-free existence, storage-independent existence, or a new physical substrate. They make the competing engineering explanations distinguishable and testable. A future experiment must add controlled erasure, channel inventories, leakage challenges, independently generated payloads, and preregistered scoring before any claim about an unanticipated mechanism is considered.

## Falsification and next work

A model is falsified for a test case if it recovers a payload when its specified necessary dependencies are absent, accepts contradictory evidence, or fails to recover when all declared sufficient inputs are present. The next research step should build adversarial dependency-ablation tests across all three models, then design an independent evaluator protocol. Do not reinterpret a failed inventory as proof that no information-bearing dependency exists.

No primary blinded experiment was executed. No external system was contacted. No merge to main or deployment occurred.
