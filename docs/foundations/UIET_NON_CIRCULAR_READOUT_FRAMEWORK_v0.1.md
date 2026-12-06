# UIET STEP-028 — Non-Circular Correspondence Readout Framework v0.1

**Date:** 2026-12-06  
**Status:** Executable protocol-readiness validator implemented; no experiment authorized or run.

## Research question

If correspondence is hypothesized to exist independently of ordinary representation, what would count as identifying it without covertly supplying the association through a label, key, memory, model parameter, external lookup, environment, operator, or evaluator?

This step does not claim to solve that ontological problem. It defines a minimum protocol boundary and blocks a proposal when its declared design is circular or materially incomplete.

## Non-circular readout criterion

A candidate readout is non-circular at the protocol level only if:
1. The system under test (SUT) receives an opaque identity token and no assignment value or evaluator key.
2. Output labels and scoring are fixed before assignments are generated and before results are observed.
3. The proposed readout mechanism and all known dependencies are explicitly described.
4. Assignment generation is independent of the SUT's accessible state.
5. The evaluator retains the assignment key separately from the SUT.
6. Every known information-bearing channel is inventoried; each potentially assignment-bearing channel is independently tested with supporting evidence.
7. External lookup is disabled or separately audited. This initial validator blocks enabled external lookup.
8. Abstention and invalid-output treatment are preregistered.

This is protocol discipline, not proof that the criterion can be met in a real environment.

## Channel inventory

The executable model classifies channels as SUT state, software, network, physical environment, human operator, evaluator, randomization, or other. A channel that could carry assignment-correlated information requires an independence test and evidence reference. Missing inventory, duplicate identifiers, and unclassified channels prevent eligibility or require further review.

A checklist cannot prove completeness. Independent reviewers must inspect the real deployment boundary, process and host state, build artifacts, environment variables, caches, logs, backups, network routes, external services, operator access, timing, randomization, and evaluator custody. The inventory must expand when the actual architecture reveals new pathways.

## Readiness statuses

- **NOT_TESTABLE:** circularity, missing prerequisite, or unresolved potential information channel exists.
- **AUDIT_INCOMPLETE:** no direct blocker is found, but at least one channel needs further classification review.
- **ELIGIBLE_FOR_INDEPENDENT_REVIEW:** declared fields satisfy the validator. This is not permission to run a trial and does not certify real-world channel absence.

There is deliberately no “proven independent” or “H3 confirmed” status.

## Implementation and falsification

`src/uiet/readout_audit.py` validates the query boundary, preregistered outputs and criterion, mechanism description, evaluator-key separation, independent randomization, external lookup, and evidence for potential assignment-bearing channels. `tests/test_readout_audit.py` tests both eligible declarations and blocking cases.

A proposal fails this gate if it requires the expected answer, evaluator key, post-hoc mapping, undeclared lookup, or an untested channel that could carry assignment information. A result above chance after this gate still requires an independent leakage investigation and replication.

The validator checks declarations only. It cannot inspect a host, prove the inventory exhaustive, or establish physical erasure or independence. If no readout can be specified without a hidden carrier, H3 may remain a metaphysical postulate but has not become an empirical retrieval hypothesis.

## Current decision and next step

STEP-028 establishes a protocol-readiness validator, not an independent correspondence mechanism. UIET-EXP-001 remains blocked until independent reviewers verify evaluator separation, the actual channel inventory, leakage controls, and analysis validation. No primary assignments were generated; no blinded trial was run. No merge to `main` or deployment is authorized.

Next: construct and independently review a threat model of the actual SUT/evaluator architecture, tracing every input, output, state, network, human, timing, and environmental channel.
