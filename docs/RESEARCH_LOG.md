# UIET Research Log

This file is the chronological record of research steps. Add a new entry for every meaningful conceptual, mathematical, implementation, experimental, or documentation step. Do not silently rewrite earlier outcomes; append corrections and superseding conclusions.

## Entry format

Each entry must record a step ID and date; research question or hypothesis; objective; method and system boundary; expected observation; actual result; interpretation; limitations and alternative explanations; decision and next step; and related files, tests, data, and commit.

## UIET-STEP-000 — Project initialization

**Date:** 2026-12-06  
**Type:** Repository baseline  
**Status:** Completed

- Repository: Iamgetty/UIET
- Default branch: main
- Initial repository contained only README.md with the project heading.
- No existing application, test suite, architecture, or dependency configuration was present.
- No existing project files were overwritten.

**Decision:** Create an isolated research branch and establish a minimal, auditable foundation before attempting a novel persistence mechanism.

## UIET-STEP-001 — Conceptual framework consolidation

**Date:** 2026-12-06  
**Type:** Conceptual proposal  
**Status:** Working framework documented

**Question:** Can information existence, identity association, continuity, recognition, authorization, and manifestation be treated as distinct concepts?

**Working result:** The framework adopts six provisional principles: Independent Existence, Identity Association, Continuity, Relational Continuity, Manifestation, and Controlled Accessibility.

**Key unresolved issue:** The continuity problem—how exact distinctions remain available if all information-bearing representations are absent.

**Limitations:** These are conceptual proposals, not empirical findings.

## UIET-STEP-002 — Phase 1 computational reference model

**Date:** 2026-12-06  
**Type:** Computational model  
**Status:** Code committed; tests authored but execution not yet independently verified

**Objective:** Implement identity creation, recognition, association, authorization, information evolution, and manifestation as separate operations.

**Implementation:** src/uiet/core.py, with eight unit tests in tests/test_core.py.

**System boundary:** One Python process. Identities, associations, information values, and grants are held in in-memory dictionaries.

**Expected observation:** The reference model should preserve association identifiers during information evolution and deny access without the relevant grant.

**Actual result:** The implementation and test cases were committed. The tests have not yet been executed in a verified Python environment. No test-pass claim is made.

**Interpretation:** This is a conventional software behavior model only. Process termination destroys its state.

**Limitations:** No storage independence, independent informational domain, or post-erasure recovery is demonstrated.

**Commit:** 3a04a614d5b239c7752991f318fc33957b3b8fe5  
**Branch:** research/phase-1-core-model

## UIET-STEP-003 — Foundational research paper

**Date:** 2026-12-06  
**Type:** Research synthesis  
**Status:** Version 1.0 drafted and committed

**Objective:** Consolidate the proposition, definitions, principles, competing identity models, formal vocabulary, continuity problem, related research, experimental programme, limitations, and research governance.

**Primary decision:** Treat UIET as a conceptual hypothesis and research programme, not an established scientific theory.

**Record:** docs/papers/UIET_Research_Paper_v1.0.md

## UIET-STEP-004 — Continuity experiment protocol

**Date:** 2026-12-06  
**Type:** Experimental protocol design  
**Status:** Proposed; not executed

**Question:** Can a system manifest the correct information associated with an identity after identified conventional representations and recovery channels have been removed?

**Method:** Define baseline, restart, representation inventory/removal, and blinded discrimination stages with conventional positive, memory, negative, reconstruction, and blinding controls.

**Result:** Protocol drafted. No experiment has been run and no empirical result is claimed.

**Limitations:** The system boundary and inventory must be reviewed; failure to locate a representation is not proof that no representation remains.

**Record:** docs/experiments/UIET-EXP-001_CONTINUITY_PROTOCOL_v0.1.md and docs/experiments/UIET-STEP-004_CONTINUITY_PROTOCOL.md

**Next step:** Execute Phase 1 unit tests, then implement a controlled continuity test harness and pre-register its analysis plan.

## UIET-STEP-005 — Phase 1 automated test verification

**Date:** 2026-12-06  
**Type:** Software verification  
**Status:** Passed

**Question:** Does the Phase 1 reference engine satisfy the eight authored unit-test cases for its documented identity, association, authorization, evolution, and manifestation behaviours?

**Objective:** Execute the existing unit suite in a reproducible CI environment and record the result.

**Method and system boundary:** GitHub Actions on `ubuntu-latest`, Python 3.11, checked-out repository source, and the command `PYTHONPATH=src python -m unittest discover -s tests -v`. The tests exercise the Python process-local reference engine; they do not test storage-independent existence.

**Expected observation:** All eight unit tests complete successfully.

**Actual result:** GitHub Actions workflow `UIET tests`, run [47628495480](https://github.com/Iamgetty/UIET/actions/runs/47628495480), completed with conclusion `success`. The `unit-tests` job and its `Run unit tests` step both completed successfully.

**Interpretation:** The eight authored tests pass in the recorded CI environment. This verifies only the tested software behaviours and does not establish persistence across process termination, representation removal, or storage-independent information existence.

**Limitations:** The current engine continues to store all state in ordinary in-process dictionaries. No continuity experiment has been executed. The CI result is not an independent scientific replication.

**Decision and next step:** Treat Phase 1 software verification as complete. Proceed to harden the continuity experiment harness: specify a measurable system boundary, randomized hidden assignments, conventional positive/memory/negative/reconstruction controls, leakage checks, a pre-registered trial count, and analysis criteria before execution.

**Related files:** `src/uiet/core.py`, `tests/test_core.py`, `.github/workflows/tests.yml`, `docs/experiments/UIET-EXP-001_CONTINUITY_PROTOCOL_v0.1.md`  
**CI commit:** `cdd8f07eada96e55c1d23f8d862cbccc380f5413`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-006 — Conventional continuity control backends

**Date:** 2026-12-06  
**Type:** Experimental harness implementation and software verification  
**Status:** Implemented; automated tests passed

**Question:** Can the experiment harness distinguish process-local memory from conventional file-backed and database-backed persistence, and correctly observe loss after removal of the tested representation?

**Objective:** Implement calibration controls for the continuity protocol before attempting blinded representation-removal trials.

**Implementation:** Added `InMemoryControl`, `JsonFileControl`, `SQLiteControl`, and `NoStateControl` in `src/uiet/continuity_controls.py`. Added seven tests in `tests/test_continuity_controls.py`.

**Method and system boundary:** GitHub Actions on `ubuntu-latest`, Python 3.11, with the existing unittest discovery command. Temporary directories isolate the JSON and SQLite test artifacts. The control implementations use only standard-library Python components.

**Expected observation:** In-memory state is absent in a new instance; JSON and SQLite mappings survive a new instance while their backing files remain; deleting those files removes the tested recovery path; the no-state control cannot recover the mapping.

**Actual result:** Workflow run [47628591539](https://github.com/Iamgetty/UIET/actions/runs/47628591539) completed successfully. The full test suite, comprising eight Phase 1 tests and seven continuity-control tests (15 total), passed.

**Interpretation:** The controls exhibit the expected behaviour for the specific conventional state channels implemented. The negative control cannot recover an arbitrary mapping when it receives no mapping or reconstruction input. This is a calibration result, not evidence that every possible representation has been removed or that UIET exists independently of storage.

**Limitations:** No blinded randomized assignment, full environment inventory, external-channel audit, or independent review has been performed. The control tests use fixed synthetic assignments and are not the actual continuity experiment.

**Decision and next step:** Add a blinded trial controller with opaque random identity tokens, randomized assignments, a separately held answer key, and explicit leakage checks. Predefine trial count and chance-level analysis before any representation-removal claim.

**Related files:** `src/uiet/continuity_controls.py`, `tests/test_continuity_controls.py`, `docs/experiments/UIET-EXP-001_CONTROL_IMPLEMENTATION_v0.1.md`, `docs/experiments/UIET-EXP-001_CONTINUITY_PROTOCOL_v0.1.md`  
**CI run:** [47628591539](https://github.com/Iamgetty/UIET/actions/runs/47628591539)  
**Branch:** `research/phase-1-core-model`


---

## Append-only rule

Future entries should be appended below. If an earlier entry contains an error, add a dated correction entry that references its Step ID. Preserve the original record so the research history remains auditable.


## UIET-STEP-007 — Blinded continuity experiment pre-registration

**Date:** 2026-12-06  
**Type:** Experimental design and statistical pre-registration  
**Status:** Drafted; not executed; independent review required

**Question:** Can a defined system correctly identify randomly assigned information associated with opaque identity tokens when the assignment key is withheld and the declared conventional state channels have been removed?

**Objective:** Fix the primary trial design, chance model, scoring, and decision criteria before collecting outcomes.

**Method:** Drafted a 400-query blinded protocol with independently randomized two-value assignments, opaque tokens, separate evaluator key custody, a declared system-boundary manifest, predeclared controls, and a one-sided exact binomial test at alpha 0.001. Abstentions and invalid outputs count as incorrect in the primary analysis. No interim stopping or post-hoc exclusions are permitted.

**Actual result:** The pre-registration document was committed. No primary assignment set was generated, no blinded trial was run, and no empirical result is claimed.

**Interpretation:** The design makes the chance baseline and several leakage pathways explicit. It does not establish that all possible information-bearing channels can be inventoried or removed. Above-chance performance would initially be an unexplained observation requiring replication and further falsification, not proof of a storage-independent substrate.

**Limitations:** Separate evaluator custody and environment isolation have not yet been implemented or independently audited. The 400-query binomial model assumes independent randomized assignments and queries; any dependence or leakage invalidates the simple analysis. Independent reviewer approval remains outstanding.

**Decision and next step:** Implement the experiment controller as two isolated roles (assignment/evaluator and system-under-test), add leakage tests and analysis-script validation using simulated data, and obtain independent review before any primary run.

**Record:** `docs/experiments/UIET-EXP-001_PREREGISTRATION_v0.1.md`  
**Commit:** 4a15b5e030277501e2f0e225b3f5e299fc5fb1df  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-008 — Blinded trial harness primitives

**Date:** 2026-12-06  
**Type:** Experimental harness implementation and software verification  
**Status:** Implemented; automated tests passed; security-grade blinding not implemented

**Question:** Can the pre-registered blinded trial data flow and scoring rules be represented in a testable software interface without passing evaluator key material to the query-system interface?

**Objective:** Implement opaque token generation, evaluator-side assignment scoring, a minimal query interface, fail-closed output handling, and the pre-registered binomial decision calculation.

**Implementation:** Added `src/uiet/blinded_trial.py` and `tests/test_blinded_trial.py`. Added implementation note `docs/experiments/UIET-EXP-001_BLINDED_HARNESS_IMPLEMENTATION_v0.1.md`.

**Method and system boundary:** GitHub Actions on `ubuntu-latest`, Python 3.11, standard-library implementation, and the repository unittest discovery command. The code runs in one Python process; evaluator and query-system objects are separate APIs but not isolated security domains.

**Expected observation:** Unique opaque tokens are generated; assignment values are held by the evaluator API; query interface receives only tokens; invalid outputs and exceptions become abstentions; evaluator scoring rejects duplicate and unknown tokens; exact binomial tail calculation matches known small examples.

**Actual result:** GitHub Actions run [47629659632](https://github.com/Iamgetty/UIET/actions/runs/47629659632) completed successfully. The full suite contains 26 tests (8 core engine, 7 conventional continuity-control, 11 blinded-harness tests). All passed.

**Interpretation:** The software data flow and scoring primitives behave as tested. This is a simulation and API-level separation only. Python object privacy does not provide a security boundary; the answer key is still in the same process and could be exposed through runtime introspection, debugging, memory access, or other channels.

**Limitations:** No separate evaluator machine or trust domain, secure key custody, query transport, output lock, artifact digest workflow, boundary inventory, independent leakage audit, confidence interval implementation, or independent review has been completed. No primary assignments were generated and no continuity experiment was run.

**Decision and next step:** Do not run the primary 400-trial experiment using this in-process harness. Implement evaluator/system separation across independently controlled processes or machines, then validate the boundary and leakage challenges before any primary run.

**CI run:** [47629659632](https://github.com/Iamgetty/UIET/actions/runs/47629659632)  
**Harness commit:** `ba70b0ee50ff88943cbb98ef4944a723e25fe654`  
**Documentation commit:** `408a52dd1697348a1e55995805eb16ae29ed234b`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-009 — Separate-process query protocol prototype

**Date:** 2026-12-06  
**Type:** Experimental harness architecture, implementation, and threat modelling  
**Status:** Implemented; automated verification pending after test-fixture correction; not approved for primary experiment

**Question:** Can the blinded query interface be moved out of the evaluator's in-process API and into a narrow separate-process request/response protocol, with deterministic output evidence?

**Objective:** Reduce accidental key exposure through the query interface, define fail-closed process communication, and document the remaining trust-boundary risks.

**Implementation:** Added `src/uiet/process_protocol.py`, which starts a child process using an argument vector and `shell=False`, sends JSON Lines requests containing only `identity_token`, validates one-field response objects, and maps timeouts, launch failures, non-zero exits, malformed output, and output-count mismatches to abstentions. Added a canonical output-artifact builder that excludes tokens and assignment fields and calculates SHA-256 over the exact serialized bytes. Added ten tests in `tests/test_process_protocol.py`.

**Threat model:** Added `docs/experiments/UIET-EXP-001_SEPARATE_PROCESS_THREAT_MODEL_v0.1.md`, covering assets, threat actors, leakage channels, trusted computing base, residual risks, mitigations, and no-go criteria.

**System boundary:** The prototype uses a child process on the same host. It does not create a separate administrative trust domain, isolate host administrators, or prevent privileged process inspection. The evaluator and SUT must not be considered securely blinded by this implementation.

**Actual result:** Initial CI run [47629899406](https://github.com/Iamgetty/UIET/actions/runs/47629899406) failed while importing the new test module due to a malformed Python test-fixture string. The existing 26 tests passed before test discovery encountered that syntax error. The fixture was corrected in a subsequent commit. A successful CI run for the corrected revision has not yet been verified; no passing result is claimed here.

**Interpretation:** The protocol design narrows the data passed to the child process and provides deterministic output evidence, but a local subprocess is only a protocol demonstration. SHA-256 supports integrity comparison against a separately retained digest; it does not establish authorship, trusted time, or absence of hidden channels.

**Limitations:** No primary assignments have been generated; no primary trial has been executed; no independent evaluator host, separate administrative domain, secure key custody, full boundary audit, or independent review exists. No cloud infrastructure or paid services were provisioned.

**Decision and next step:** Verify the corrected test suite in GitHub Actions. Then independently validate the analysis script and controls. Keep UIET-EXP-001 primary execution blocked until evaluator and SUT are separated across independently controlled trust domains and all pre-registration readiness criteria are met.

**Related files:** `src/uiet/process_protocol.py`, `tests/test_process_protocol.py`, `docs/experiments/UIET-EXP-001_SEPARATE_PROCESS_THREAT_MODEL_v0.1.md`, `docs/experiments/UIET-EXP-001_PREREGISTRATION_v0.1.md`  
**Implementation commit:** `4d8c1edd3f5622719c857f6d4eb88499fc6e70a7`  
**Test-fix commits:** `0ee204987c5f3deed6cf2d537756f5b8599b6b32`, `eb46d0599cae894bb8fc8f7f32a3229aff6e1d15`  
**Branch:** `research/phase-1-core-model`


### UIET-STEP-009 verification addendum

**Date:** 2026-12-06  
**Status:** Automated verification passed after test-fixture correction

The corrected revision `494fabaf68295b5822b34a2e394f390e5d1ca174` was verified by GitHub Actions run [47629986002](https://github.com/Iamgetty/UIET/actions/runs/47629986002). The `unit-tests` job and `Run unit tests` step completed successfully. The full suite ran **36 tests**, including all ten new separate-process protocol tests, and reported `OK`.

This verifies the implemented protocol and artifact helper behaviours exercised by the suite. It does not provide security-grade process isolation, establish the absence of hidden information channels, or authorize UIET-EXP-001 primary trials.

**CI run:** [47629986002](https://github.com/Iamgetty/UIET/actions/runs/47629986002)  
**Verified commit:** `494fabaf68295b5822b34a2e394f390e5d1ca174`


## UIET-STEP-010 — Identity, relationship, and correspondence formalization

**Date:** 2026-12-06  
**Type:** Foundational conceptual and formal-model development  
**Status:** Formalization proposal documented; no empirical experiment conducted

**Research question:** Can identity continuity, identity–information relationship continuity, and correspondence continuity be specified as distinct propositions, with different conditions and observable consequences?

**Objective:** Clarify the conceptual architecture underlying UIET before implementing another mechanism or authorizing the primary continuity experiment. Avoid assuming that a relationship is conventional storage, while also avoiding the unsupported assertion that an unnamed independent relationship has been demonstrated.

**Method and system boundary:** Repository-level conceptual analysis. Defined identity, information value, relationship, correspondence, manifestation, and access as distinct roles. Specified three continuity propositions (P-I, P-R, P-C) and four competing explanatory models: representation-dependent relationship, independently persistent relationship, independent correspondence, and no surviving correspondence. Added a conditional information constraint for independently randomized binary assignments: if the assignment is statistically independent of all information accessible to the system-under-test at query time, forced binary accuracy cannot exceed the balanced chance expectation. This is a conditional experimental null, not a claim that all possible forms of existence are impossible.

**Expected observation:** The formalization should expose where the models make different predictions, identify what would count as a surviving information-bearing channel, and prevent successful retrieval from being mistaken for proof of independent existence.

**Actual result:** Added `docs/foundations/UIET_IDENTITY_RELATIONSHIP_CORRESPONDENCE_v0.1.md`. It defines the three continuity propositions, competing models A–D, the distinction between existence and recoverability, a boundary inventory, staged experiments EXP-010-A through EXP-010-D, and model-specific falsification criteria. No code was changed in this step. No experiment was run and no empirical result is claimed.

**Interpretation:** The framework now makes a critical distinction explicit: identity may remain recognizable without an association; an association may be hypothesized to persist without being manifested; and a correct response may be produced by a separate surviving channel without proving that the proposed relationship itself persisted. The correspondence model carries the largest explanatory burden because it must explain identity-specific selection without assuming a hidden mapping.

**Limitations and alternatives:** The terms remain abstract. The models are not yet complete mathematical or physical theories. The conditional information constraint applies only when the random assignment is independent of all SUT-accessible information; a hidden correlation, side channel, operator leak, or unrecognized causal path invalidates that premise. A finite boundary audit cannot prove the absolute absence of every possible information-bearing state.

**Decision and next step:** Develop a state-transition specification for identity and relationship lifecycle, then define candidate correspondence mechanisms and their mechanism-specific predictions. Do not implement a mechanism until it can be distinguished from ordinary lookup, reconstruction, hidden persistence, and leakage. Keep UIET-EXP-001 primary execution blocked pending independent evaluator/SUT trust domains and review.

**Related record:** `docs/foundations/UIET_IDENTITY_RELATIONSHIP_CORRESPONDENCE_v0.1.md`  
**Formalization commit:** `75ee605a6f1d8efd0a44d7b4299f3768c96cf651`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-011 — Identity and relationship state-transition model

**Date:** 2026-12-06  
**Type:** Software reference model, lifecycle specification, and invariant testing  
**Status:** Implemented; CI verification of the final revision pending

**Research question:** Can identity recognition and identity–information relationship lifecycle be represented as separate state machines, so that identity can remain recognized while a relationship is created, evolved, suspended, reinstated, or revoked?

**Objective:** Convert the STEP-010 conceptual distinctions into an explicit and falsifiable software lifecycle model, while making the conventional representation mechanism visible rather than implying storage independence.

**Implementation:** Added `src/uiet/lifecycle.py`. It models identity records separately from relationship records; relationship status is ACTIVE, SUSPENDED, or REVOKED. It implements identity creation and recognition, relationship creation, information evolution with stable relationship ID and incremented revision, suspension, reinstatement, terminal revocation, ownership-scoped manifestation, relationship listing, and a process-local event sequence. Information values are defensively copied on input and manifestation.

**Tests:** Added `tests/test_lifecycle.py` with 13 tests for identity without relationship, unknown references, relationship creation, evolution, suspension, reinstatement, revocation, invalid transitions, ownership, scoping, event sequencing, and defensive-copy behaviour.

**Documentation:** Added `docs/foundations/UIET_IDENTITY_RELATIONSHIP_STATE_TRANSITIONS_v0.1.md` with state-transition table, invariants, implementation correspondence explanation, open questions, test plan, and limitations.

**Actual result:** The lifecycle implementation and tests were committed. The first implementation revision and the transition-document revision each triggered successful GitHub Actions runs. A subsequent defensive-copy hardening change and its test were committed; final-revision CI verification is pending and will be recorded in an addendum only after the exact run is confirmed.

**Interpretation:** The implementation explicitly demonstrates that identity recognition can be modelled separately from relationship status and manifestation. However, the correspondence mechanism in this implementation is an ordinary in-memory dictionary lookup. This is Model A (representation-dependent relationship), not an implementation of Model B or Model C.

**Limitations:** All state and events are process-local. The event list is not tamper-evident or independently witnessed. The implementation does not establish metaphysical identity, independent persistence, or storage-free correspondence. It does not address concurrency, distributed consistency, crash recovery, or identity deletion semantics.

**Decision and next step:** Use the conventional lifecycle model as a baseline. Before implementing any proposed non-conventional correspondence, specify its mechanism, establishment conditions, persistence conditions, failure conditions, revocation semantics, and distinguishing predictions. Keep UIET-EXP-001 primary trials blocked pending independent evaluator/SUT trust domains and review.

**Related files:** `src/uiet/lifecycle.py`, `tests/test_lifecycle.py`, `docs/foundations/UIET_IDENTITY_RELATIONSHIP_STATE_TRANSITIONS_v0.1.md`, `docs/foundations/UIET_IDENTITY_RELATIONSHIP_CORRESPONDENCE_v0.1.md`  
**Implementation commit:** `c553c0340222f7627b8222fd4626903f42b957b0`  
**Transition specification commit:** `dd3f2b383289ee9b3888a25dc8d4e3615a81c806`  
**Hardening commit:** `dffffc390b7860b495f590e2e6784d2574e8873f`  
**Additional test commit:** `897aaf8586d3f6f2069cba52c2caaaa12bb342cf`  
**Branch:** `research/phase-1-core-model`


### UIET-STEP-011 verification addendum

**Date:** 2026-12-06  
**Status:** Automated verification passed

The final implementation-and-test revision `897aaf8586d3f6f2069cba52c2caaaa12bb342cf` passed GitHub Actions run [47630382047](https://github.com/Iamgetty/UIET/actions/runs/47630382047). The `unit-tests` job completed successfully. The workflow log reports **49 tests** executed, including all 13 lifecycle tests, with `OK`.

This verifies the declared lifecycle behaviour in the Python reference implementation. It does not establish persistence across process termination, storage-independent identity, independent relationship continuity, or non-conventional correspondence.

**CI run:** [47630382047](https://github.com/Iamgetty/UIET/actions/runs/47630382047)  
**Verified test revision:** `897aaf8586d3f6f2069cba52c2caaaa12bb342cf`


## UIET-STEP-012 — Candidate correspondence mechanisms and discriminating predictions

**Date:** 2026-12-06  
**Type:** Foundational hypothesis taxonomy and experimental design  
**Status:** Documented; no mechanism validated and no experiment executed

**Research question:** What mechanism, if any, explains why a later query for a particular identity resolves to one specific information value rather than another?

**Objective:** Convert the abstract term “correspondence” into competing explanatory classes with explicit causal accounts, intervention predictions, failure conditions, and falsification requirements. Avoid treating words such as implicit, contextual, or independent as mechanisms in themselves.

**Method:** Defined five cases: M1 explicit represented correspondence; M2 implicit causal carrier; M3 context-conditioned correspondence; M4 independently persistent correspondence; and M0 no surviving correspondence (null). Compared them across assignment distinction, resolver, carrier removal, and experimental challenge. Added an intervention matrix covering explicit-state removal, candidate-carrier scrambling, context changes, process restart, new independently randomized assignments, and revocation.

**Actual result:** Added `docs/foundations/UIET_CANDIDATE_CORRESPONDENCE_MECHANISMS_v0.1.md`. It defines each model, its causal account, predicted observations, limitations, and a 12-item minimum specification required before an M4 prototype can responsibly be implemented. No code was changed. No experiment was run.

**Interpretation:** “Independent correspondence” remains a hypothesis rather than an implemented mechanism. A system's continued retrieval after a database is removed is insufficient because replicas, keys, process state, services, operator knowledge, learned parameters, metadata, timing, and environmental variables may carry assignment-relevant distinctions. Context-conditioned resolution is not carrier-free if context contains assignment-specific information. The null model applies when assignments are independent of all information available to the resolver.

**Limitations:** The mechanism classes are an explanatory taxonomy, not an exhaustive proof of every possible ontology. The intervention matrix requires environment-specific operational definitions. A finite audit supports only a bounded claim about channels examined; it cannot establish absolute absence of information-bearing state everywhere. No empirical evidence for M4 is presented.

**Decision and next step:** Build a mechanism-neutral synthetic correspondence challenge to validate the intervention matrix against conventional controls and expose hidden carriers. Do not build an M4 implementation until its origin, addressing, binding, persistence, evolution, revocation, manifestation, authorization, failure conditions, distinguishing prediction, leakage challenges, and replication procedure are specified. Keep UIET-EXP-001 primary trials blocked pending independent evaluator/SUT trust domains and review.

**Related record:** `docs/foundations/UIET_CANDIDATE_CORRESPONDENCE_MECHANISMS_v0.1.md`  
**Document commit:** `e08d56e84b0185941b01ec65ed50c1b814558f39`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-013 — Synthetic correspondence challenge protocol

**Date:** 2026-12-06  
**Type:** Experimental protocol and local software control harness  
**Status:** Implemented and unit-tested; no primary experiment authorized or run

**Research question:** Can a mechanism-neutral challenge pass opaque identity tokens and declared intervention conditions to a resolver, then score responses against independently randomized synthetic assignments, while detecting the expected signatures of conventional controls?

**Objective:** Operationalize the STEP-012 intervention matrix without claiming that the local harness enforces physical or system-level interventions, provides secure blinding, or tests storage-independent existence.

**Implementation:** Added `src/uiet/correspondence_challenge.py`. It generates opaque identity tokens with independently sampled four-valued assignments (BLUE, RED, GREEN, GOLD), defines five intervention labels (intact, explicit mapping removed, candidate carrier scrambled, context changed, resolver restarted), passes only token and intervention to the resolver interface, maps failures/invalid outputs to ABSTAIN, and produces per-condition evaluator scores.

**Controls and tests:** Added `tests/test_correspondence_challenge.py` with 10 tests. Synthetic controls include explicit in-memory mapping, a simulated candidate carrier, a no-state resolver, and a failing resolver. Tests check expected control signatures, random-token generation, assignment validation, exception handling, invalid output handling, duplicate token rejection, and unknown-token rejection.

**Documentation:** Added `docs/experiments/UIET-STEP-013_SYNTHETIC_CORRESPONDENCE_CHALLENGE_v0.1.md`, specifying trial design, interventions, control signatures, scoring, blinding limitations, readiness gates, and interpretation boundaries.

**Verification:** GitHub Actions run [47630761485](https://github.com/Iamgetty/UIET/actions/runs/47630761485) completed successfully on test revision `9268b99727f713287bf9480aef3aad1bfc858dfa`. The `unit-tests` job passed and the workflow log reports **59 tests** executed. This is software verification only.

**Interpretation:** The harness can test the expected behaviour of deliberately constructed software controls. It does not itself remove representations, scramble an external carrier, change a physical context, restart an independently administered resolver, or prove that evaluator material is inaccessible. Intervention labels must be backed by independently verified operations before any empirical use.

**Limitations:** Evaluator and resolver remain in one Python process; separation is API-level only. There is no independent trust domain, secure key custody, external leakage audit, independently witnessed intervention, inferential analysis, confidence interval, or primary-trial approval. No primary assignments were generated for UIET-EXP-001 and no empirical continuity experiment was run. A finite audit can only support bounded statements about the examined boundary.

**Decision and next step:** Define concrete, independently verifiable implementations for each intervention and design an evaluator/resolver separation architecture for independent review. Keep UIET-EXP-001 blocked until the trust-boundary, leakage, preregistration, and approval gates are satisfied.

**Related files:** `src/uiet/correspondence_challenge.py`, `tests/test_correspondence_challenge.py`, `docs/experiments/UIET-STEP-013_SYNTHETIC_CORRESPONDENCE_CHALLENGE_v0.1.md`  
**Implementation commit:** `767ae41fff0553fb8968e6b3cf1ed94ff8fd8fec`  
**Test commit:** `9268b99727f713287bf9480aef3aad1bfc858dfa`  
**Protocol document commit:** `12f71bd5b32b81bb14929aac042be3d3b841087d`  
**CI run:** [47630761485](https://github.com/Iamgetty/UIET/actions/runs/47630761485)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-014 — Ontological models of identity, information, and relationship

**Date:** 2026-12-06  
**Type:** Foundational ontology comparison and formal research design  
**Status:** Documented; no ontology empirically established

**Research question:** Are identity and information independently existing entities connected by a relationship, can the relationship itself have distinct persistence conditions, or are identity and information distinguishable aspects/roles within a more fundamental relational structure?

**Objective:** Examine three ontological directions without conflating conceptual independence with causal independence, operational independence, or storage independence.

**Method:** Defined three models: A (entity-first), B (independently existing entities and relationship), and C (relation-first/unified structure). Split C into C1 (relation-first) and C2 (unified-structure) because these make different ontological commitments. Defined predicates for existence, binding, addressability, manifestation, and permission. Compared the models and specified six conceptual separation tests: identity without associated information; information without associated identity; relationship without observation; changing one aspect while preserving others; exchanging information associations; and removing identified assignment-bearing channels.

**Actual result:** Added `docs/foundations/UIET_ONTOLOGICAL_MODELS_IDENTITY_INFORMATION_RELATIONSHIP_v0.1.md`. The document distinguishes B1 (independently persistent relation) from B2 (relation asserted to exist without its relata), explains the circularity risk in relation-first models, and defines criteria for theoretical progress and the next counterexample review.

**Interpretation:** Model C is a potentially useful research direction, not a demonstrated substrate. It must specify identity/content individuation, binding, persistence, evolution, multiplicity, revocation, and a non-circular account of its primitives. If C cannot produce a prediction that differs from a sufficiently general entity-first model, it may remain philosophically distinct but empirically underdetermined.

**Limitations:** This step is theoretical documentation only. No software was changed, no empirical experiment was run, and no claim is made that identity, information, or relationship exists independently of physical or informational carriers. The six separation tests are conceptual prompts and require operational definitions before empirical execution. UIET-EXP-001 primary trials remain blocked.

**Decision and next step:** Proceed to UIET-STEP-015, a formal consistency and counterexample review of C1 and C2. Test whether either model can represent unbound identity, unbound information, relation persistence, value change, and revocation without circularity or hidden assumptions. Do not implement code until a distinctive computational or empirical prediction is identified.

**Related file:** `docs/foundations/UIET_ONTOLOGICAL_MODELS_IDENTITY_INFORMATION_RELATIONSHIP_v0.1.md`  
**Document commit:** `228a1e7cb597d68e211fe230155572f8772260e3`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-015 — Formal consistency and counterexample review of relation-first models

**Date:** 2026-12-06  
**Type:** Conceptual consistency analysis and counterexample design  
**Status:** Documented; no ontology empirically established

**Research question:** Can relation-first (C1) and unified-structure (C2) models define identity and information without circularity, and can they account for persistence, change, unbound aspects, and reassociation?

**Objective:** Challenge the STEP-014 models before implementation, identify hidden assumptions, and distinguish philosophical proposals from operational mechanisms.

**Method:** Introduced minimal formal sketches for C1 (primitive relation with identity-like and information-like roles) and C2 (unified structure with identity and information projections). Examined eight counterexamples: circular individuation; two identities with identical content; identity persistence under content change; content persistence under reassociation; identity without active binding; information without active identity binding; relation without relata; and removal of all identified assignment-bearing distinctions. Added a consistency matrix and a neutral structural vocabulary.

**Actual result:** Added `docs/foundations/UIET_FORMAL_CONSISTENCY_COUNTEREXAMPLE_REVIEW_v0.1.md`. The review distinguishes inaccessible endpoints, uninstantiated potential relations, and endpoint-independent existence. It concludes that C1 and C2 can be formulated as conceptual frameworks, but neither currently supplies a non-circular continuity rule or a distinctive empirical prediction.

**Interpretation:** Relation-first and unified-structure models must not use “underlying structure” as a label for an unexplained hidden record. C1 needs criteria for distinguishing and individuating relational roles. C2 needs explicit projections, transition rules, and invariants. If either model is empirically equivalent to a sufficiently general entity-first model in the tested domain, experiments cannot choose between them without a new discriminating prediction.

**Limitations:** This is a conceptual review only. No formal proof assistant, executable ontology, or empirical test was used. The notation is a comparison aid, not a physical theory. No claim is made that any structure exists independently of information-bearing state or storage. UIET-EXP-001 remains blocked.

**Decision and next step:** UIET-STEP-016 should define a minimal state-transition semantics for C1/C2 and compare its expressive power with the existing entity-first lifecycle model. Include identical-content identities, unbound identity, unbound information, content evolution, reassociation, suspension, revocation, and failed continuity. Implement only after state semantics are clear.

**Related file:** `docs/foundations/UIET_FORMAL_CONSISTENCY_COUNTEREXAMPLE_REVIEW_v0.1.md`  
**Document commit:** `93c4d55e605a7f8ff1247bcefe1d952586c14008`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-016 — Minimal state semantics for unified and relation-first models

**Date:** 2026-12-06  
**Type:** Formal state specification and representational comparison  
**Status:** Conceptual formalization documented; no ontology empirically established

**Research question:** Can relation-first (C1) or unified-structure (C2) models represent identity/content distinctions, continuity, change, and unbound aspects in a way that adds formal expressive power beyond the entity-first baseline?

**Objective:** Define the minimum state semantics required to test C1/C2 and determine whether the new ontology does more than rename identity records, information values, relationship records, and lifecycle transitions.

**Method:** Specified a candidate unified state U_t = (I_t, X_t, B_t, H_t), comprising identity aspects, information aspects, binding aspects, and transition/history description. Defined existence, content equivalence, identity continuity, binding continuity, active/suspended/revoked status, and partial transition semantics. Enumerated valid states and transitions for identity without active binding, information without active identity binding, identical content across distinct identities, content evolution, reassociation, suspension, revocation, and failed identity continuity.

**Actual result:** Added `docs/foundations/UIET_MINIMAL_UNIFIED_STATE_SEMANTICS_v0.1.md`. The specification demonstrates that the requested edge cases can be expressed in the minimal formal state. It also identifies a representational translation: identity aspects map to entity records, information aspects to value/content records, binding aspects to relationship records, and transition rules to lifecycle operations.

**Interpretation:** Under the current definitions, C2 and the role-explicit fragment of C1 are representationally encodable as entity-first models. This does not prove metaphysical equivalence, but it means no additional formal expressive power or distinctive prediction has yet been demonstrated. A genuine advance requires a non-reducible invariant, a transition impossible under explicit baseline axioms, a distinct measurable prediction, or a principled continuity rule not merely assumed or carried by a hidden representation.

**Limitations:** Documentation and formal analysis only; no code or empirical experiment was run. Predicates and transition rules are stipulated, not discovered physical laws. No claim is made that the proposed structure exists independently of information-bearing state or storage. UIET-EXP-001 primary trials remain blocked.

**Decision and next step:** UIET-STEP-017 should perform a non-reducibility challenge. State the strongest reasonable entity-first baseline axioms and C1/C2 axioms independently; search for a state or transition expressible in C1/C2 but not in the baseline; if none is found, document equivalence for the tested formal fragment. Classify any difference as mathematical, causal, observational, or semantic before deciding whether further code or experiments are warranted.

**Related file:** `docs/foundations/UIET_MINIMAL_UNIFIED_STATE_SEMANTICS_v0.1.md`  
**Document commit:** `dee6e17363e9ac597f7aedf83665d0525d78b161`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-017 — The non-reducibility challenge

**Date:** 2026-12-06  
**Type:** Analytical formal comparison  
**Status:** Bounded negative result for the current formal fragment; no ontology empirically established

**Research question:** Does relation-first C1 or unified-structure C2 express a state, transition, invariant, or observable consequence that a strong entity-first baseline cannot represent?

**Method:** Defined a strong abstract entity-first baseline E* that permits identity and information entities, independently persistent relation-entities, role-labelled and n-ary relations, relations among relations, temporal state, partial transition rules, modal/counterfactual conditions, unbound entities, and domain-specific identity criteria. Compared C1 and C2 against E* rather than against a simple database schema. Tested five possible routes to non-reducibility: a new state, a new transition, a new invariant, a distinct observable prediction, and a distinct causal rule. Examined identical-content identities, unbound information, and relations claimed to persist after endpoint inaccessibility.

**Actual result:** Added `docs/foundations/UIET_NON_REDUCIBILITY_CHALLENGE_v0.1.md`. No state or transition from STEPs 014–016 was found that E* cannot represent. No non-reducible invariant, causal mechanism, or distinctive empirical prediction has yet been specified.

**Interpretation:** The current C1/C2 formal fragment is representationally encodable in E*. This does not prove entity-first ontology true or metaphysical equivalence. It shows that formal representability and a change of vocabulary do not establish ontological priority. A relation may be interpreted as fundamental while being represented as a first-class relation-entity; the encoding does not settle the metaphysical interpretation. Differences must be classified as representational, mathematical, causal/empirical, or ontological/semantic.

**Important boundary:** Inaccessibility is not endpoint absence, and endpoint absence does not establish independent relation persistence. For an independently randomized assignment A and resolver-accessible state Z independent of A, a resolver using only Z cannot gain assignment-specific predictive information; for balanced four-valued assignments, forced guessing has chance accuracy 1/4. This is conditional on the independence premise and does not disprove every conceivable ontology.

**Limitations:** Analytical document only; no code, formal proof assistant, or empirical experiment was run. The E* baseline is intentionally broad and is not a claim that ordinary software databases implement every feature. No claim is made that information exists without information-bearing state. UIET-EXP-001 primary trials remain blocked.

**Decision and next step:** UIET-STEP-018 should examine identity continuity without relying on a stable identity label. Compare causal-chain, primitive-continuity, and structure-invariant accounts under label exchange, duplication, removal, and reassignment. Distinguish removal of a label from removal of all assignment-bearing information. Do not implement a new engine until a precise continuity criterion is specified.

**Related file:** `docs/foundations/UIET_NON_REDUCIBILITY_CHALLENGE_v0.1.md`  
**Document commit:** `09d79da9a1cada5ce2ab2bc55190f7a005c14ef2`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-018 — Identity continuity without identity labels

**Date:** 2026-12-06  
**Type:** Conceptual and formal analysis; continuity-criterion design  
**Status:** Documented; no continuity ontology or storage-independent identity mechanism established

**Research question:** Can an identity remain numerically the same when its conventional labels, identifiers, names, and observable characteristics change, and what criterion would distinguish continuity from replacement?

**Objective:** Separate the referent, its labels, recognition evidence, continuity criterion, addressability, and authorization. Compare causal-chain, primitive-continuity, and structural-invariant accounts without treating label removal as total information removal.

**Method:** Defined a minimal vocabulary for subject, label, observation, continuity judgment, and available evidence. Compared three candidate accounts and challenged them with label mutation, duplication, reassignment, descriptor replacement, indistinguishable subjects, branching, interruption, and reappearance. Examined the conditional information boundary for independently randomized identity-specific assignments.

**Actual result:** Added `docs/foundations/UIET_IDENTITY_CONTINUITY_WITHOUT_LABELS_v0.1.md`. The analysis establishes that label stability is neither necessary nor sufficient for identity continuity. It identifies duplication and branching as decisive stress tests: any theory must explain whether continuity is one-to-one, one-to-many, many-to-one, context-dependent, or governed by another rule. Causal-chain and structural-invariant accounts require explicit criteria; primitive continuity remains a possible postulate but currently lacks a discriminating operational criterion.

**Interpretation:** Identity, label, recognition, addressability, and continuity must remain separate. Removing a label does not establish removal of every identity-bearing distinction. A later correct resolution of an independently randomized assignment requires careful examination of the independence premise and all possible channels. No account in this step establishes storage-independent identity.

**Limitations:** Conceptual and formal analysis only. No code, formal proof assistant, or empirical test was run. The continuity relation is not yet operationally defined. No claim is made that identity persists without any carrier, representation, or continuity-bearing relation. UIET-EXP-001 primary trials remain blocked.

**Decision and next step:** UIET-STEP-019 should formalize identity continuity as a relation, test candidate axioms (including reflexivity, symmetry, transitivity, and one-to-one constraints), and compare causal, structural, and primitive accounts under duplication and branching. Implement an executable model only after the criteria and distinguishing predictions are clear.

**Related file:** `docs/foundations/UIET_IDENTITY_CONTINUITY_WITHOUT_LABELS_v0.1.md`  
**Document commit:** cc9145de5b60f4d522b79bef3d76db2b14937e37  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-019 — Continuity logic and the branching challenge

**Date:** 2026-12-06  
**Type:** Formal-conceptual analysis; candidate axioms and countermodels  
**Status:** Documented; no continuity ontology empirically established

**Research question:** What logical properties should govern temporal identity continuity, and can branching or convergence be reconciled with numerical identity?

**Objective:** Separate numerical identity, direct continuity, lineage/reachability, and similarity. Test reflexivity, symmetry, transitivity, uniqueness, branching, and convergence without assuming they share the same logical properties.

**Method:** Defined four distinct relations. Compared their candidate properties and constructed countermodels for a temporal chain, branching, convergence, and similarity without continuity. Examined classical identity constraints and three candidate axiom families: Q1 (classical identity with directed lineage), Q2 (unique identity continuation), and Q3 (primitive identity continuity).

**Actual result:** Added `docs/foundations/UIET_CONTINUITY_LOGIC_BRANCHING_CHALLENGE_v0.1.md`. The analysis shows that a direct transition relation can be temporally directed and non-transitive, while its lineage/path closure can be transitive. Branching and convergence are coherent for lineage but do not establish numerical identity. Under classical identity, two distinct successors cannot both be numerically identical to one predecessor. Similarity does not entail identity.

**Interpretation:** “Continuity” is not yet one well-defined relation in UIET. Its meaning must be fixed before axioms or code are chosen. Q1 is conservative and graph-representable. Q2 needs a principled successor-selection criterion. Q3 is a possible primitive postulate but must provide explicit semantics and consequences that differ from the conventional baseline; otherwise it is only a different interpretation.

**Limitations:** Formal-conceptual analysis only. No proof assistant, code, or empirical experiment was used. No alternative identity logic has been fully specified or proven consistent. No evidence is provided for identity continuity without information-bearing state. UIET-EXP-001 primary trials remain blocked.

**Decision and next step:** UIET-STEP-020 should construct and test minimal formal models for Q1, Q2, and Q3, including consistency, branching, convergence, unique-successor selection, and whether Q3 yields any consequence not derivable from Q1/Q2. Implement only after the formal semantics are sufficiently clear.

**Related file:** `docs/foundations/UIET_CONTINUITY_LOGIC_BRANCHING_CHALLENGE_v0.1.md`  
**Document commit:** b1e12220f0d877f6c5d3db49483af7ad5b359fd9  
**Branch:** `research/phase-1-core-model`

## UIET-STEP-020 — Formal identity models: invariant identity and changing manifestations

**Date:** 2026-12-06  
**Type:** Formal model construction; consistency and reducibility analysis  
**Status:** Candidate semantics documented; no independent identity mechanism or empirical consequence established

**Research question:** Can identity remain fundamental and invariant while names, attributes, information, manifestations, and relationships change, without confusing a formal constant with a physical carrier or operational identifier?

**Objective:** Formalize Q1 (classical identity with directed lineage), Q2 (unique identity continuation), and Q3 (invariant primitive identity). Test label mutation, attribute replacement, absence of manifestation, indistinguishable identities, branching manifestations, convergence, unobserved intervals, consistency, and reducibility.

**Method and system boundary:** Constructed a minimal time-indexed formal vocabulary for identities, manifestations, information associations, labels, relationships, and observation. Distinguished ontological primitives, mathematical primitives, operational addresses, and physical/informational carriers. Compared Q3 with a sufficiently expressive entity-first Q1 baseline by translating Q3 predicates into ordinary entity/relationship semantics.

**Actual result:** Added `docs/foundations/UIET_FORMAL_IDENTITY_MODELS_INVARIANT_IDENTITY_v0.1.md`. The minimal Q3 model is coherent under classical identity logic when multiple manifestations are not mistaken for multiple numerically identical entities. It can represent an invariant identity with changing labels, attributes, and relationships. However, every predicate in the defined Q3 fragment can be represented in an entity-first model; no additional formal expressive power or distinctive empirical prediction was established. A primitive identity constant is a formal distinction within the model, not evidence of a physical carrier-free identity or an operational retrieval mechanism. Q3 ontology, Q3 continuity, and Q3 access must be treated as separate claims.

**Interpretation:** The user's invariant-identity possibility remains a coherent candidate ontology: identity need not be defined as the sequence of its changing manifestations. But the formal model alone does not explain how identity is recognized after every distinguishing channel is removed. If identity exists but is not addressable, existence and retrieval are separate. If it is addressable, the correspondence mechanism and its information-bearing role must be specified and audited.

**Limitations:** Conceptual/formal model construction only. No proof assistant, executable model, CI test, or empirical experiment was run. The reducibility result applies only to the formal fragment specified in this step. No storage-independent identity, continuity mechanism, or post-erasure retrieval is demonstrated. UIET-EXP-001 primary trials remain blocked pending isolation, leakage review, evaluator separation, analysis validation, independent review, and explicit authorization.

**Decision and next step:** Retain Q3 as a candidate ontology, but do not implement a retrieval engine using a software constant or immutable object because that would simply encode the postulate conventionally. UIET-STEP-021 should define bridge principles connecting primitive identity to observable consequences, construct paired models with identical ordinary observations but differing proposed UIET predictions, and formalize the boundary between identity existence and identity addressability.

**Related file:** `docs/foundations/UIET_FORMAL_IDENTITY_MODELS_INVARIANT_IDENTITY_v0.1.md`  
**Branch baseline:** `e5e5fec48ac15496e0ef67ef900be0c940911f03`  
**Branch:** `research/phase-1-core-model`

## UIET-STEP-021 — Dynamic binary existence: persistence through continuous transformation

**Date:** 2026-12-06  
**Type:** Research specification, executable conventional baseline, and invariant tests  
**Status:** Implemented on research branch; automated CI verification pending

**Research question:** Can identity-associated information remain continuous while its binary representation is regenerated, its manifestation/location changes, and the previous active representation is replaced at millisecond-indexed steps?

**Objective:** Translate the user's combined proposal (continuous binary transformation, relocation, replacement/regeneration, and identity continuity) into a testable baseline while making conventional continuity dependencies explicit.

**Implementation:** Added `src/uiet/dynamic_binary.py`. `DynamicBinaryModel` advances one logical millisecond per explicit `tick()`, decodes the current ciphertext, derives a generation-specific nonce, re-encodes the same information with an HMAC-SHA256-derived XOR stream, advances a logical location label, and replaces the current immutable snapshot. The identity remains constant. Added `tests/test_dynamic_binary.py` to check exact recovery, representation changes over 19 logical ticks, location cycling, identity invariance, detached snapshots, and input validation.

**Documentation:** Added `docs/foundations/UIET_DYNAMIC_BINARY_EXISTENCE_v0.1.md`, specifying the hypothesis, variables, four simultaneous dimensions, conventional baseline, invariants, limitations, candidate model families, bridge problem, and staged experiments.

**Expected observation:** Every logical tick changes the representation and location label, increments generation, preserves identity, and permits exact recovery while the current ciphertext, nonce, key, and software mapping remain available.

**Interpretation:** This is an executable conventional control for dynamic re-encoding and logical relocation. It deliberately does not establish physical movement between machines, a real-time one-millisecond scheduling guarantee, carrier-free existence, or storage-independent correspondence. The key, nonce, current snapshot, and identity-to-state reference are explicit continuity dependencies. The model makes those dependencies visible rather than hiding them behind the word “identity.”

**Limitations:** CI verification of the exact branch head is pending. The locations are logical labels, and ticks are explicit calls rather than a real-time scheduler. No physical or distributed deployment, secure isolation, destructive state-removal experiment, independent review, or primary blinded trial was performed. UIET-EXP-001 remains blocked under its existing readiness conditions.

**Decision and next step:** Compare re-encoding from decoded content with a chained-regeneration model in which each generation is derived from its predecessor. Add controlled removal of key, nonce, correspondence, and prior-state links, with a complete boundary inventory. Require a prediction that differs from conventional dynamic encoding before claiming a new mechanism.

**Related files:** `src/uiet/dynamic_binary.py`; `tests/test_dynamic_binary.py`; `docs/foundations/UIET_DYNAMIC_BINARY_EXISTENCE_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### UIET-STEP-021 verification and scope addendum

**Date:** 2026-12-06  
**Status:** GitHub Actions passed; prototype cryptographic limitations explicitly documented

GitHub Actions run [47632795198](https://github.com/Iamgetty/UIET/actions/runs/47632795198) completed successfully on commit `8fd19e3c20ea8c9d3df87a25e3b5a6b2e3152272`. The `unit-tests` job ran **67 tests** and reported `OK`, including the eight new dynamic-binary tests. The run verifies the repository state at that commit, before the subsequent documentation-only cryptographic caveat clarification.

The STEP-021 document now explicitly states that the HMAC-derived XOR stream is a teaching mechanism, not vetted authenticated encryption, and must not be used for real user data. This clarification does not change executable code. A subsequent workflow run will verify the final documentation commit as well.

**CI run:** [47632795198](https://github.com/Iamgetty/UIET/actions/runs/47632795198)  
**Verified commit:** `8fd19e3c20ea8c9d3df87a25e3b5a6b2e3152272`


## UIET-STEP-022 — Chained binary regeneration

**Date:** 2026-12-06  
**Type:** Executable comparison model, automated tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** Can each new binary manifestation be generated directly from its predecessor, rather than decoding the original information and re-encoding that value at every step?

**Implementation:** Added `src/uiet/chained_binary.py`. Each logical tick transforms the current representation directly using a generation-specific HMAC-derived XOR stream, replaces the active representation, and advances a logical location label. Recovery reverses the transformation sequence from the current representation to generation zero. The model retains one active representation, key, nonce seed, generation count, identity, and transformation code; it does not retain historical representations. Added `tests/test_chained_binary.py` for exact recovery, representation turnover, one-active-representation invariant, identity continuity, logical location rotation, detached snapshots, input validation, and seed-dependent sequences.

**Documentation:** Added `docs/foundations/UIET_CHAINED_BINARY_REGENERATION_v0.1.md`, comparing STEP-021 re-encoding with STEP-022 chained regeneration and identifying retained continuity dependencies.

**Interpretation:** This demonstrates a conventional reversible chain, not storage-independent existence. The current representation remains a carrier. The key, seed, generation count, identity and transformation implementation are also required state. Recovery cost grows with chain length because each generation must be reversed. Logical locations are labels, not physical nodes; ticks are explicit calls, not a real-time scheduler. The XOR construction is a teaching mechanism, not authenticated encryption and not suitable for real data protection.

**Decision and next step:** Build a controlled dependency-ablation harness comparing STEP-021 and STEP-022. Remove one declared dependency at a time in isolated copies, test recovery and identity-specific addressing separately, and inventory hidden channels before interpreting unexpected recovery. No primary blinded experiment is authorized by this step.

**Related files:** `src/uiet/chained_binary.py`; `tests/test_chained_binary.py`; `docs/foundations/UIET_CHAINED_BINARY_REGENERATION_v0.1.md`  
**Branch:** `research/phase-1-core-model`

### UIET-STEP-022 verification addendum

**Date:** 2026-12-06  
**Status:** Automated test command passed

GitHub Actions run [47633062149](https://github.com/Iamgetty/UIET/actions/runs/47633062149) executed the repository unit-test command successfully on commit `d61a9f39dff57fbce9886fbb7cf595f1f317cb12`. The job log reports **76 tests** and `OK`, including the nine new chained-regeneration tests. The run was still completing post-job cleanup when the test log was inspected; the test step itself had completed successfully.

**Interpretation:** CI verifies the executable conventional chain model and tests. It does not establish storage-independent existence or physical relocation. The research branch remains unmerged.


## UIET-STEP-023 — Continuity dependency removal

**Date:** 2026-12-06  
**Type:** Executable ablation harness, automated tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Objective:** Determine which declared state components are required for exact byte recovery in STEP-022 and separately test whether recovered bytes remain addressable through an identity label and explicit identity-to-record directory.

**Implementation:** Added `src/uiet/dependency_ablation.py`. The harness creates immutable recovery records, removes one component at a time in isolated copies, attempts chain reversal, and reports RECOVERED or ABSTAIN. It separately checks identity lookup. The standard suite tests intact state and removal of current representation, key, nonce seed, generation count, and identity label. Added `tests/test_dependency_ablation.py` with ten tests.

**Documentation:** Added `docs/foundations/UIET_CONTINUITY_DEPENDENCY_REMOVAL_v0.1.md`, including expected outcomes, interpretation, and a boundary/leakage inventory for future physical or distributed experiments.

**Expected implementation-specific result:** Removing current representation, key, nonce seed, or generation count prevents byte recovery. Removing the identity label leaves raw byte recovery possible but prevents identity-specific addressability through the explicit directory. Removing the directory entry prevents lookup. These outcomes describe this conventional implementation, not universal limits on all possible UIET mechanisms.

**Interpretation:** Identity-specific addressability and byte recovery are separate capabilities. The location label is not needed for chain reversal, so rotating a logical location label does not establish physical relocation. The current representation, key, seed, generation count, and transformation implementation remain conventional dependencies. No physical erasure, secure memory zeroization, distributed trust-domain test, or primary blinded trial was performed.

**Decision and next step:** Compare STEP-021 and STEP-022 under a common intervention matrix. Then design an independently reviewed identity-specific recovery experiment with separate evaluator custody. No primary blinded experiment is authorized by this step.

**Related files:** `src/uiet/dependency_ablation.py`; `tests/test_dependency_ablation.py`; `docs/foundations/UIET_CONTINUITY_DEPENDENCY_REMOVAL_v0.1.md`  
**Branch:** `research/phase-1-core-model`

### UIET-STEP-023 verification addendum

**Date:** 2026-12-06  
**Status:** Automated unit tests passed

GitHub Actions run [47633244834](https://github.com/Iamgetty/UIET/actions/runs/47633244834) completed successfully on commit `975888eb301566e2229ec688f290439001f23d08`. The unit-test job reports **86 tests** and `OK`, including the ten new dependency-ablation tests. The run verifies the implementation and tests at that commit; the STEP-023 research specification and research-log additions were committed afterward and do not change executable code.

**Interpretation:** The test results validate the expected behaviour of this declared conventional dependency model only. They do not establish physical erasure, carrier-free persistence, or storage-independent identity correspondence.


## UIET-STEP-024 — Unified continuity model comparison

**Date:** 2026-12-06  
**Type:** Executable comparison harness, automated tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** Under a shared identity and payload and an equal number of logical generations, how do dynamic re-encoding, chained binary regeneration, and an identity-associated continuity candidate compare in exact recovery, identity addressability, and declared dependencies?

**Implementation:** Added `src/uiet/model_comparison.py`. The harness runs STEP-021 re-encoding and STEP-022 chained regeneration side by side for the same number of explicit logical ticks. It separately reports recovery status, exact byte match, identity addressability, generation, active representation count, and declared dependencies. A third identity-only provider interface receives only the identity. Its default implementation has no hidden state or carrier and abstains. Any future provider that returns a value is flagged as requiring independent mechanism and dependency audit; a returned value is not treated as proof of UIET.

**Tests:** Added `tests/test_model_comparison.py` with nine tests covering both conventional controls, default abstention, identity-only provider input, unverified provider output, zero and negative tick handling, and input validation.

**Documentation:** Added `docs/foundations/UIET_UNIFIED_CONTINUITY_MODEL_COMPARISON_v0.1.md`, including the dependency matrix, outcome semantics, expected observations, limitations, and falsification requirements for a future candidate mechanism.

**Expected baseline result:** M1 and M2 should recover the original bytes and remain addressable through their explicit identity fields. M3's uninstantiated default should abstain. These are implementation-specific expectations, not universal claims about possible information systems.

**Interpretation:** The comparison makes the gap between dynamic representation change and storage-independent continuity explicit. Both executable controls preserve conventional information-bearing dependencies. The identity-only interface is a boundary for future mechanism design, not a working storage-free resolver. If a future provider returns the correct value, its source of information must be audited before the result can count as evidence.

**Limitations:** Logical ticks are explicit software calls, not wall-clock milliseconds. The conventional XOR constructions remain teaching mechanisms, not vetted authenticated encryption. No physical relocation, secure erasure, distributed trust separation, independent mechanism, or primary blinded experiment was performed. UIET-EXP-001 remains blocked under its existing readiness gates.

**Decision and next step:** Specify candidate mechanisms that make distinct predictions, then construct adversarial tests for identity reassignment, duplicate identities, branching, restart, and complete channel inventory. Require independent evaluator assignment and a reviewed isolation boundary before any primary blinded trial. No merge to main or deployment is authorized by this step.

**Related files:** `src/uiet/model_comparison.py`; `tests/test_model_comparison.py`; `docs/foundations/UIET_UNIFIED_CONTINUITY_MODEL_COMPARISON_v0.1.md`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-025 — Identity-associated correspondence

**Date:** 2026-12-06  
**Type:** Executable correspondence control, adversarial tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** Can two identities associated with equal information values retain distinct correspondence, and how does that correspondence behave under evolution, unbinding, explicit reassignment, and branching?

**Implementation:** Added `src/uiet/correspondence.py`. The in-memory ledger separates identity-to-correspondence indexing from correspondence records. It supports association, resolution, independent evolution, unbinding while retaining a record, explicit rebinding by correspondence ID, and branching into a distinct child correspondence with a parent link. The model exposes its conventional dependencies: identity index, correspondence records, process memory, and program implementation.

**Tests:** Added `tests/test_correspondence.py` with twelve tests covering equal-valued distinct identities, independent evolution, duplicate identity rejection, unbinding, explicit rebinding, unknown references, branching, branch independence, revision increments, detached snapshots, declared dependencies, and input validation.

**Documentation:** Added `docs/foundations/UIET_IDENTITY_ASSOCIATED_CORRESPONDENCE_v0.1.md`, defining identity, information value, correspondence, addressability, lineage, expected adversarial outcomes, and the remaining mechanism gap.

**Interpretation:** Equal information values need not collapse distinct associations when a system explicitly represents separate correspondence records. This is a narrow software result achieved through ordinary IDs and in-memory mappings. Unbinding an identity removes addressability while leaving its record in memory; explicit rebinding requires the retained correspondence ID. Branching creates a distinct child record and does not imply numerical identity with the parent. None of these results demonstrates correspondence without a carrier.

**Limitations:** Single-process in-memory model only. No physical erasure, secure zeroization, independent host, hidden-channel audit, storage-independent mechanism, or primary blinded trial was performed. UIET-EXP-001 remains blocked under its preregistered readiness gates.

**Decision and next step:** Define an adversarial correspondence challenge that removes or mutates identity labels, indices, and correspondence records independently, and distinguishes recovery, addressability, lineage, and authorization. Require candidate mechanisms to predict outcomes before testing. No merge to main or deployment is authorized.

**Related files:** `src/uiet/correspondence.py`; `tests/test_correspondence.py`; `docs/foundations/UIET_IDENTITY_ASSOCIATED_CORRESPONDENCE_v0.1.md`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-026 — Correspondence survival challenge

**Date:** 2026-12-06  
**Type:** Executable dependency-ablation challenge, tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** Which of identity recognition, information availability, correspondence resolution, addressability, and lineage remain when identity label, index, record, information value, lineage, and process state are independently removed?

**Implementation:** Added `src/uiet/correspondence_ablation.py`. The harness captures an explicit state record and applies independent interventions to immutable copies. It reports five dimensions separately and uses RECOVERED, ABSENT, or ABSTAIN. It performs no fallback lookup or inference. Added twelve tests in `tests/test_correspondence_ablation.py`.

**Documentation:** Added `docs/foundations/UIET_CORRESPONDENCE_SURVIVAL_CHALLENGE_v0.1.md`, recording the intervention matrix, expected implementation-specific outcomes, interpretation, limitations, and next experimental requirements.

**Expected/observed model semantics:** Removing the identity label leaves declared information bytes but prevents identity-specific resolution. Removing the index similarly blocks addressability. Removing the correspondence record makes its information unavailable in this model. Removing only the information bytes leaves the identity binding and correspondence record addressable, but does not recover the missing value. Removing lineage does not remove the current binding. Removing process state forces abstention across dimensions.

**Interpretation:** Information availability, identity recognition, correspondence representation, addressability, and lineage are distinct variables. A record may remain without its payload; a payload may remain without a trustworthy identity association. These outcomes are consequences of the explicit state representation in this harness and do not establish carrier-independent persistence.

**Limitations:** No physical or secure erasure, memory/cache/swap/backup/network inventory, independent host, hidden-channel audit, or primary blinded UIET-EXP-001 trial was performed. Recognition/addressability are not authorization. The harness is not a secure blinding boundary.

**Decision and next step:** Define a mechanism-neutral challenge with independently held randomized assignments, explicit allowed/prohibited information channels, and reviewed leakage controls. Primary blinded testing remains blocked until the preregistered readiness gates are satisfied. No merge to main or deployment is authorized.

**Related files:** `src/uiet/correspondence_ablation.py`; `tests/test_correspondence_ablation.py`; `docs/foundations/UIET_CORRESPONDENCE_SURVIVAL_CHALLENGE_v0.1.md`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-027 — Independent correspondence hypotheses

**Date:** 2026-12-06  
**Type:** Executable hypothesis prediction matrix, adversarial tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** Does identity-information correspondence depend on a representation, an uninterrupted causal process, or a more fundamental relation independent of both?

**Implementation:** Added `src/uiet/hypothesis_models.py`. It formalizes H1 representational correspondence, H2 causal correspondence, and H3 fundamental correspondence across four interventions: intact, representation removed, causal process interrupted, and both removed. Predictions separately describe correspondence existence, recoverability, and manifestation. The matrix uses SURVIVES, DOES_NOT_SURVIVE, and UNDERDETERMINED rather than forcing unsupported conclusions. Added ten tests in `tests/test_hypothesis_models.py`.

**Documentation:** Added `docs/foundations/UIET_INDEPENDENT_CORRESPONDENCE_HYPOTHESES_v0.1.md`, including definitions, intervention matrix, removal boundaries, falsification commitments, randomized-assignment constraint, and limitations.

**Interpretation:** H1 and H2 differ when explicit representation is removed while a causal process remains. H3 predicts ontological survival after both ordinary channels are removed, but does not yet provide a non-circular readout mechanism; recoverability and manifestation therefore remain underdetermined. A successful response after channel removal would trigger a leakage audit, not prove storage-independent existence.

**Limitations:** No physical erasure, independent trust-domain deployment, hidden-channel audit, primary blinded UIET-EXP-001 trial, or empirical validation was performed. The prediction matrix formalizes hypotheses; it does not instantiate H3.

**Decision and next step:** Specify a non-circular readout criterion for H3 and a threat-modelled inventory of information-bearing causal channels. Require a preregistered observation that could falsify H3. Primary blinded testing remains blocked pending independent review and the existing readiness gates. No merge to main or deployment is authorized.

**Related files:** `src/uiet/hypothesis_models.py`; `tests/test_hypothesis_models.py`; `docs/foundations/UIET_INDEPENDENT_CORRESPONDENCE_HYPOTHESES_v0.1.md`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-028 — Non-circular correspondence readout framework

**Date:** 2026-12-06  
**Type:** Executable protocol-readiness validator, adversarial tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** Can a proposed identity-information readout identify correspondence without circularly receiving the expected value, evaluator key, or assignment-correlated information through an undeclared channel?

**Implementation:** Added `src/uiet/readout_audit.py`. It validates the declared query boundary, preregistered outputs and criterion, mechanism description, evaluator-key separation, independent randomization, external lookup restrictions, channel inventory, and evidence for potential assignment-bearing channels. It distinguishes NOT_TESTABLE, AUDIT_INCOMPLETE, and ELIGIBLE_FOR_INDEPENDENT_REVIEW; it never reports proof of independence. Added fourteen tests in `tests/test_readout_audit.py`.

**Documentation:** Added `docs/foundations/UIET_NON_CIRCULAR_READOUT_FRAMEWORK_v0.1.md`, defining the minimum readout criterion, channel classes, audit statuses, falsification rules, and remaining review requirements.

**Interpretation:** Procedural eligibility for independent review does not prove that a real-world channel inventory is complete or that physical information-bearing channels are absent. A successful result after this gate would still require independent leakage investigation and replication.

**Limitations:** Validator checks supplied declarations only. No host inspection, physical erasure, independent trust-domain audit, primary assignments, blinded trial, or empirical validation was performed. UIET-EXP-001 remains blocked.

**Decision and next step:** Construct and independently review a threat model of the actual SUT/evaluator architecture, including every input, output, state, network, human, timing, and environmental channel. No merge to main or deployment is authorized.

**Related files:** `src/uiet/readout_audit.py`; `tests/test_readout_audit.py`; `docs/foundations/UIET_NON_CIRCULAR_READOUT_FRAMEWORK_v0.1.md`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-029 — Independent information channel threat model

**Date:** 2026-12-06  
**Type:** Executable declaration-level threat model, adversarial tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** Could assignment-correlated information remain available through transformed binary representations, execution state, timing, environmental interaction, causal processes, distributed fragments, or identity-associated correspondence?

**Implementation:** Added src/uiet/channel_threat_model.py. It defines eight channel families, trust boundaries, dependency declarations, evidence references, assignment-carrying capability, independence tests, and three distinct removal claims: PRESENT, CLAIMED_REMOVED, and VERIFIED_REMOVED. The validator blocks undeclared dependencies, missing inventory evidence, untested assignment-capable channels, and removal claims without independent evidence. UNKNOWN and OTHER categories remain incomplete. The report always preserves unknown-channel residual risk and never certifies independence. Added adversarial tests in tests/test_channel_threat_model.py.

**Documentation:** Added docs/foundations/UIET_INDEPENDENT_INFORMATION_CHANNEL_THREAT_MODEL_v0.1.md, with a channel taxonomy, threat surface, removal semantics, three explanatory classes, review methodology, falsification rules, and limitations.

**Interpretation:** The model distinguishes representation-based persistence, causal/process continuity, and the H3 fundamental-correspondence hypothesis. It can challenge declared channels but cannot inspect a live host, prove that a finite inventory is exhaustive, or instantiate H3. Even VERIFIED_REMOVED is an evidence-backed declaration that requires human review; the validator itself does not verify physical removal.

**Limitations:** No architecture-specific deployment inventory, physical side-channel measurement, independent trust-domain review, secure erasure, primary assignments, or blinded UIET-EXP-001 trial was performed. The independent-review and unknown-risk acknowledgement fields are declarations, not external attestations.

**Decision and next step:** UIET-EXP-001 remains blocked. Build an architecture-specific inventory and evidence plan, obtain independent review, and revise the threat model when new channels are discovered. No primary assignments, merge to main, or deployment are authorized.

**Related files:** src/uiet/channel_threat_model.py; tests/test_channel_threat_model.py; docs/foundations/UIET_INDEPENDENT_INFORMATION_CHANNEL_THREAT_MODEL_v0.1.md  
**Branch:** research/phase-1-core-model


## UIET-STEP-030 — Architecture-specific information continuity model

**Date:** 2026-12-06  
**Type:** Executable graph model, adversarial tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** Can continuity be represented as a property of transitions and relationships between changing states, rather than a property of one unchanged representation?

**Implementation:** Added src/uiet/continuity_architecture.py. It models state nodes, directed transitions, continuity-basis declarations (representational, causal, relational, unspecified), and explicit dependencies (representation, key/decoder, process state, history, identity index, external channel, environment). The audit checks identifiers, state references, sequence advancement, graph cycles, transformation descriptions, dependencies, evidence references, and changes in identity/information references. Branching is allowed as lineage, not treated as proof of numerical identity.

**Tests:** Added tests/test_continuity_architecture.py with 16 adversarial tests for representation turnover, causal and relational classifications, incomplete declarations, invalid edges, duplicate IDs, missing dependencies/evidence, identity/content changes, branching, and the false inference that an empty dependency list proves dependency-free operation.

**Documentation:** Added docs/foundations/UIET_ARCHITECTURE_SPECIFIC_INFORMATION_CONTINUITY_v0.1.md.

**Interpretation:** The model distinguishes representational persistence, causal/process continuity, and a relational continuity hypothesis. A changing representation does not establish representation-independent existence. The audit permanently reports both representation-independent support and fundamental correspondence as false because neither follows from graph consistency.

**Limitations:** The graph is a declared architecture, not a live runtime observer. It does not verify evidence, prove semantic equivalence, establish physical continuity, or demonstrate H3. No primary assignments, blinded UIET-EXP-001 trial, merge to main, or deployment occurred.

**Next step:** STEP-031 should apply dependency interventions to the graph and report recoverability, identity addressability, and lineage separately, with abstention when evidence is insufficient.

**Related files:** src/uiet/continuity_architecture.py; tests/test_continuity_architecture.py; docs/foundations/UIET_ARCHITECTURE_SPECIFIC_INFORMATION_CONTINUITY_v0.1.md  
**Branch:** research/phase-1-core-model


### STEP-030 CI correction — mixed transition bases

The first CI run (GitHub Actions run 47635620045) executed 177 tests and exposed one incorrect test expectation: the branching fixture combined representational and causal transitions, while the initial classifier reported the first matching basis only. Added HYBRID_DEPENDENT so mixed representational/causal architectures are not flattened into one category, and corrected the branching test to expect the mixed classification. This is a classification refinement, not a change to the research claim. Re-run verification pending.


## UIET-STEP-031 — Dependency intervention and continuity survival

**Date:** 2026-12-06  
**Type:** Executable model-level intervention evaluator, adversarial tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** What happens to recoverability, identity-specific addressability, and lineage when declared dependencies are removed or perturbed?

**Implementation:** Added src/uiet/dependency_intervention.py. Each dimension has an independent claim, required dependency identifiers, criterion, and evidence reference. Interventions remove one or more declared dependencies. Results distinguish ESTABLISHED_WITHIN_MODEL, NOT_ESTABLISHED, and ABSTAIN. An empty dependency list abstains rather than implying independence; unknown dependencies, missing criteria/evidence, and missing dimensions are not inferred. The report never establishes storage-independent existence or H3 and retains unknown-channel risk.

**Tests:** Added tests/test_dependency_intervention.py with 15 adversarial tests for intact baselines, single and combined interventions, dimension-specific effects, missing/undeclared dependencies, missing evidence/criteria, duplicate declarations, empty inventory, and residual unknown-channel risk.

**Documentation:** Added docs/foundations/UIET_DEPENDENCY_INTERVENTION_CONTINUITY_SURVIVAL_v0.1.md.

**Limitations:** No physical or runtime erasure, side-channel testing, independent architecture review, primary assignments, blinded UIET-EXP-001 trial, merge to main, or deployment occurred.

**Next step:** STEP-032 should define independent evidence protocols and positive, negative, and leakage controls for each outcome dimension before any primary trial is considered.

**Related files:** src/uiet/dependency_intervention.py; tests/test_dependency_intervention.py; docs/foundations/UIET_DEPENDENCY_INTERVENTION_CONTINUITY_SURVIVAL_v0.1.md  
**Branch:** research/phase-1-core-model

## UIET-STEP-032 — Independent evidence and control framework

**Date:** 2026-12-06  
**Type:** Executable control-plan auditor, adversarial tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** How can independent evidence distinguish genuine survival from resolver assertions, hidden-channel leakage, or evaluator contamination?

**Implementation:** Added src/uiet/evidence_controls.py. It defines positive, negative, and leakage controls; separate observations for recoverability, addressability, and lineage; evidence-register references; declared reviewer/operator/evaluator separation; preregistered expectations; custody references; and canary coverage against the declared channel inventory. Gate states are BLOCKED, INCOMPLETE, CONTROL_FAILURE, and ELIGIBLE_FOR_INDEPENDENT_REVIEW.

**Tests:** Added tests/test_evidence_controls.py with 17 adversarial tests for required controls, expected outcomes, leakage canary coverage/detection, reviewer separation, evidence registration and verification, duplicate records, and non-authorization safeguards.

**Documentation:** Added docs/foundations/UIET_INDEPENDENT_EVIDENCE_CONTROL_FRAMEWORK_v0.1.md.

**Interpretation:** Passing means only that a submitted control plan is internally complete and eligible for independent review. Positive controls test sensitivity to a known conventional path; negative controls test abstention when assignment-bearing state is withheld; leakage canaries test only declared, injected channels.

**Limitations:** The auditor does not run experiments, authenticate evidence or custody, verify physical removal, prove channel inventory completeness, authorize primary assignments, or establish storage-independent existence/H3. No primary assignments or UIET-EXP-001 trial occurred; no merge to main or deployment occurred.

**Next step:** STEP-033 should implement a reproducible synthetic control runner with separated evaluator/resolver processes, canary injection, blinded fixtures, and machine-readable audit outputs, without treating it as the primary experiment.

**Related files:** src/uiet/evidence_controls.py; tests/test_evidence_controls.py; docs/foundations/UIET_INDEPENDENT_EVIDENCE_CONTROL_FRAMEWORK_v0.1.md  
**Branch:** research/phase-1-core-model

## UIET-STEP-033 — Synthetic continuity experiment runner

**Date:** 2026-12-06  
**Type:** Integrated synthetic runner, separate-process resolver, control fixtures, reproducibility tests, and research specification  
**Status:** Implemented on research branch; CI verification pending

**Research question:** Can the separate evaluator/resolver protocol, positive/negative/leakage controls, and machine-readable audit output be integrated into one reproducible synthetic harness?

**Implementation:** Added src/uiet/synthetic_runner.py. The evaluator creates seeded opaque tokens and a private assignment map. The resolver is a child process receiving only JSON Lines identity-token requests. Positive control supplies conventional resolver-side mapping state; negative control supplies no mapping; leakage control injects an explicit environment canary. The auditor compares responses against evaluator assignments and emits aggregate control summaries plus canonical response-only JSON and SHA-256 digest.

**Tests:** Added tests/test_synthetic_runner.py with 13 tests for all controls, deterministic output, public/private data separation, digest integrity, fail-safe authorization flags, and input validation.

**Documentation:** Added docs/foundations/UIET_SYNTHETIC_CONTINUITY_EXPERIMENT_RUNNER_v0.1.md.

**Limitations:** Same-host subprocess is not a security boundary. Positive-control mapping is intentionally supplied to the resolver. Leakage canary tests one explicit environment channel only. This synthetic runner does not perform physical erasure, independent custody, full channel audits, primary assignments, or UIET-EXP-001. No merge to main or deployment occurred.

**Next step:** STEP-034 should integrate simulated dependency interventions and report recoverability, addressability, and lineage separately without treating simulated removal as physical erasure.

**Related files:** src/uiet/synthetic_runner.py; tests/test_synthetic_runner.py; docs/foundations/UIET_SYNTHETIC_CONTINUITY_EXPERIMENT_RUNNER_v0.1.md  
**Branch:** research/phase-1-core-model

### STEP-033 verification addendum

The first GitHub Actions run (47637183408) failed in the new synthetic-runner tests. Investigation identified JSON Lines framing using a literal backslash-n rather than newline delimiters, a negative-control metric definition issue, and a serialized warning string that caused a privacy assertion to fail. These were corrected in subsequent commits.

The 13 STEP-033 test assertions were then executed locally against the corrected runner implementation: 13 passed, 0 failed. The GitHub Actions workflow was not observed to trigger for the correction commits, so a fresh full-repository CI pass is **not claimed**. The earlier failed CI run executed 224 tests and must not be represented as a successful run.

The runner remains a same-host synthetic demonstration. No primary assignments, blinded primary trial, physical removal, merge to main, or deployment occurred.

## UIET-STEP-034 — Synthetic dependency intervention matrix

**Date:** 2026-12-06  
**Type:** Executable synthetic intervention model, adversarial tests, and research specification  
**Status:** Implemented on research branch; 11 new tests passed locally; full GitHub CI verification pending.

**Research question:** Do recoverability, identity-specific addressability, and lineage depend on the same declared state, or can they respond independently when selected dependencies are removed?

**Implementation:** Added `src/uiet/intervention_runner.py`. The fixture separates evaluator-held reference bytes, current binary representation, decoder key, identity label/index, process-state availability, record identity, current state, and history. Seven scenarios are evaluated: intact; representation removed; decoder removed; identity index removed; process state removed; history removed; and representation plus decoder removed. Each scenario reports recoverability, addressability, and lineage independently as ESTABLISHED_WITHIN_MODEL, NOT_ESTABLISHED, or ABSTAIN.

**Tests:** Added `tests/test_intervention_runner.py` with 11 tests covering the intact baseline, each dimension-specific intervention, process-state abstention, combined removal, immutable fixture behavior, reference mismatch, scenario inventory, and non-authorization safeguards. Local command: `PYTHONPATH=src python -m unittest discover -s tests -v`; result: 11 passed, 0 failed in the isolated STEP-034 test directory.

**Expected/observed model result:** Removing representation or decoder prevents recovery while addressability and lineage remain established within the model. Removing the identity index prevents addressability while the value remains decodable and lineage remains. Removing history prevents lineage while the other dimensions remain. Removing process state causes all dimensions to abstain. These outcomes follow from the explicit dependency design and are not empirical discoveries outside the model.

**Interpretation:** The implementation demonstrates that the three dimensions can be modelled and tested independently. It also makes conventional dependencies explicit: the recovery path requires both the current representation and decoder key. Successful recovery in the intact case is ordinary representation-dependent decoding.

**Limitations:** Interventions are immutable in-memory fixture changes, not physical or secure erasure. The evaluator reference remains available to the test harness. The XOR transform is pedagogical, not cryptographic. A finite dependency inventory cannot prove absence of unknown channels. No primary assignments, blinded UIET-EXP-001 trial, independent review, merge to main, or deployment occurred.

**Decision and next step:** STEP-035 should align the intervention matrix with the STEP-032 evidence/control gate and produce a unified machine-readable report. Review eligibility must remain separate from experimental authorization and from any claim of storage-independent existence.

**Related files:** `src/uiet/intervention_runner.py`; `tests/test_intervention_runner.py`; `docs/foundations/UIET_SYNTHETIC_DEPENDENCY_INTERVENTION_MATRIX_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### STEP-034 verification addendum

GitHub Actions workflow run [47637868545](https://github.com/Iamgetty/UIET/actions/runs/47637868545) completed successfully on the research branch. The `unit-tests` job (job ID `146045149288`) completed successfully, and its test log reported **235 tests run**. The run was triggered after the STEP-034 source, test, and documentation commits were present, so it included the 11 new intervention-matrix tests and the existing repository suite.

This verifies the software tests only. The seven intervention scenarios remain synthetic in-memory field removals; they do not verify physical erasure, exhaustive channel removal, independent custody, or storage-independent information existence. The primary UIET-EXP-001 trial remains unauthorized.

**CI run:** [47637868545](https://github.com/Iamgetty/UIET/actions/runs/47637868545)  
**Verified test job:** `146045149288`  
**Source commit:** `5248830e875c8a43dc5cb616bdee7ab72493fbce`  
**Test commit:** `ade13a07e0e435bd9815de2572a855caad68689f`  
**Documentation commit:** `18410ea0a14abeac24a635d37507f474dbe5a20f`


## UIET-STEP-035 — Unified evidence and continuity engine

**Date:** 2026-12-06  
**Type:** Integrated synthetic reporting engine, conservative evidence gate, deterministic artifact, and automated verification  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** Can synthetic controls, dependency interventions, and the evidence-control framework be combined into one reproducible report without allowing model-level success to masquerade as independent evidence?

**Implementation:** Added `src/uiet/unified_engine.py`. It executes STEP-033 positive/negative/leakage controls, STEP-034's seven intervention scenarios, and STEP-032's declaration-level evidence gate. It separately aggregates recoverability, addressability, and lineage outcomes. It serializes a canonical JSON report and computes SHA-256 over the exact UTF-8 bytes including the final newline.

**Evidence-gate safeguard:** The unified engine constructs only synthetic evidence records and marks every record `independently_verified=False`. The generated gate is therefore INCOMPLETE. It cannot promote its own test outputs to independent-review eligibility. Reviewer and custody placeholders are explicitly synthetic declarations.

**Tests:** Added `tests/test_unified_engine.py` with nine tests covering integration, conservative gate behavior, independent dimension aggregation, non-authorization, deterministic output, digest integrity, assignment/token privacy, and input validation. Initial CI attempts exposed incorrect expected aggregate counts in the new test; the assertions were corrected to match the seven-case matrix (recoverability established in 3 scenarios, addressability in 5, lineage in 5). The final full CI run passed.

**Actual result:** GitHub Actions run [47638195399](https://github.com/Iamgetty/UIET/actions/runs/47638195399) completed successfully. The `unit-tests` job (ID `146046189329`) reported **244 tests run; OK**.

**Interpretation:** The integrated engine reproducibly combines the existing synthetic control and intervention models while preserving a conservative evidence status. The dimension totals are model-level counts. They do not represent independent observations about a real-world system.

**Limitations:** Synthetic evidence is not independently verified; the gate remains INCOMPLETE. No physical erasure, independent host, external channel measurement, exhaustive inventory, primary assignments, blinded UIET-EXP-001 trial, merge to main, or deployment occurred. The report always sets primary authorization, physical-removal verification, and storage-independent existence to false.

**Decision and next step:** STEP-036 should design an evidence-ingestion boundary for externally produced artifacts, validating provenance metadata and cryptographic integrity while keeping reviewer independence and scientific acceptance as separate human-governed decisions. A valid signature or hash alone must not be treated as proof that an observation is scientifically sound.

**Related files:** `src/uiet/unified_engine.py`; `tests/test_unified_engine.py`; `docs/foundations/UIET_UNIFIED_EVIDENCE_CONTINUITY_ENGINE_v0.1.md`  
**Source commit:** `f4dc54c47f2bf72854f94881f573302da8d0c0d3`  
**Test correction commit:** `53c786f8efc266819f5eb833e0a11d47f2d06748`  
**CI run:** [47638195399](https://github.com/Iamgetty/UIET/actions/runs/47638195399)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-036 — Independent evidence ingestion boundary

**Date:** 2026-12-06  
**Type:** External artifact integrity/provenance validation, optional signer authentication, independent review disposition, and adversarial tests  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** Can UIET receive externally produced evidence while separating byte integrity, source authentication, provenance completeness, reviewer independence, and scientific acceptance?

**Implementation:** Added `src/uiet/evidence_ingestion.py`. It accepts raw artifact bytes with a claimed SHA-256 digest and declared collector, operator, evaluator, custody, collection time, and media type. It computes the digest over exact bytes, applies a 10 MiB size limit, optionally verifies HMAC-SHA256 against a caller-supplied trusted signer registry, and records a separate review decision: ACCEPT_FOR_RESEARCH, REJECT, or ABSTAIN. Reviewer must be distinct from declared collector, operator, and evaluator. Defects result in QUARANTINED status.

**Security semantics:** SHA-256 establishes byte equality against a submitted digest, not source identity. Optional HMAC establishes possession of a shared secret, not unique human identity. Provenance fields and custody references remain declarations until independently corroborated. The module does not parse or execute artifact bytes, persist evidence, or establish trusted timestamps.

**Scientific safeguards:** Review acceptance means accepted for research consideration only. Every result sets `scientific_truth_established=False` and `primary_trial_authorized=False`. Integrity, authentication, provenance completeness, review independence, and scientific validity are kept distinct.

**Tests:** Added `tests/test_evidence_ingestion.py` with 14 tests covering valid/invalid digests, HMAC verification, unknown signers, signature failure, reviewer separation, acceptance/rejection/abstention, duplicate IDs, incomplete provenance, artifact size, review metadata, and non-authorization.

**Actual result:** GitHub Actions run [47638388135](https://github.com/Iamgetty/UIET/actions/runs/47638388135) completed successfully. The `unit-tests` job (ID `146046810159`) reported **258 tests run; OK**.

**Limitations:** This is an in-memory validation boundary, not a durable registry or trusted timestamping service. Duplicate protection depends on caller-supplied prior IDs. HMAC is symmetric; production use requires secure key storage, rotation, revocation, and an appropriately governed signer registry. Reviewer role separation does not prove identity, institutional independence, competence, or absence of conflicts. No physical erasure, external measurement reproduction, primary assignments, blinded UIET-EXP-001 trial, merge to main, or deployment occurred.

**Decision and next step:** STEP-037 should build a durable append-only evidence registry with tamper-evident event chaining, duplicate-ID enforcement, and explicit artifact lifecycle events. It must not claim trusted time or immutable storage unless those guarantees are supplied by an independently operated external service.

**Related files:** `src/uiet/evidence_ingestion.py`; `tests/test_evidence_ingestion.py`; `docs/foundations/UIET_INDEPENDENT_EVIDENCE_INGESTION_v0.1.md`  
**Source commit:** `b4a7e5b9fc41ec00764c7306d5c3a69271deb8da`  
**Test commit:** `66de3eeea703b71a22e5c3b9874e92fc823e60c3`  
**CI run:** [47638388135](https://github.com/Iamgetty/UIET/actions/runs/47638388135)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-037 — Persistent append-only evidence registry

**Date:** 2026-12-06  
**Type:** Append-only evidence event ledger, canonical hash chain, artifact/review separation, integrity verification, and adversarial tests  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** Can externally ingested evidence and its review history be recorded as linked state transitions whose integrity can be independently checked, without confusing tamper evidence with immutable storage or trusted time?

**Implementation:** Added `src/uiet/evidence_registry.py`. The immutable `EvidenceRegistry` value object returns a new registry on append. It records two separate event types: ARTIFACT_REGISTERED and REVIEW_RECORDED. Artifact events store the exact SHA-256 digest and declared provenance metadata, but not raw artifact bytes or HMAC secrets. Review events bind the reviewer decision and rationale to the exact registered artifact digest. Duplicate artifact IDs are rejected. Registration independently recomputes the artifact digest from the supplied bytes and checks provenance completeness rather than relying solely on a caller-provided ingestion result.

**Hash-chain construction:** Each event contains a sequence number, deterministic event ID, event type, canonical JSON payload, previous-event SHA-256 digest, and its own SHA-256 digest. Verification checks ordering, sequence identifiers, previous-digest links, event digests, unique artifact identifiers, review references, exact digest binding, and reviewer role separation. Event payload mappings are read-only through the API.

**Truncation safeguard:** A valid chain prefix cannot reveal that later events were removed. The optional `expected_head_sha256` parameter compares the computed head against a separately retained anchor. The module does not create or authenticate such an external anchor.

**Tests:** Added `tests/test_evidence_registry.py` with 18 tests covering genesis, immutable append behavior, read-only payloads, raw-payload minimization, duplicate prevention, quarantine rejection, digest recomputation, incomplete provenance, separate review events, exact digest binding, reviewer separation, tampering, reordering, externally anchored truncation detection, unanchored-prefix limitations, and non-claims.

**Actual result:** GitHub Actions run [47638634730](https://github.com/Iamgetty/UIET/actions/runs/47638634730) completed successfully. The `unit-tests` job (ID `146047635599`) reported **276 tests run; OK**.

**Interpretation and limitations:** This provides application-level append-only semantics and tamper-evident event chaining. It is not write-once storage. An administrator can rewrite the complete registry and recompute its hashes unless independent storage controls and external head anchoring exist. Declared timestamps are not trusted timestamps. The registry does not establish real-world identities, chain of custody, scientific truth, or storage-independent information existence.

**Decision and next step:** STEP-038 should define a canonical export/import format and an external head-anchor interface, including verification against independently retained checkpoints. Persistent deployment must remain a separate design decision requiring transactional storage, access control, independent replication, and a governed anchor service.

**Related files:** `src/uiet/evidence_registry.py`; `tests/test_evidence_registry.py`; `docs/foundations/UIET_PERSISTENT_EVIDENCE_REGISTRY_v0.1.md`  
**Registry source commit:** `4f85ab216a9c442ceaf6fcefe585abe2f2a1c982`  
**Registry hardening commit:** `25034b4fee140a24b2c70efb686b3b4f9669b250`  
**Final test commit:** `f4c2ba01c622a735a8b7734da77d0d209bb2e234`  
**CI run:** [47638634730](https://github.com/Iamgetty/UIET/actions/runs/47638634730)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-038 — Portable registry transfer and external continuity anchoring

**Date:** 2026-12-06  
**Type:** Canonical export/import, registry reconstruction, independently retained head checkpoint, transfer-integrity verification, and adversarial tests  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** Can a registry be exported, transferred, reconstructed, and checked against a separately retained checkpoint so that alteration or truncation of transferred history is detectable?

**Implementation:** Added `src/uiet/evidence_transfer.py`. `export_registry` emits deterministic UTF-8 JSON with schema version, event count, chain head, and ordered events. `import_registry` validates structure and schema, reconstructs read-only event payloads, checks count/head consistency, and invokes the STEP-037 hash-chain verifier. `create_head_checkpoint` prepares a checkpoint containing an anchor identifier, event count, chain head digest, declared creation time, and digest of the exact exported bytes. `verify_transferred_registry` compares a received export against both checkpoint export digest and reconstructed event count/head.

**Tests:** Added `tests/test_evidence_transfer.py` with 16 tests covering deterministic export, round-trip reconstruction, invalid JSON/schema, tampering, reordering, count/head mismatch, valid checkpoint verification, tail truncation, byte changes, altered checkpoint, empty registry, required checkpoint metadata, and explicit non-claims.

**Actual result:** GitHub Actions run [47638779498](https://github.com/Iamgetty/UIET/actions/runs/47638779498) completed successfully. The `unit-tests` job (ID `146048101967`) reported **291 tests run; OK**.

**Interpretation and limitations:** Transfer verification establishes consistency with the supplied checkpoint under the implemented digest rules. The checkpoint has value only if retained independently from the export. This module creates and checks checkpoint records but does not publish, sign, authenticate, or timestamp them through an external service. It explicitly reports `external_anchor_authenticated=False` and `trusted_timestamp_established=False`. No scientific truth, physical immutability, external custodian identity, or storage-independent information existence is established.

**Decision and next step:** STEP-039 should specify a pluggable anchor-provider interface and a test-only provider, then define production requirements for independently operated checkpoint publication, authentication, retention, key management, timestamping if needed, and recovery. No external anchoring provider is configured by this step.

**Related files:** `src/uiet/evidence_transfer.py`; `tests/test_evidence_transfer.py`; `docs/foundations/UIET_EXTERNAL_CONTINUITY_ANCHORING_v0.1.md`  
**Source commit:** `9a42003a15c0dad6518af7b8db7cb7edad0e943c`  
**Test commit:** `564251d040aaa8c537c5ee9971e9b855dc2bd08d`  
**CI run:** [47638779498](https://github.com/Iamgetty/UIET/actions/runs/47638779498)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-039 — Independent anchor provider contract

**Date:** 2026-12-06  
**Type:** Provider abstraction, authenticated checkpoint records, monotonic history, rollback/conflict rejection, and test-only implementation  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** Can checkpoint publication and retrieval be separated from the registry process, with authenticated checkpoint records and explicit rejection of rollback or conflicting checkpoint history?

**Implementation:** Added `src/uiet/anchor_provider.py`. The module defines `CheckpointAuthenticator` and `AnchorProvider` protocols, an HMAC-SHA256 authenticator, and an `InMemoryAnchorProvider` test double. The provider verifies checkpoint signatures, rejects decreasing event counts and conflicting checkpoints for an already anchored event count, and treats identical checkpoint publication as idempotent. History verification checks signatures, anchor identity, monotonic event counts, and consistency between latest checkpoint and retained history.

**Tests:** Added `tests/test_anchor_provider.py` with 16 tests covering signing, tampering, key ID and secret mismatch, minimum key length, publication/retrieval, rollback, conflicting same-count checkpoints, idempotency, invalid signatures, history verification, tampered history, latest/history consistency, empty-provider behavior, schema rejection, and non-claims. The first CI attempt exposed a faulty test fixture: appending a record to the in-memory provider also changed its computed latest record. The test was corrected to use a provider wrapper that deliberately returns an inconsistent latest value.

**Actual result:** GitHub Actions run [47639003535](https://github.com/Iamgetty/UIET/actions/runs/47639003535) completed successfully. The `unit-tests` job (ID `146048802404`) reported **307 tests run; OK**.

**Interpretation and limitations:** HMAC-SHA256 proves possession of a shared secret under the test's key assumptions; it is not a public-key signature or unique real-world identity proof. The in-memory provider is not independent storage, has no durable retention, and does not establish organizational independence or trusted time. Production requires a separately administered provider, durable append-only or transparency-log storage, independently controlled keys, authenticated transport, access control, rotation/revocation, backup/recovery, monitoring, and retention policy. No external provider was selected or contacted.

**Decision and next step:** STEP-040 should combine registry export, independently retrieved signed checkpoint history, and recovery rules. It should test recovery from a lost local registry, stale snapshots, forked histories, and provider unavailability. Provider unavailability must not be interpreted as evidence that information ceased to exist.

**Related files:** `src/uiet/anchor_provider.py`; `tests/test_anchor_provider.py`; `docs/foundations/UIET_INDEPENDENT_ANCHOR_PROVIDER_v0.1.md`  
**Source commit:** `9b8d1a6a7b3099dec544eafc0a6f44fd70cdc702`  
**Initial test commit:** `739282239c79894c622160497691b257cff08550`  
**Test correction commit:** `1c66e6b0781e69a04d6e14c5a3d6eb96b9ca066f`  
**CI run:** [47639003535](https://github.com/Iamgetty/UIET/actions/runs/47639003535)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-040 — Registry recovery and continuity verification

**Date:** 2026-12-06  
**Type:** Recovery from transferred registry export, anchored history comparison, stale/fork/corruption classification, and indeterminate failure handling  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** Can a transferred registry copy be recovered after the original local registry is unavailable, while distinguishing a current snapshot from a valid stale snapshot, a fork, corruption, or an unverifiable state?

**Implementation:** Added `src/uiet/registry_recovery.py`. Recovery first validates the export structure and event hash chain, then retrieves the complete signed checkpoint history and latest checkpoint from the provider. It validates the history through STEP-039 and matches the snapshot against exact checkpoint export digest, event count, and head digest. Results are classified as RECOVERED_CURRENT, STALE_SNAPSHOT, CONFLICTING_HISTORY, CORRUPT_SNAPSHOT, or INDETERMINATE. A valid snapshot matching an earlier retained checkpoint is not accepted as current. A snapshot ahead of the latest checkpoint or with a forked same-count history is rejected as conflicting.

**Failure semantics:** Missing checkpoint history, invalid signatures, latest/history disagreement, and provider exceptions yield INDETERMINATE. Provider unavailability is not interpreted as evidence that the registry or information ceased to exist. Every result explicitly leaves provider independence, trusted timestamp, and storage-independent existence unestablished.

**Tests:** Added `tests/test_registry_recovery.py` with 12 tests covering current recovery after loss of the original local copy, stale snapshot detection, byte corruption, malformed exports, same-count fork detection, snapshots ahead of the anchor, invalid signatures, latest/history disagreement, missing history, provider unavailability, missing anchor ID, and non-claims. The first CI attempt exposed a fixture error: two independent snapshots had equal event counts, correctly triggering the provider's same-count conflict rule. The fixture was corrected to use an earlier registry state as a genuine prefix of the current registry.

**Actual result:** GitHub Actions run [47640163095](https://github.com/Iamgetty/UIET/actions/runs/47640163095) completed successfully. The `unit-tests` job (job ID `146052483238`) reported **319 tests run; OK**.

**Interpretation and limitations:** The tests show that the implemented recovery logic distinguishes the supplied snapshot against the supplied checkpoint history. They do not establish that a real production provider is independent, durable, complete, or resistant to coordinated compromise. HMAC is shared-secret authentication, not unique real-world identity proof. Declared times are not trusted timestamps. A recovery outcome does not establish scientific truth, physical immutability, exhaustive channel absence, or storage-independent information existence.

**Decision and next step:** STEP-041 should examine checkpoint-history equivocation and provider compromise more deeply, including cross-provider comparison and key-rotation/revocation semantics. Production-provider integration remains a separate decision; no external provider was selected or contacted. The primary UIET-EXP-001 trial remains unauthorized.

**Related files:** `src/uiet/registry_recovery.py`; `tests/test_registry_recovery.py`; `docs/foundations/UIET_REGISTRY_RECOVERY_CONTINUITY_v0.1.md`  
**Implementation commit:** `a0618b9e547cbecbccebb36dceb3fc9c0b85a3b9`  
**Test commit:** `cee1419d2cf9e0bd7eb9f55b3ee6807fb9ff557a`  
**Test-fixture correction commit:** `0cdc75022a2e342cb6cb6502cd9c0e102e4ecb33`  
**Documentation commit:** `0646ee14322155fcb5e688f964472045ec2d6ac7`  
**CI run:** [47640163095](https://github.com/Iamgetty/UIET/actions/runs/47640163095)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-041 — Checkpoint equivocation and multi-provider trust comparison

**Date:** 2026-12-06  
**Type:** Cross-provider checkpoint comparison, same-height fork/equivocation detection, quorum policy, provider outage classification, and signing-key rotation/revocation policy  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** Can UIET detect inconsistent authenticated checkpoint histories across multiple providers, while distinguishing a genuine same-height fork from a merely lagging provider and refusing to treat quorum as proof of truth or provider independence?

**Implementation:** Added `src/uiet/provider_consensus.py`. It defines explicit trusted-key policies, provider observations, and consensus outcomes. Each provider history is checked for trusted key IDs, valid HMAC signatures, anchor identity, strictly advancing event counts, and consistency between the provider's latest checkpoint and its retained history. Cross-provider histories are compared at each event count; different authenticated checkpoint identities at the same anchor and event count are classified as EQUIVOCATION. A provider with a lower latest event count is treated as lagging, not automatically as an equivocator. A configured quorum is required for agreement on the highest reported checkpoint.

**Key lifecycle model:** The caller may trust multiple key IDs simultaneously to model rotation. A key marked revoked is rejected. This is an explicit current policy flag only: the implementation does not establish a trusted revocation time, historical validity window, emergency compromise cutoff, or signed key-transition chain. HMAC remains shared-secret authentication; holders of a key can generate valid signatures for its key ID.

**Tests:** Added `tests/test_provider_consensus.py` with 13 tests covering quorum agreement, same-height cross-provider forks, lagging providers, insufficient/invalid quorum, provider unavailability, revoked keys, coexistence of rotated keys, invalid signatures, internal provider equivocation, provider ID validation, quorum bounds, and non-claims. Test development exposed fixture defects: an invalid non-hex digest was initially used for a synthetic fork, causing the provider query to fail before the equivocation could be presented; the fixture was corrected to use valid digest values. An invalid quorum expectation was also corrected to distinguish a quorum larger than the configured provider count (invalid request) from too few valid reports.

**Actual result:** GitHub Actions run [47640586732](https://github.com/Iamgetty/UIET/actions/runs/47640586732) completed successfully. The `unit-tests` job (ID `146053822750`) reported **332 tests run; OK**.

**Interpretation and limitations:** A quorum is agreement among the authenticated reports supplied to one comparison call, under the caller's configured key policy. It does not prove truth, completeness, global consistency, or independent ownership. Provider IDs are caller-supplied labels and do not prove distinct organizations, administrators, networks, cloud accounts, or control planes. The implementation detects conflicting views only among histories supplied in the same comparison call; it is not a global gossip protocol or public transparency log. Declared checkpoint times are not trusted timestamps. Key revocation is not time-qualified, so this step cannot adjudicate whether a checkpoint signed before a real-world key compromise should remain valid.

**Decision and next step:** STEP-042 should design a witnessed append-only transparency protocol with signed tree heads, inclusion and consistency proofs, independent witnesses, and client gossip/fork detection. It must specify how clients retain and compare prior tree heads so a provider cannot silently show different views to disconnected clients. No external provider was contacted. No primary UIET-EXP-001 assignments or trials were generated or executed; no merge to main or deployment occurred.

**Related files:** `src/uiet/provider_consensus.py`; `tests/test_provider_consensus.py`; `docs/foundations/UIET_PROVIDER_CONSENSUS_v0.1.md`  
**Implementation commit:** `b0a666718ae54bb6288f444214418de40cd5f939`  
**Test commit:** `857a045ceed0fe2774503911aec39c1d55b428aa`  
**Equivocation classification commit:** `d44d9e0fae3cba9c4ee8415d32b4b7265977f6b8`  
**Quorum test correction commit:** `dacccc1410f7d602f0e378abc8ddffe38a4b3cb8`  
**Observed-history detection commit:** `91a521c7e42db827a0ce6755146c8c8e68ced6d8`  
**Explicit equivocation status commit:** `4a873318e95e49475db80881f48340b14df6bfa2`  
**Final test-fixture correction commit:** `30561fbde20e21aa8a2539966b92b5140236d5ef`  
**CI run:** [47640586732](https://github.com/Iamgetty/UIET/actions/runs/47640586732)  
**Branch:** `research/phase-1-core-model`
