# UIET STEP-037 — Persistent Append-Only Evidence Registry v0.1

**Date:** 2026-12-06  
**Status:** Implemented on research branch; full CI verification passed (276 tests).

## Research question

Can evidence and its review history be recorded as a sequence of linked state transitions whose integrity can be independently checked, without confusing cryptographic tamper evidence with immutable storage or trusted time?

## Architecture

The `EvidenceRegistry` is an immutable value object. Appending returns a new registry instance and leaves the previous instance unchanged. It supports two event types:

1. `ARTIFACT_REGISTERED`: records artifact ID, SHA-256 digest, media type, declared collector/operator/evaluator, custody reference, declared collection timestamp, optional signer ID, signer-authentication result, and ingestion status.
2. `REVIEW_RECORDED`: records artifact ID and exact artifact digest, reviewer, decision, rationale, and declared review timestamp.

Raw artifact bytes and HMAC secrets are never copied into the registry event payload.

## Hash-chain construction

Each event contains a sequence number, deterministic event ID, event type, canonical payload, and previous-event SHA-256 digest. The event digest is SHA-256 over canonical UTF-8 JSON with sorted keys, compact separators, and a final newline.

The first event references a zero-filled 64-character genesis digest. Each subsequent event references the preceding event digest. Verification checks sequence, event IDs, previous-digest linkage, event digest, unique artifact IDs, review-to-artifact references, exact artifact digest binding, and reviewer role separation.

## Truncation and external anchoring

A chain can detect alteration and reordering when verified against a trusted head digest. A valid prefix is itself a valid chain; therefore, if the final events are removed, the remaining prefix cannot detect that truncation by itself. The optional `expected_head_sha256` parameter supports comparison against a head digest retained independently (for example, by a separate custodian or transparency service). This code does not create that independent anchor.

## Append-only and immutability limits

The API provides append-only semantics by returning a new immutable registry object and exposing no mutation/deletion operation. This is not a write-once medium. A process owner, repository administrator, or database administrator can replace the entire registry unless storage permissions, independent replication, external anchoring, and operational controls prevent it.

Declared timestamps are not trusted timestamps. Hashes do not prove authorship, identity, custody, truth, completeness, or scientific reproducibility.

## Tests

Eighteen tests cover genesis, immutable append behavior, payload minimization, duplicate prevention, quarantine rejection, digest mismatch, separate review events, review binding, reviewer separation, event alteration, reordering, anchored truncation detection, unanchored-prefix limitation, and explicit non-claims.

## Next step

STEP-038 should add a serialization/export-import format and a separately managed head-anchor interface. A production backend would need transactional uniqueness, access controls, independent replication, and an external timestamp/anchor provider. These integrations must be specified and tested rather than assumed.
