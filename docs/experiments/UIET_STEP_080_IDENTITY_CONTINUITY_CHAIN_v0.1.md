# UIET STEP-080 — Identity continuity across changing representations

**Date:** 2026-12-07  
**Type:** Signed identity/version-chain audit  
**Status:** Implemented and verified on research branch; full GitHub Actions suite passed (1,005 tests).

## Research question

Can an identity-associated correspondence remain verifiable while the associated payload changes, without treating the payload's byte representation as the identity itself?

## Hypothesis

A stable identity anchor can sign an ordered chain of version records. Each record binds the identity fingerprint, sequence number, payload digest, and digest of the preceding signed record. A verifier can then test whether changing payload versions remain associated with the same operational identity.

## Implementation

Added `src/uiet/identity_continuity_chain.py`:

- Derives a domain-separated identity fingerprint from an Ed25519 public key.
- Signs version records containing schema, identity fingerprint, sequence, payload SHA-256, and predecessor-record digest.
- Links records in order; the initial record uses a zero predecessor digest.
- Verifies the public-key identity binding, payload digest, sequence, predecessor link, and Ed25519 signature.
- Reports verified sequences, payload digests, whether payload representations changed, dependencies, and limitations.
- Distinguishes verified chain, identity mismatch, invalid signature, broken chain, invalid record, and insufficient evidence.

Added `tests/test_identity_continuity_chain.py` with 20 deterministic tests covering changing and unchanged payloads, stable identity fingerprint, payload binding, predecessor linkage, wrong public key, payload/signature/predecessor tampering, record reordering, missing records/payloads, single-version chain, invalid input, and dependency disclosure.

## Interpretation

This model separates an operational identity anchor from the changing payload. The same public-key fingerprint can be verified across multiple payload versions, while signatures bind each version to the identity and to the preceding record. It tests a specific cryptographic correspondence mechanism.

The result is not identity continuity without information-bearing state. The public key, private signing capability, signed version records, and payload bytes or trusted payload digests are dependencies. The verifier cannot detect a conflicting history it never receives; independent checkpoints or gossip would be needed for split-view detection.

## Limitations and non-claims

- The public key identifies a cryptographic signing authority, not a human, legal entity, or metaphysical identity.
- A valid signature proves control of the corresponding private key at signing, subject to key custody assumptions; it does not prove truth of payload claims.
- No trusted timestamp, independent witness quorum, external custody, or complete channel inventory is supplied by this module.
- No test removes every identity-bearing or correspondence-bearing representation.
- No carrier-free persistence, storage-independent existence, or validation of the UIET ontological proposition is demonstrated.

## Experimental status

Deterministic software over synthetic payload versions only. No external identity provider, hardware key, physical erasure, or primary blinded trial was used. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

## Related files

- `src/uiet/identity_continuity_chain.py`
- `tests/test_identity_continuity_chain.py`
- `docs/experiments/UIET_STEP_080_IDENTITY_CONTINUITY_CHAIN_v0.1.md`
- `docs/RESEARCH_LOG.md`

**Branch:** `research/phase-1-core-model`
