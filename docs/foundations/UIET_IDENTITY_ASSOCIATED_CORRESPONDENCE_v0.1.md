# UIET STEP-025 — Identity-associated correspondence v0.1

**Date:** 2026-12-06  
**Status:** Executable conventional control and adversarial tests added; no independent correspondence mechanism demonstrated.

## 1. Research question

Can a system distinguish two identity-associated relationships when their information values are exactly equal, and can it preserve the independence of those relationships through evolution, unbinding, reassignment, and branching?

Example:

- identity A → BLUE
- identity B → BLUE

The values are equal. The identity-to-correspondence relations must nevertheless remain distinct if the model is to support independent evolution and addressability.

## 2. Distinctions

This step separates:

- **Identity:** the subject/reference being addressed.
- **Information value:** the bytes associated at a particular revision.
- **Correspondence:** the explicit relation record connecting an identity to an information value.
- **Addressability:** the ability to resolve an identity to its active correspondence.
- **Lineage:** a parent/child relation between correspondence records.
- **Authorization:** deliberately outside this minimal model; successful resolution does not grant permission to act on the information.

Equal information values do not imply equal identities or equal correspondence records. Conversely, different correspondence IDs are only software distinctions; they do not establish metaphysical or carrier-independent identity.

## 3. Executable model

Added `src/uiet/correspondence.py` and tests.

The in-memory ledger stores:
1. an explicit identity-to-correspondence index;
2. correspondence records containing an ID, identity, bytes, revision, and optional parent ID.

Supported operations:
- associate a new identity with information;
- resolve an identity;
- evolve one identity's information without changing another;
- unbind an identity while retaining the correspondence record;
- explicitly bind another identity to a retained correspondence ID;
- branch a correspondence into a distinct child record;
- inspect detached, read-only snapshots.

All of these operations use ordinary process memory and explicit mappings. The declared dependencies are therefore visible: identity index, correspondence records, process memory, and program implementation.

## 4. Adversarial questions and expected results

| Challenge | Expected result in this model | What it establishes |
|---|---|---|
| Two identities, equal bytes | Distinct correspondence IDs | Value equality does not collapse explicit associations |
| Evolve A | B remains unchanged | Independent records in this implementation |
| Remove A's binding | A becomes unaddressable; record remains | Addressability differs from record retention |
| Bind another identity to retained record | Requires explicit record ID | Reassociation is not inferred from equal content |
| Branch A to B | New record with parent link | Lineage is not numerical identity |
| Evolve branch B | A remains unchanged | Branch records are independently mutable |

## 5. Interpretation

The implementation solves a narrow engineering problem: explicit correspondence records can keep equal-valued associations distinct. It does so by storing distinct IDs and a lookup index. It is therefore a conventional representation-dependent control, not evidence that correspondence can exist without a carrier.

The key research gap remains: what could preserve or re-establish a specific correspondence if the index, records, memory, backups, keys, logs, and every other information-bearing channel were absent? This step does not answer that question.

A further conceptual distinction emerges from branching. A child correspondence can inherit the parent's value and lineage without being numerically identical to its parent. The model deliberately represents lineage separately from identity.

## 6. Falsification and next steps

A future candidate for independent correspondence must provide a mechanism and predictions that differ from explicit mappings. It must survive or predictably respond to:
- equal-value identities;
- identity-label mutation and reassignment;
- unbinding and restart;
- duplicate or branching successors;
- record/index removal;
- independent evaluator assignment;
- complete inventory of memory, process state, storage, caches, indexes, logs, backups, network channels, external services, and learned parameters.

A resolver that returns the right value from an undisclosed channel is not evidence of independent correspondence. An unexplained correct answer is a prompt for channel discovery, not a scientific conclusion.

## 7. Limitations and safety

This is a single-process Python model. It does not model physical erasure, secure memory zeroization, independent hosts, trusted execution, cryptographic security, or real-time behavior. It is not intended for real data protection. The primary blinded UIET-EXP-001 trial remains blocked by its preregistered isolation, leakage, evaluator-separation, analysis-validation, and independent-review requirements.

## 8. Reproducibility

Run:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Files: `src/uiet/correspondence.py`, `tests/test_correspondence.py`, `docs/RESEARCH_LOG.md`.
