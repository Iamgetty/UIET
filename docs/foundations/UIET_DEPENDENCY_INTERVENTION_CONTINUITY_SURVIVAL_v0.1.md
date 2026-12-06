# UIET STEP-031 — Dependency Intervention and Continuity Survival v0.1

**Date:** 2026-12-06  
**Status:** Executable model-level intervention evaluator implemented; CI verification pending.

## Research question

What happens to information recovery, identity-specific addressability, and continuity lineage when declared dependencies are removed or perturbed? These are separate observables. Recovering bytes does not prove that they belong to the queried identity. Addressing an identity does not prove its relationship to information survived. A successor path does not prove numerical identity.

## Three outcome dimensions

1. **Recoverability:** Can the exact information value be recovered under a declared criterion?
2. **Addressability:** Can the system select the information associated with the queried identity?
3. **Lineage:** Can the declared successor path from an earlier state to a later state be established?

Each dimension has its own claim, explicit dependency set, criterion, and evidence reference. The evaluator does not infer a missing dimension from another.

## Intervention semantics

An intervention names dependency identifiers declared in the inventory and treats them as unavailable for that run. Interventions may remove one dependency or combinations. The intact case provides a baseline.

- **NOT_ESTABLISHED:** at least one explicitly required dependency was intervened on.
- **ABSTAIN:** no dependency basis was declared, a dependency is unknown, or criterion/evidence is missing.
- **ESTABLISHED_WITHIN_MODEL:** all declared required dependencies remain available and a criterion/evidence reference is supplied.

The last outcome is scoped to the submitted model. It is not independent verification, and it does not mean a physical intervention occurred.

## Interpretation

If removing a representation prevents recovery while addressability and lineage remain, that is a dimension-specific dependency result. If removing an identity index prevents addressability but not raw recovery, the result separates value recovery from identity association. If removing history or process state blocks lineage, the declared continuity account remains process/history-dependent.

A claim with no declared dependencies abstains. This prevents ignorance about hidden channels from being converted into evidence for independence.

## Limitations

This harness does not erase memory, kill processes, delete physical replicas, manipulate networks, measure side channels, or verify that a declared dependency is truly absent. It evaluates interventions against declared dependency lists only. It cannot establish carrier-free persistence, storage-independent existence, or H3.

No primary assignments were generated and no UIET-EXP-001 blinded trial was run. No merge to main or deployment occurred.

## Next step

STEP-032 should define independent evidence protocols and positive, negative, and leakage controls for each outcome dimension. Only after the actual architecture and trust boundaries are independently reviewed should any primary experiment be considered.