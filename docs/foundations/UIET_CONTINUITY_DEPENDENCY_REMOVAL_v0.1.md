# UIET-STEP-023 — Continuity Dependency Removal

**Version:** 0.1  
**Date:** 2026-12-06  
**Status:** Executable controlled ablation harness; conventional dependencies only.

## 1. Objective

STEP-023 tests which declared components are necessary for recovery in the STEP-022 chained binary model. It also separates two questions that must not be conflated:

1. Can the information bytes be recovered?
2. Can those bytes still be addressed as belonging to a particular identity?

The experiment is a software control and dependency inventory. It is not the primary blinded UIET-EXP-001 trial and does not establish storage-independent existence.

## 2. Declared continuity dependencies

The chained model requires:
- current binary representation;
- transformation key;
- nonce seed;
- generation count;
- transformation algorithm and implementation;
- identity label and identity-to-record directory for identity-specific addressing.

The location label is descriptive in the current model and is not required for cryptographic reversal. This is itself a useful finding: changing a logical location label is not equivalent to physically moving information.

## 3. Implementation

Added:
- `src/uiet/dependency_ablation.py`
- `tests/test_dependency_ablation.py`

The harness builds a detached recovery record, removes one declared component at a time in an isolated immutable copy, and attempts recovery. Missing required decoding inputs yield ABSTAIN. It separately checks identity lookup through an explicit directory.

The standard suite includes:
1. intact control;
2. remove current representation;
3. remove key;
4. remove nonce seed;
5. remove generation count;
6. remove identity label.

No hidden fallback, fuzzy matching, or content-based identity inference is provided.

## 4. Expected outcomes

| Intervention | Byte recovery | Identity-specific addressability | Reason |
|---|---|---|---|
| Intact | Expected success | Yes | All declared state present |
| Remove current representation | Abstain | Directory entry may still exist | No current bytes to reverse |
| Remove key | Abstain | Yes | Transform cannot be inverted |
| Remove nonce seed | Abstain | Yes | Generation streams cannot be reconstructed |
| Remove generation count | Abstain | Yes | Reverse-chain length unknown |
| Remove identity label | Expected success | No | Bytes are recoverable, but this record cannot be selected by its identity |
| Remove directory entry | Not attempted by lookup | No | No explicit identity-to-record route |

These are expectations for this implementation, not universal claims about every possible UIET model.

## 5. Interpretation

This harness is designed to make a subtle distinction visible: the identity label is not required to reverse the byte transformation, but it is required by this explicit addressability mechanism. Conversely, possessing an identity label alone does not reconstruct the information value.

The key, seed, generation count and current representation remain conventional information-bearing dependencies. Removing any one prevents exact recovery in this chain implementation. This is evidence about the implementation's dependency structure, not proof that all possible information persistence must use these components.

## 6. Boundary and leakage requirements

A future physical or distributed experiment must inventory, at minimum:
- process memory and object references;
- files, databases, swap, caches and temporary directories;
- logs, telemetry, tracing, metrics and crash dumps;
- backups, snapshots, replicas and queues;
- environment variables, secrets managers and key stores;
- deterministic seeds, clocks, counters and host identifiers;
- network requests, DNS, proxies and shared services;
- operator/evaluator knowledge and test harness state;
- compiled code, model parameters and external context.

Unexpected recovery after an intervention is not evidence of a new substrate until all alternate channels are independently audited.

## 7. Results and status

The automated tests validate the declared software behaviour. They do not test physical erasure, secure memory zeroization, distributed node failure, independent trust domains, or real-time millisecond transitions. The primary blinded experiment remains blocked by the established readiness conditions.

## 8. Next step

Extend the harness to compare STEP-021 re-encoding and STEP-022 chained regeneration under the same intervention matrix. Then design a separately reviewed test of identity-specific recovery with independent evaluator custody. Any claim beyond conventional state dependency requires a predeclared prediction that differs from these controls.
