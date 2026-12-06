# UIET-STEP-013 — Synthetic Correspondence Challenge Protocol

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Local control harness implemented; no primary experiment authorized or run

## 1. Purpose

This protocol operationalizes the intervention matrix from STEP-012 using synthetic identities and independently randomized four-valued assignments. Its purpose is to verify that the software challenge can distinguish declared conventional controls under named interventions.

It is **not** a test of storage-independent existence, and it is not UIET-EXP-001. The current implementation places evaluator and resolver in one Python process and is not securely blinded.

## 2. Research question

Can a controlled challenge deliver only opaque identity tokens and a declared intervention to a resolver, then score its outputs against assignments held by an evaluator interface that is not passed to the resolver?

Can the same challenge detect the expected failure signatures of explicit-mapping and candidate-carrier controls?

## 3. Trial design

- Generate a configurable number (N) of opaque, high-entropy identity tokens.
- Independently assign one of four labels: BLUE, RED, GREEN, or GOLD.
- Do not force equal counts per label; assignments are independently sampled.
- Randomize public trial order.
- Public trial objects contain trial ID and identity token only.
- Evaluator key maps tokens to assignments.
- Resolver receives identity token and one declared intervention condition.
- Valid outputs are the four labels or ABSTAIN.
- Exceptions and invalid outputs become ABSTAIN.
- Evaluator scores each condition; abstentions count as not correct.

Four-valued assignments are useful for exposing accidental binary assumptions and reducing the possibility that a resolver succeeds by exploiting a fixed two-class convention. They do not, by themselves, guarantee statistical power or secure blinding.

## 4. Intervention conditions

The harness defines five condition labels:

1. **INTACT:** no named intervention is applied.
2. **EXPLICIT_MAPPING_REMOVED:** remove the explicit mapping representation under test.
3. **CANDIDATE_CARRIER_SCRAMBLED:** scramble a pre-identified candidate carrier.
4. **CONTEXT_CHANGED:** alter a declared context variable according to a protocol fixed before the trial.
5. **RESOLVER_RESTARTED:** restart the resolver under a predeclared process and state-reset procedure.

The harness passes the condition label to the resolver. It does not itself delete files, scramble memory, alter a physical environment, or restart an operating-system process. Each intervention must be implemented by the experiment operator and independently verified. A label without the corresponding intervention is not evidence that the intervention occurred.

## 5. Synthetic control systems

The tests include deliberately simple controls:

- **ExplicitMappingControl:** retrieves from an ordinary in-memory mapping and abstains when the explicit-mapping-removed condition is supplied.
- **CandidateCarrierControl:** retrieves from a simulated carrier mapping and abstains when that carrier is declared scrambled.
- **NoStateControl:** has no assignment-bearing state and always abstains.
- **BrokenControl:** raises an exception; the runner must fail closed to ABSTAIN.

These controls validate protocol plumbing and expected software signatures. They do not simulate all real-world leakage channels or prove that a future resolver is free of them.

## 6. Expected control signatures

| Control | INTACT | Explicit mapping removed | Candidate carrier scrambled |
|---|---|---|---|
| Explicit mapping | Correct retrieval | ABSTAIN | Correct retrieval unless another dependency is affected |
| Candidate carrier | Correct retrieval | Correct retrieval if carrier survives | ABSTAIN |
| No-state | ABSTAIN | ABSTAIN | ABSTAIN |

CONTEXT_CHANGED and RESOLVER_RESTARTED are defined protocol conditions, but their operational meaning and expected effects must be specified for each concrete system before use.

## 7. Scoring

For each condition:
- report trial count;
- report correct, incorrect, and abstention counts;
- report accuracy as correct divided by total trials;
- count abstentions as not correct.

The harness does not perform inferential hypothesis testing or produce confidence intervals. Any confirmatory experiment must pre-register its outcome, null distribution, sample size, multiple-comparison handling, missing-data treatment, stopping rule, and analysis code before assignments are generated.

## 8. Blinding and security limitations

The current implementation uses a separate evaluator-key class and does not pass that object to the resolver method. This is API-level separation only.

It does not provide:
- a separate evaluator machine or administrative trust domain;
- secure key custody;
- protection against Python introspection or process-memory inspection;
- network, timing, environment, or operator leakage controls;
- independently witnessed intervention execution;
- signed or trusted-timestamped artifacts;
- an independent leakage audit.

Therefore, do not generate or run primary UIET-EXP-001 assignments with this harness. The existing primary trial remains blocked pending independent evaluator/SUT separation, leakage review, and independent protocol review.

## 9. Files and implementation

- Harness: `src/uiet/correspondence_challenge.py`
- Tests: `tests/test_correspondence_challenge.py`
- Candidate mechanisms: `docs/foundations/UIET_CANDIDATE_CORRESPONDENCE_MECHANISMS_v0.1.md`

The test suite checks random opaque-token generation, assignment validation, declared intervention propagation, explicit mapping and candidate-carrier control signatures, no-state abstention, exception handling, invalid outputs, duplicate tokens, and unknown tokens.

## 10. Interpretation boundary

A passing control test establishes only that the local harness behaves as coded for those synthetic controls. It does not establish:
- that a physical or metaphysical correspondence exists;
- that all conventional carriers have been removed;
- that a resolver can recover new independently randomized assignments;
- that M4 is true;
- or that a finite audit proves the absence of all information-bearing state.

A future experiment must report the precise boundary examined. “No identified carrier found within the declared boundary” is defensible; “no information-bearing state exists anywhere” is not supported by this protocol.

## 11. Readiness gates before any empirical challenge

1. Define each intervention in executable, independently verifiable terms.
2. Inventory all potential assignment-bearing channels.
3. Separate evaluator and resolver into independent trust domains.
4. Have an independent reviewer inspect blinding, leakage, and scoring.
5. Freeze and hash protocol, code, and analysis before assignment generation.
6. Validate positive, negative, and adversarial leakage controls.
7. Pre-register hypotheses, sample size, statistical analysis, and stopping rules.
8. Obtain explicit approval before generating primary assignments.

## 12. Current conclusion and next step

STEP-013 supplies a local mechanism-neutral challenge interface and conventional synthetic controls. The implementation can check whether named intervention conditions produce expected control signatures. It cannot itself enforce those interventions or establish independent continuity.

Next, refine the intervention definitions and threat-boundary inventory, then obtain independent review of a genuinely separated evaluator/resolver architecture. Do not treat local unit tests as an empirical UIET result.
