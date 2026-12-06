# UIET STEP-039 — Independent Anchor Provider Contract v0.1

**Date:** 2026-12-06  
**Status:** Implemented on research branch; full CI verification passed (307 tests).

## Research question

Can checkpoint publication and retrieval be separated from the registry process, with authenticated checkpoint records and explicit protection against rollback or conflicting checkpoint history?

## Provider contract

Added `src/uiet/anchor_provider.py` with three interfaces:

- `CheckpointAuthenticator`: signs and verifies checkpoint records.
- `AnchorProvider`: publishes signed checkpoints, retrieves the latest checkpoint, and returns retained history.
- `InMemoryAnchorProvider`: deterministic test double implementing the provider contract.

The provider rejects invalid signatures, decreasing event counts, and conflicting checkpoints for an already anchored event count. Re-publishing an identical checkpoint is idempotent. History verification checks every signature, anchor identity, monotonic event count, and consistency between latest checkpoint and retained history.

## Authentication model

The prototype uses HMAC-SHA256 with a key identifier and a minimum 32-byte shared secret. This is message authentication based on shared-secret possession. It is not a public-key signature, does not establish a unique real-world identity, and does not prove that the provider is organizationally independent. Key storage, rotation, revocation, and access policy are outside this test implementation.

## Test-only provider boundary

The in-memory provider exists only to test the contract. It is not independent from the process running it, loses data when the process ends, and can be rewritten by an operator with process access. The verification result always reports `provider_independence_established=False` and `trusted_timestamp_established=False`.

## Tests

Sixteen tests cover signing, signature tampering, key mismatch, insufficient secret length, publication/retrieval, rollback rejection, conflicting same-sequence rejection, idempotency, invalid-signature rejection, multi-checkpoint verification, tampered history, latest/history consistency, empty provider behavior, schema rejection, and non-claims.

## Production requirements not implemented

A production provider requires a separately administered trust boundary; authenticated transport; durable append-only or transparency-log storage; independently controlled signing keys; documented key rotation/revocation; access controls; backup and recovery; conflict resolution; monitoring; and an explicit retention policy. A trusted timestamp authority is a separate optional integration. No provider service is selected or contacted by this step.

## Interpretation

This step demonstrates a software contract and adversarial test double for checkpoint publication and retrieval. It does not demonstrate an independent external anchor in operation, durable persistence, trusted time, or UIET's central ontological proposition.

## Next step

STEP-040 should add a recovery verifier that combines the portable registry export, independently retrieved signed checkpoint history, and recovery rules. It should test recovery from a lost local registry, stale snapshots, forked histories, and unavailable providers without treating provider unavailability as evidence that information ceased to exist.
