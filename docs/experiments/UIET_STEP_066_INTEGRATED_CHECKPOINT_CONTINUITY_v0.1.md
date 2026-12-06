# UIET STEP-066 — Integrated witness and Merkle continuity gate v0.1

## Objective

Join the previously separate mechanisms so a client advances a retained checkpoint only after validating (1) the checkpoint's Ed25519 witness quorum, (2) declared witness-diversity requirements, (3) the signed predecessor-checkpoint digest, and (4) STEP-042's Merkle append-only consistency proof.

## Implementation

Added `src/uiet/witness_checkpoint_integration.py`.

- Initial checkpoint: requires a valid STEP-065 witness quorum and valid checkpoint structure. There is no prior tree requiring a consistency proof.
- Successor checkpoint: requires a retained checkpoint view and matching retained STEP-042 tree head.
- Candidate checkpoint: signatures and declared diversity are revalidated.
- Consistency: `verify_consistency` from STEP-042 must validate the supplied old/new tree heads and complete-prefix proof.
- Predecessor: STEP-065's signed predecessor digest must match the retained checkpoint digest, and sequence must be the immediate successor.
- Failure: no client state advances on missing/invalid consistency, mismatched retained state, invalid quorum or predecessor mismatch.

Added seven integration tests for initial acceptance, valid append-only advancement, missing proof, tampered proof, wrong predecessor and mismatched retained view, and rejection of a genesis checkpoint that does not start at sequence one with no predecessor.

## Explicit limitations

STEP-042 v0.1 consistency proof transmits the full prior leaf-hash prefix and appended hashes. This is auditable but not bandwidth-efficient and is not an RFC 6962 compact consistency proof. The integration layer relies on the caller to persist `CheckpointView` and `TreeHead` together without rollback; it does not provide durable storage. Witness independence remains declared metadata and is not established by signatures. The verifier cannot detect withheld forks without receiving another view. No trusted timestamp is provided.

A valid result establishes only that the submitted cryptographic objects satisfy the implemented verification rules. It does not establish the truth or completeness of the underlying evidence, and it provides no experimental support for UIET's ontological proposition.

## Experimental status

No primary blinded assignments or trials were generated or executed. No merge to main or deployment occurred.
