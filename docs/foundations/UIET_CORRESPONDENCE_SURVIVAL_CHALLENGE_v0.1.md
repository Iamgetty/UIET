# UIET STEP-026 — Correspondence survival challenge v0.1

**Date:** 2026-12-06  
**Status:** Executable software ablation challenge; CI verification pending.

## Research question

When identity label, identity index, correspondence record, information value, lineage, and process state are independently removed, which dimensions remain recoverable in the declared system?

The harness reports identity recognition, information availability, correspondence resolution, identity-specific addressability, and lineage separately.

## Method and boundary

Added `src/uiet/correspondence_ablation.py` and `tests/test_correspondence_ablation.py`. The harness captures an explicit state record and applies one intervention at a time to an immutable copy. It never mutates the source snapshot and never searches alternate channels. Missing evidence yields ABSENT or ABSTAIN rather than guessed output.

Interventions: intact control; remove identity label; remove identity-to-correspondence index; remove correspondence record; remove information value; remove lineage; remove process state.

This is a declared-state software experiment. It does not securely erase physical memory or prove that every copy of data in a computer has been removed.

## Outcome semantics

- **RECOVERED:** the requested dimension is explicitly present and meets the declared check.
- **ABSENT:** the relevant declared field or record is absent.
- **ABSTAIN:** the system lacks sufficient declared evidence to make the requested association.

Addressability is true only when the queried identity matches, the index is present, and the correspondence record is present.

## Expected outcomes in this conventional model

| Intervention | Identity | Information | Correspondence | Addressable | Lineage |
|---|---|---|---|---|---|
| Intact | Recovered | Recovered | Recovered | Yes | Recovered |
| Identity label removed | Absent | Recovered | Abstain | No | Recovered |
| Index removed | Recovered | Recovered | Abstain | No | Recovered |
| Record removed | Recovered | Absent | Abstain | No | Absent |
| Information removed | Recovered | Absent | Recovered | Yes | Recovered |
| Lineage removed | Recovered | Recovered | Recovered | Yes | Absent |
| Process removed | Abstain | Abstain | Abstain | No | Abstain |

These are implementation-specific outcomes, not universal claims.

## Interpretation

A correspondence can remain represented when its information value is absent: the identity binding and correspondence record may still exist. That does not mean the original information can be reconstructed. Conversely, bytes may remain after the identity label is removed, but the model cannot safely claim which identity they belong to.

Removing process state causes abstention because this harness has no independent continuity provider. This is a result about the tested software boundary, not a claim that all possible forms of existence have ceased.

## Limitations

No physical or secure erasure, memory/cache/swap/backup/network inventory, independent host, hidden-channel audit, or primary blinded UIET-EXP-001 trial was performed. Recognition and addressability are not authorization. A future correct answer must trigger a hidden-channel investigation before it can count as evidence for independent correspondence.

## Next step

Specify a mechanism-neutral challenge with independent evaluator custody, randomized identity-to-value assignments, explicit allowed/prohibited channels, and a reviewed leakage audit. Primary blinded testing remains blocked until the existing preregistered readiness gates are met.

## Reproducibility

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Related files: `src/uiet/correspondence_ablation.py`, `tests/test_correspondence_ablation.py`, `docs/RESEARCH_LOG.md`.
