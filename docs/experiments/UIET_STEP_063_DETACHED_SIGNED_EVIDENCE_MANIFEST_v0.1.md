# UIET STEP-063 — Detached cryptographic evidence manifests

**Version:** 0.1  
**Date:** 2026-12-06  
**Status:** Implemented on research branch; CI verification pending.

## Objective

Bind a canonical STEP-062 evidence bundle to a detached digital signature. A verifier receives the bundle bytes, the detached manifest bytes, and a trust store provisioned independently of the system under test (SUT). The verifier recomputes the bundle digest and verifies the manifest signature against the externally pinned Ed25519 public key.

## Implementation

- `src/uiet/detached_evidence_manifest.py`
- `tests/test_detached_evidence_manifest.py`
- Manifest schema: `uiet.detached-evidence-manifest.v1`
- Ed25519 signs canonical UTF-8 JSON containing the exact bundle SHA-256, bundle schema, signer/key identifiers, key epoch, claimed timestamp, protocol and analysis references, and a reviewer reference.
- Private keys are passed to the signing function and are never serialized into the bundle or manifest.
- The verifier rejects malformed/noncanonical manifests, duplicate JSON keys, invalid fields, unknown/revoked keys, signer/key binding mismatch, stale key epochs, invalid signatures, and payload digest mismatch.
- Trust pins are represented by `ManifestTrustStore`; provisioning that store is an explicit out-of-band trust decision.

## Trust and security assumptions

The public key must reach the verifier through a separately governed and authenticated channel. If an attacker can replace both the manifest and the trust store, signature verification provides no protection. The current module does not itself bootstrap, distribute, rotate, or recover trust roots; it consumes externally pinned keys and declared current epochs/revocations.

The signer ID is bound to the pinned key. The reviewer reference is signed metadata only; it does **not** prove that the reviewer actually reviewed or approved the bundle. The signature authenticates the manifest relative to the pin, not the signer's independence from the SUT or other actors.

## What a valid signature establishes

Given an uncompromised, correctly provisioned public-key pin, a valid result establishes that:
1. The manifest signature verifies under the pinned Ed25519 key.
2. The signer ID and key ID match that trust-store entry.
3. The exact bundle bytes supplied to the verifier match the signed digest.
4. The key is not listed as revoked and the declared epoch matches the verifier's current epoch.

It does **not** establish:
- Trusted creation time. The timestamp is signed but remains a signer claim; no trusted timestamp authority or clock attestation is implemented.
- Physical custody, secure key storage, or signer independence.
- That the referenced protocol, analysis, or reviewer actually exists or is valid.
- The truth or completeness of the evidence, or storage-independent information existence.

## Tests

The 20 tests cover round-trip canonical encoding, successful verification, payload and metadata tampering, unknown/revoked/stale keys, signer binding, wrong public key, duplicate keys, noncanonical JSON, unknown fields, invalid signatures, claimed-time limitations, and non-claims around scientific truth and independence.

## Experimental status

No primary assignments, blinded trials, or real interventions were generated or executed. This implementation does not authorize the primary experiment. No merge to `main` or deployment occurred.

## Next step

STEP-064 should add a governed trust-root provisioning and transition verifier, including pinned genesis, threshold-signed rotation/recovery, rollback/fork detection, and a separately witnessed trust-store update process. A future protocol should also require a reviewer countersignature if reviewer approval is intended to be asserted rather than merely referenced.
