# UIET STEP-061 — Dependency-aware experimental evidence custody protocol v0.1

**Status:** Implemented as a record-validation prototype on `research/phase-1-core-model`. Not a deployed custody service and not authorization to run UIET-EXP-001.

## Research question

Can trial records be structured so that the system under test receives only opaque identity tokens, evaluator assignments remain outside the system under test, outputs are sealed before key reveal, and declared evidence dependencies and custody events can be independently audited?

## Implemented model

Module: `src/uiet/experiment_evidence.py`

Tests: `tests/test_experiment_evidence.py`

The module defines:

- `EvidenceArtifact`: opaque artifact reference, trial association, artifact kind, SHA-256 digest, creation sequence/time, producer role, evidence references, and a declared-sealed flag.
- `TrialEvidenceRecord`: opaque identity-token and query references, an opaque assignment-commitment reference, response, raw-output artifact reference/digest, recording time, provenance references, and explicit deviations. It has no field for the plaintext assignment value.
- `CustodyEvent`: per-artifact event sequence, actor and role, event kind, timestamp, clock-source reference, predecessor event, evidence reference, and optional digest.
- `DependencyRecord`: declared dependency graph and evidence references.
- `ExperimentEvidenceBundle`: trial/artifact/event collections, privileged role assignments, key custodian, reveal time, frozen protocol/analysis/randomization references, reviewer and leakage-audit references, clock sources, channel-inventory declaration, and external-anchor references, and separately declared external provenance references.
- `EvidenceAssessment`: blockers, warnings, per-trial audit, duplicate identity/query findings, unresolved dependencies, cycles, pre-reveal sealing status, and bounded classification.

## Validation rules

1. Trial, artifact, custody-event, and dependency references must be unique.
2. One opaque identity token and one query reference may occur only once in the supplied trial set.
3. The assignment is represented only by an opaque commitment reference in the trial record; the plaintext BLUE/RED assignment is not a field in this model.
4. Every trial output must resolve to a `RAW_OUTPUT` artifact for that trial and carry the same declared digest.
5. Artifacts require valid SHA-256 syntax, positive creation sequence, declared producer role, creation timestamp, evidence-reference resolution, and a custody chain beginning with CREATE.
6. Custody event sequences must be contiguous, predecessor links must form a chain, clock sources must be declared, and HASH must match the artifact's declared digest.
7. Each artifact requires HASH and SEAL events and a declared sealed state. Sealing and all custody activity must precede key reveal.
8. Trial recording and artifact creation timestamps must be timezone-aware and consistent with pre-reveal chronology.
9. Privileged roles (assignment controller, key custodian, SUT operator, evaluator, independent reviewer) require distinct actor identities. The assignment-key custodian cannot overlap another privileged role.
10. Dependency references must resolve and dependency cycles are reported as blockers.
11. Protocol, frozen analysis, randomization, reviewer, leakage-audit and clock-source references are required. An incomplete channel inventory blocks eligibility.
12. Deviations are surfaced as warnings and are never silently excluded. `ABSTAIN` remains distinct and is explicitly warned as incorrect under the preregistered primary scoring rule.

## Classification semantics

- `INELIGIBLE`: one or more structural blockers exist.
- `ELIGIBLE_WITHIN_DECLARED_BOUNDARY`: no modeled blocker was found in the supplied records. This is not an independent review decision, experiment authorization, proof of isolation, or proof that the declared dependency inventory is exhaustive.

The assessment always returns `scientific_truth_established=False` and `primary_trial_authorized=False`.

## Security and epistemic limitations

- The validator receives metadata and declared references, not the underlying artifact bytes. A syntactically valid SHA-256 digest is not a recomputation of the payload.
- SHA-256 commits to bytes; it does not authenticate authorship, trusted time, secrecy, or truth.
- A local hash chain can be rewritten or truncated by an actor controlling the complete record unless its head is retained by an independent trusted party. An external-anchor reference is only a declaration here; this module does not contact or authenticate an anchor provider.
- Actor identifiers and role assignments are supplied claims. The validator does not authenticate people, prove organizational independence, or enforce operating-system/process isolation.
- Timestamps and clock-source identifiers are supplied claims. Timezone-aware formatting and monotonic order do not establish a trusted clock.
- The assignment commitment is an opaque reference, not a public hash of a low-entropy BLUE/RED value. The actual commitment/key custody mechanism must be designed and reviewed separately; the SUT must not receive the assignment key.
- The channel inventory is finite and caller-declared. Unknown channels, collusion, covert channels, compromised infrastructure, and unobserved human knowledge remain possible.
- A clean assessment is limited to the modelled records and declared boundary. It does not demonstrate storage-independent information existence or Dynamic Binary Persistence.

## Experimental status and decision

No primary assignments were generated. No primary trial, real intervention, key reveal, or blinded evaluation was executed. This milestone builds a record-audit layer only. Independent scientific and security review, verified custody infrastructure, a frozen protocol, and explicit approval remain prerequisites before UIET-EXP-001 can run.

## Next step

STEP-062 should add a replayable, canonical evidence-bundle serialization and an independent verifier interface. It should define a versioned schema, reject ambiguous encodings, verify payload bytes against digests, and export a signed/anchored manifest without exposing assignment values to the system under test. Cryptographic signatures and trusted timestamps must be treated as separate claims with separately managed trust roots.
