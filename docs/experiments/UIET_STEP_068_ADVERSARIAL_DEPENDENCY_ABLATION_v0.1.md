# UIET STEP-068 — Adversarial dependency ablation across continuity mechanisms v0.1

## Research question

Which declared inputs are necessary for each of the three operational continuity mechanisms, and which inputs are redundant in a particular constructed case?

## Method

Added `src/uiet/mechanism_dependency_ablation.py` with isolated one-case-at-a-time interventions over STEP-067 inputs. Each result preserves the baseline assessment and the assessment after removal, records the removed dependency, and marks whether exact recovery was lost.

### A. Shared representation

Selected fragment records are removed by index. If the remaining fragments no longer cover every byte, recovery becomes insufficient. Duplicate overlapping fragments can be redundant when another fragment preserves the same byte values.

### B. Shared correspondence

Selected observer identity links and/or the shared resolver payload are removed. Removing one of multiple equivalent links may leave recovery intact. Removing the sole link or the resolver payload prevents recovery in this model.

### C. Independent reconstruction

Selected GF(2) equations are removed per observer. Each observer must retain a consistent full-rank system. Removing a pivot-bearing equation can make recovery underdetermined; removing a redundant equation need not affect recovery.

## Implementation and tests

- `src/uiet/mechanism_dependency_ablation.py`
- `tests/test_mechanism_dependency_ablation.py`

Fourteen deterministic tests cover necessary and redundant fragments, sole-fragment loss, invalid indices, redundant and sole correspondence links, resolver loss, missing intervention, full-rank loss, redundant equations, per-observer rank requirements, unknown observers, duplicate indices, and empty equation removals.

## Interpretation

The ablations establish necessity only relative to the declared model and test fixture. They demonstrate that redundancy can preserve recovery after a component is removed, while removal of a unique dependency can prevent recovery. They do not show that the dependency inventory is exhaustive, that hidden channels are absent, or that information exists without any information-bearing state.

A failed recovery after ablation is not evidence that the information itself ceased to exist in every possible ontology. It shows only that this evaluator can no longer reconstruct the payload from the remaining declared inputs.

## Limitations and next work

- The ablation harness is deterministic and in-process; it is not a physical erasure experiment.
- It does not discover hidden caches, side channels, external resolvers, observer memory, or covert encodings.
- It does not establish real-world independence between observers or systems.
- It does not implement the primary blinded experiment or alter its preregistration.
- A future step should model incomplete inventories, adversarial hidden-channel injection, and evaluator-side channel discovery before any stronger inference is attempted.

No primary blinded assignments or trials were generated or executed. No external system was contacted. No merge to `main` or deployment occurred.
