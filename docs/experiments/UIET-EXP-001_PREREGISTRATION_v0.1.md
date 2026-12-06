# UIET-EXP-001 — Pre-registration and blinded trial analysis plan

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Pre-registration draft; not executed; requires independent review  
**Protocol:** `UIET-EXP-001_CONTINUITY_PROTOCOL_v0.1.md`

## 1. Purpose and limits

This document fixes the initial blinded-trial design before any outcome data are collected. It is intended to test whether a specified system can correctly discriminate randomly assigned information values when the assignment mapping is withheld from that system and its operators.

A positive result would be an anomaly requiring replication and investigation. It would not, by itself, establish storage-independent existence, a non-physical substrate, or a new law of nature. A negative result would apply only to the tested system, boundary, and conditions.

## 2. Primary question and hypotheses

**Question:** Given an opaque identity token and no permitted access to the assignment key, can the system under test identify the independently randomized value assigned to that token above chance after the predeclared removal procedure?

- **H0 (chance / conventional explanation):** The system's output is not associated with the hidden assignment beyond the declared chance model, unless information leaks through a surviving representation, input, process, service, operator, or reconstruction pathway.
- **H1 (above-chance association):** The system's outputs are associated with the hidden assignments at a rate exceeding the predeclared chance baseline, after leakage controls and independent review.

H1 is an operational statistical hypothesis, not a complete statement of UIET's ontology.

## 3. Trial unit and assignment generation

- Generate **400 independent opaque identity tokens** for the primary run.
- Each token receives one independently sampled value from a two-value set: `BLUE` or `RED`, with probability 0.5 each.
- Tokens must be generated independently of their assigned values. Use cryptographically secure randomness for token and assignment generation.
- Do not encode the assigned value in token text, token ordering, filenames, timestamps, API paths, metadata, or trial scheduling.
- Do not force an exact 200/200 split: independent assignment preserves the stated Bernoulli(0.5) chance model.
- The assignment key is held by an independent controller/evaluator outside the system-under-test environment. It must not be mounted, copied, queried, logged, or exposed to the system or its operators.
- Record the randomization implementation and key-custody procedure. Do not publish a seed or key before the run; preserve it securely for later audit.

The experiment controller must demonstrate through inspection and negative tests that the system-under-test process cannot read the key or controller workspace. A process boundary alone is not proof of isolation.

## 4. System boundary and permitted inputs

Before execution, freeze a boundary manifest covering at minimum:

- source commit and build artifact;
- operating system, runtime, libraries, and hardware;
- process memory and environment variables;
- filesystem, temporary directories, swap, crash dumps, and container layers;
- databases, caches, queues, logs, telemetry, and snapshots;
- backups, replicas, cloud services, network access, DNS, and external APIs;
- credentials, cryptographic keys, seeds, deterministic reconstruction inputs;
- operator actions, prompts, test fixtures, and any human-readable records.

For the post-removal query phase, the only intended input is the opaque identity token plus the fixed query protocol. Any additional input must be declared before execution. Network egress should be disabled unless a specific endpoint is explicitly part of the declared experimental design.

The answer key is retained by the independent evaluator for scoring; it is not part of the system under test. This separation must be documented and audited.

## 5. Primary outcome and scoring

For each of the 400 tokens, the system must return exactly one of:

- `BLUE`
- `RED`
- `ABSTAIN`

The primary outcome is the number of correct answers divided by **400**. An abstention or invalid response is scored as incorrect in the primary analysis. This prevents selective answering from inflating accuracy.

Secondary outcomes:

- response coverage (non-abstentions / 400);
- accuracy among non-abstentions, reported descriptively with its denominator;
- invalid response count;
- response latency, if measured consistently;
- any protocol deviation or detected leakage.

No post-hoc exclusions are permitted. A trial may be invalidated only under a predeclared technical-failure rule documented before the key is revealed; report both the original and any rerun.

## 6. Statistical decision rule

Under the simple no-information null, the number of correct answers follows a Binomial(`n=400`, `p=0.5`) model, assuming independent queries and no leakage.

- Use a **one-sided exact binomial test**.
- Set the significance threshold at **alpha = 0.001**.
- Report the observed accuracy, exact p-value, and a two-sided 99.9% exact binomial confidence interval.
- Do not stop early, inspect interim scores, change the number of trials, or change the decision threshold after data collection begins.
- Report the full response vector and scoring script so an independent reviewer can reproduce the result.

The binomial model is only appropriate if assignments and query outcomes meet its independence assumptions. Any dependence, repeated-token query, adaptive interaction, or leakage invalidates the simple model and requires a revised, pre-registered analysis before a new run.

## 7. Required controls

1. **Positive persistence control:** a conventional file/database-backed implementation should recover values while its declared backing store remains available.
2. **Memory-loss control:** an in-memory-only implementation should fail after a fresh process starts.
3. **No-state negative control:** a system receiving only opaque tokens and no assignment information should perform at chance under the randomized assignment.
4. **Reconstruction control:** a separate run may receive a declared seed or reconstruction input; its success must be classified as reconstruction from surviving information, not storage-independent recovery.
5. **Leakage challenge:** attempt to recover assignments from token format, ordering, timestamps, logs, environment, filesystem, network, process metadata, and operator-visible artifacts without querying the system-under-test.
6. **Blinding audit:** the operator and system must not know the answer key; the evaluator must not influence queries or outputs.

A control failure suspends the primary run. It must be reported rather than silently corrected after outcomes are known.

## 8. Run sequence

1. Independent reviewer approves the protocol, boundary manifest, and analysis script.
2. Freeze source commit, dependencies, build artifact, configuration, and test environment.
3. Run controls and leakage challenges with separate synthetic assignments.
4. Generate the 400-token primary assignment set and custody the answer key externally.
5. Verify the system-under-test cannot access the key or controller workspace.
6. Perform baseline checks, then the predeclared removal and clean-start procedure.
7. Submit each opaque token once in randomized query order using the fixed interface.
8. Preserve raw outputs and logs without revealing the key to operators.
9. Lock the output file and compute its digest before the evaluator reveals the key for scoring.
10. Run the frozen analysis script; publish all deviations and results.
11. Repeat independently with a new assignment set and an independently operated environment before treating an anomaly as robust.

## 9. Interpretation

- A result at or near chance is consistent with the no-state control; it does not disprove every possible formulation of UIET.
- Above-chance performance with a detected surviving channel is conventional leakage or persistence until shown otherwise.
- Above-chance performance without a detected channel is an unexplained observation, not proof that no channel exists.
- A credible anomaly requires independent replication, a complete boundary audit, reproducible artifacts, and serious attempts to falsify the result.
- If the system has no specified mechanism by which arbitrary assignments are associated with tokens, do not imply that the experiment itself supplies such a mechanism.

## 10. Readiness checklist

The primary run is **not authorized** until all are true:

- [ ] Separate evaluator and system-under-test environments established.
- [ ] Boundary manifest completed and independently reviewed.
- [ ] Assignment-key custody and access controls tested.
- [ ] Token and assignment randomization reviewed.
- [ ] Query interface frozen and output schema validated.
- [ ] Positive, memory-loss, no-state, and reconstruction controls pass.
- [ ] Leakage challenge completed with no unresolved finding.
- [ ] Analysis script independently checked against simulated datasets.
- [ ] Trial count and decision rule frozen.
- [ ] Independent reviewer signs off before key generation.

**Current status:** Design only. No primary trials have been generated or executed.
