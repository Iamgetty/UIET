# UIET STEP-062 — Canonical evidence-bundle serialization and independent verification

**Version:** 0.1  
**Date:** 2026-12-06  
**Status:** Implemented on research branch; CI verification pending.

## Objective

Make STEP-061 evidence bundles portable and reproducible while allowing a separate verifier to inspect the exact bytes received, recompute their digest, decode a strictly versioned schema, and re-run the declared-boundary evidence audit.

## Implementation

- `src/uiet/evidence_bundle_codec.py` defines schema `uiet.experiment-evidence.v1`.
- UTF-8 JSON is serialized with sorted object keys, compact separators, Unicode preservation, and non-finite numbers forbidden.
- The decoder rejects duplicate JSON keys, invalid UTF-8, unsupported schema versions, unknown/missing fields, invalid enum values, type coercions, non-byte inputs, empty payloads, and payloads larger than 16 MiB.
- `verify_evidence_bundle(payload)` computes SHA-256 over the exact received bytes, decodes the schema, re-serializes it, requires byte-for-byte canonical equality, and runs the STEP-061 metadata audit.
- The verification result preserves audit blockers and warnings. It always reports `scientific_truth_established=False` and `primary_trial_authorized=False`.

## Verification semantics

Three outcomes must not be conflated:

1. **Byte integrity:** the verifier can calculate a digest for the exact byte sequence it received. A digest is useful for later comparison but does not prove who created the bytes.
2. **Canonical/schema validity:** the bytes conform to the declared schema and canonical encoding. This does not prove the assertions in the bundle are true.
3. **Declared-boundary evidence audit:** STEP-061 checks the records and dependencies supplied. A passing audit is not proof that the inventory is exhaustive or that actors, clocks, physical custody, or external anchors are authentic.

The codec does not implement digital signatures, trusted timestamping, secure key custody, or a real external anchoring service. Those require independently managed trust roots, operational controls, and a separately reviewed threat model. A caller-supplied external-anchor reference remains a declaration, not authentication.

## Tests

`tests/test_evidence_bundle_codec.py` covers round-trip equality, deterministic serialization, schema versioning, digest recomputation, tampering, canonical-byte enforcement, duplicate keys, unknown/missing fields, invalid enums and types, invalid UTF-8, size limits, and preservation of STEP-061 audit blockers and limitations.

## Scientific boundary

No primary assignments, blinded trials, or real interventions were generated or executed. This milestone improves evidence portability and reproducibility; it does not demonstrate storage-independent information existence, independent correspondence, or Dynamic Binary Persistence. No merge to `main` or deployment is authorized by this work.

## Next research direction

STEP-063 should specify detached signed manifests and independent trust-root verification, with key custody outside the system under test. The design must avoid circular trust, disclose trust-root bootstrap assumptions, and distinguish signature validity from trusted time and factual truth.
