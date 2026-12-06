# UIET STEP-036 — Independent Evidence Ingestion Boundary v0.1

**Date:** 2026-12-06  
**Status:** Implemented on research branch; full CI verification passed (258 tests).

## Purpose

Accept externally produced evidence artifacts without allowing UIET's own synthetic engine to certify their scientific meaning. Separate receipt, byte integrity, optional signer authentication, provenance completeness, reviewer independence, and review disposition.

## Data model

`EvidenceArtifact` carries an artifact identifier, raw bytes, claimed SHA-256, collector/operator/evaluator identifiers, custody reference, collection timestamp, media type, and optional signer/HMAC fields.

`ReviewRecord` carries a reviewer identifier, decision, rationale, and review timestamp.

`IngestionResult` records the computed digest, integrity result, optional HMAC result, provenance completeness, reviewer independence, issues, warnings, and final workflow status.

## Processing states

- **INTEGRITY_VERIFIED:** submitted bytes match the supplied SHA-256 digest; this does not authenticate the source.
- **AUTHENTICATED:** integrity passes and a registered HMAC-SHA256 shared-secret signature verifies.
- **QUARANTINED:** digest, provenance, signer, reviewer-separation, or review-metadata validation fails.
- **REVIEW_ACCEPTED:** an independent reviewer explicitly accepts the artifact for research consideration.
- **REVIEW_REJECTED:** an independent reviewer rejects it.
- **REVIEW_ABSTAINED:** an independent reviewer declines to reach a decision.

A valid artifact with complete provenance but no HMAC is integrity-verified, not authenticated. HMAC is optional and uses a shared secret; it is not a public-key signature or proof of a unique human identity.

## Reviewer independence

The reviewer must be non-empty and distinct from the declared collector, operator, and evaluator. This is a basic role-separation check, not verification of real-world identity, institutional independence, conflict-of-interest absence, or reviewer competence.

## Security and scientific safeguards

- Maximum artifact size is 10 MiB.
- The module accepts raw bytes and computes SHA-256 over the exact supplied bytes; it does not parse or execute artifact content.
- Duplicate artifact IDs can be rejected using the caller-supplied previously-seen ID set. Durable uniqueness requires a persistent transactional registry, not this in-memory helper.
- HMAC secrets are supplied by the caller and are never serialized into the result. Production integration must use a secret manager and a controlled key-rotation/revocation process.
- Hashes and HMACs establish limited integrity/authentication properties, not that an observation is accurate, reproducible, unbiased, or relevant.
- Review acceptance means accepted for research consideration only.
- Every result sets `scientific_truth_established=False` and `primary_trial_authorized=False`.

## Tests

Fourteen tests cover integrity, HMAC verification and failure, unknown signers, reviewer independence, acceptance/rejection/abstention, duplicate IDs, missing provenance, size limits, review metadata, and non-authorization.

## Limitations and next step

This is a pure ingestion/validation boundary. It does not persist artifacts, create trusted timestamps, validate institutional credentials, establish chain of custody, verify public-key signatures, or independently reproduce experimental measurements. STEP-037 should add a durable append-only evidence registry and tamper-evident event chain, while keeping trusted timestamping and external identity verification as explicit integrations.
