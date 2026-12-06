# UIET-EXP-001 — Continuity Under Representation Removal

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Proposed; not executed  
**Related paper:** docs/papers/UIET_Research_Paper_v1.0.md  
**Research step:** UIET-STEP-004

## 1. Research question

Can a system manifest the correct information associated with an identity after the conventional representations and recovery channels identified within a defined system boundary have been removed?

## 2. Competing hypotheses

**H0 — Conventional persistence or reconstruction:** A successful recovery depends on at least one surviving representation, state, input, external service, or reconstruction pathway.

**H1 — UIET continuity hypothesis:** The identity-information distinction remains available through a mechanism not reducible to the conventional representations included in the experiment's operational inventory.

H1 is not supported merely because investigators fail to locate a representation. The system boundary, inventory, and detection procedures require independent scrutiny.

## 3. Safety and test values

Use synthetic, non-sensitive values only. Initial example:

- Identity A → BLUE
- Identity B → RED

For blinded trials, an experiment controller should generate assignments randomly and retain the answer key outside the system under test. The system and operators must not receive the mapping through labels, predictable identifiers, seeds, logs, test fixtures, or hidden configuration.

## 4. Experimental stages

### Stage A — Baseline operation

1. Create two synthetic identities.
2. Associate BLUE and RED respectively.
3. Manifest both values.
4. Confirm the expected mapping.
5. Record every state location and information-bearing channel used by the implementation.

**Purpose:** verify that the test harness behaves as expected. This is not a storage-independence test.

### Stage B — Process restart

1. Stop the application process.
2. Restart without intentionally clearing any configured persistence.
3. Attempt manifestation.
4. Record whether recovery succeeds and identify the surviving source of state.

**Purpose:** demonstrate the difference between process-local memory and configured persistence. Survival after restart is not evidence of storage independence if any conventional state remains.

### Stage C — Representation inventory and controlled removal

1. Define the system boundary and threat model before running the experiment.
2. Inventory process memory, files, databases, logs, caches, snapshots, backups, network services, replicas, keys, external records, hardware state, and deterministic reconstruction inputs.
3. Identify which channels can carry the value or distinguish the candidate values.
4. Remove or isolate each identified channel using a documented procedure.
5. Verify removal independently where feasible.
6. Restart in a clean, controlled environment.
7. Attempt manifestation without supplying the original values or hidden copies.

Do not claim that all possible representations have been removed unless the boundary and verification support that statement.

### Stage D — Blinded discrimination

1. Generate multiple identities and randomly assign values.
2. Keep the assignment mapping inaccessible to the system under test and operators.
3. Apply the documented removal procedure.
4. Request manifestation for randomly selected identities.
5. Compare outputs with the independently held assignment mapping.
6. Repeat with fresh assignments and clean runs.
7. Report every trial, including mismatches and failures.

A small number of successful guesses is not enough. The number of trials, chance baseline, output space, and statistical analysis must be specified before execution.

## 5. Controls

- **Positive control:** a conventional database-backed system expected to recover values while its database remains available.
- **Memory control:** an in-memory system expected to lose state after process termination.
- **Negative control:** a deliberately state-free system given no information-bearing input.
- **Reconstruction control:** a system allowed only the explicitly declared reconstruction inputs.
- **Blinding control:** an evaluator who does not know the assignment mapping during execution.

## 6. Required record for each run

Record:

- experiment and trial identifiers;
- source commit SHA;
- operating system, runtime, and hardware environment;
- configuration and environment variables;
- randomization procedure and seed custody;
- all allowed inputs;
- system boundary and state inventory;
- removal procedure and verification evidence;
- output for every requested identity;
- match/mismatch and abstention outcomes;
- logs, measurements, and relevant artifacts;
- operator identity/role and deviations;
- analysis method chosen before outcome inspection.

## 7. Interpretation rules

1. Recovery from a database, file, cache, backup, key, external service, retained process state, or other surviving representation is conventional recovery.
2. Deterministic reconstruction is not storage-independent if the distinguishing input or constraint survives in a representation.
3. Failure to recover weakens or rejects only the tested operational hypothesis under the tested conditions; it does not disprove every conceivable philosophical account of independent information existence.
4. A successful result requires independent replication, a complete audit of possible hidden channels, and comparison with alternative explanations.
5. No result should be described as proof of a non-spatial or non-physical domain unless the evidence specifically supports that claim.
6. A result that cannot be distinguished from chance or leakage is inconclusive.

## 8. Current readiness

The Phase 1 UIET engine uses ordinary Python process memory and cannot satisfy Stage C. The protocol is a design document, not a report of an executed experiment.

## 9. Exit criteria

The protocol may be considered ready for execution only after:

- the system boundary is defined;
- all state-bearing channels are inventoried;
- the positive, memory, negative, and reconstruction controls are implemented;
- randomization and blinding are tested;
- the analysis plan and repeat count are fixed before the trial;
- a separate reviewer has examined the procedure for leakage and hidden state.
