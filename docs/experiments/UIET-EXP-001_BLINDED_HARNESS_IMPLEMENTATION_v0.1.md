# UIET Blinded Trial Harness — Implementation Note v0.1

**Date:** 6 December 2026  
**Status:** Implemented and unit-tested as an API-level simulation; not suitable for a primary blinded experiment  
**Related protocol:** `UIET-EXP-001_CONTINUITY_PROTOCOL_v0.1.md`  
**Pre-registration:** `UIET-EXP-001_PREREGISTRATION_v0.1.md`

## 1. Purpose

This implementation introduces the first software primitives for generating blinded synthetic identity trials, querying a system through a narrow interface, scoring outputs against a separately held evaluator key, and applying the pre-registered one-sided binomial threshold.

It is a calibration harness. It does not implement independent information existence or demonstrate post-erasure recovery.

## 2. Components

Implemented in `src/uiet/blinded_trial.py`:

- `generate_blinded_trials(count)`: creates unique opaque tokens and independently samples BLUE/RED assignments using Python's cryptographic random source.
- `Trial`: contains only a trial number and opaque token; it does not expose the assigned value.
- `EvaluatorKey`: holds the assignment mapping behind an evaluator-only API and scores a response vector.
- `QuerySystem`: protocol defining the single-token query interface.
- `run_blinded_queries(system, trials)`: passes tokens to the system, never the evaluator object; exceptions become ABSTAIN rather than disappearing from the record.
- `exact_binomial_upper_tail`: computes the exact upper-tail probability for a Binomial model.
- `analyze_result`: compares the p-value with the pre-registered alpha threshold.

The evaluator rejects duplicate identity queries, unknown tokens, invalid assignments, and response-count mismatches. Invalid output is treated as ABSTAIN and scored as incorrect in the primary accuracy denominator.

## 3. Security and isolation limitation

**This is not a secure separation boundary.**

The current implementation runs in one Python process. Python object privacy and separate function arguments are not security controls against a malicious or introspective process. The assignment key exists in process memory, and the module does not prevent filesystem, debugger, runtime, operating-system, operator, or side-channel access.

Therefore:

- Do not describe this harness as independently blinded in a security sense.
- Do not use it to claim that the answer key is inaccessible to the system under test.
- Do not execute the primary 400-trial representation-removal experiment with this in-process implementation.
- Treat it only as a unit-testable simulation of the data flow and scoring rules.

A primary experiment requires separate OS-level or machine-level trust domains, least-privilege credentials, controlled artifacts, network restrictions, independent key custody, and an external reviewer. Prefer a physically or administratively independent evaluator where feasible.

## 4. Statistical limitations

The exact binomial calculation assumes independent assignments and independent queries with a 0.5 chance baseline. Repeated tokens, adaptive queries, correlated outputs, token leakage, hidden state, or any other dependence invalidate the simple model.

The current implementation does not compute the pre-registered 99.9% confidence interval and does not implement a signed output lock or cryptographic artifact custody. Those remain required before the primary trial.

## 5. Verification

The test suite now includes tests for:

- unique token generation;
- invalid trial-count rejection;
- invalid assignment rejection;
- correct, incorrect, and abstention scoring;
- duplicate and unknown token rejection;
- query execution without passing the evaluator key;
- exception-to-abstention handling;
- exact binomial tail values;
- application of the pre-registered alpha threshold;
- invalid response handling.

GitHub Actions run [47629659632](https://github.com/Iamgetty/UIET/actions/runs/47629659632) completed successfully on Python 3.11. The full suite contains 26 tests: 8 core-engine tests, 7 conventional continuity-control tests, and 11 blinded-trial tests.

## 6. Next engineering gate

Before a primary trial:

1. Move evaluator key generation and custody into a separate trust domain.
2. Define a narrow, authenticated query protocol that transmits only opaque tokens.
3. Ensure the system-under-test cannot read evaluator storage, process memory, logs, environment, or network endpoints.
4. Add a frozen boundary manifest and leakage challenge.
5. Implement output locking and cryptographic digests before scoring.
6. Add exact confidence interval computation and independently validate the analysis script against simulated datasets.
7. Have an independent reviewer approve the setup and protocol.

**Conclusion:** The API-level blinded-trial flow is implemented and its software tests pass. Security-grade blinding and the actual continuity experiment remain unimplemented.
