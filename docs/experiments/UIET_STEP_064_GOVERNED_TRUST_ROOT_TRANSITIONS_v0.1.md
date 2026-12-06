# UIET STEP-064 — Governed trust-anchor provisioning and transition verification v0.1

## Research question

Can an independent verifier import a complete trust-root history, establish that it descends from a genesis policy provisioned outside the evidence system, replay every governed transition, and derive the current signing-key pins used by STEP-063?

## Design

STEP-050 already implements threshold-signed root rotation and recovery, epoch/sequence checks, predecessor-digest binding, history replay, and fork-preserving reconciliation. STEP-064 does not replace that lifecycle. It adds the missing provisioning/export boundary between that lifecycle and STEP-063's detached-manifest verifier.

The new `src/uiet/trust_anchor_provisioning.py` provides:

1. A deterministic, versioned canonical JSON export of the genesis policy and complete signed transition history.
2. Strict import checks: duplicate-key rejection, exact schemas, bounded input, type validation, canonical-byte equality, and replay through STEP-050's validator.
3. An explicit externally supplied SHA-256 pin over the canonical genesis policy. A missing or malformed pin is rejected. There is no trust-on-first-use fallback.
4. A manifest trust-store adapter that is available only after the exported history passes both the external genesis pin and transition-chain validation. It exposes only the current root set and epoch to STEP-063.
5. A comparison function that requires two independently provisioned histories and preserves valid forks without choosing a winner.

## Trust boundary and assumptions

The genesis digest must be delivered through a channel independent of the exported history and of the system under test. The software cannot prove that the human/operator obtained that digest from a legitimate authority. A digest pin also does not provide secrecy or availability.

The transition signatures and thresholds are checked using STEP-050's Ed25519 policy. Threshold count does not establish organizational, geographic, infrastructure, or administrative independence among signers. Recovery remains dependent on the recovery keys and their custody; if the required recovery quorum is compromised, this design has no magical recovery path.

The adapter maps active root key IDs to STEP-063 manifest key IDs, and the root authority ID to the manifest signer ID. Deployments must use that binding convention or implement a separately reviewed mapping. Historical keys are not silently promoted into the current manifest trust store. Historical evidence verification is a separate policy decision.

No trusted timestamp is created. Export order and claimed timestamps are not trusted time. The verifier detects a presented fork only when it can compare independently provisioned histories/checkpoints; it cannot discover every withheld branch from a single view.

## Tests

Added `tests/test_trust_anchor_provisioning.py` with 18 tests covering deterministic round trips, genesis and rotated histories, required/mismatched external pins, invalid transition signatures/payloads, manifest-store derivation, historical-key exclusion, duplicate JSON keys, noncanonical serialization, unsupported schema, invalid UTF-8, size limits, fork preservation, and alternate-genesis substitution.

## Interpretation

A `TRUSTED` result means: the received canonical history matches the externally supplied genesis digest and every transition validates under the declared threshold policy. It does not prove that the genesis authority is legitimate, that signers are independent, that keys were uncompromised, that the history is globally complete, or that signed evidence is scientifically true.

This is a trust-provisioning and cryptographic governance component. It is not evidence for storage-independent information existence or the UIET proposition.

## Experimental status

No primary assignments, blinded trials, real interventions, or key reveals were generated or executed. No merge to `main` or deployment occurred.
