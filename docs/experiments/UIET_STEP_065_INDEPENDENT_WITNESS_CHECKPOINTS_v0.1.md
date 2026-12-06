# UIET STEP-065 — Independent witness checkpoint receipts and split-view detection v0.1

## Research question

Can a client validate a checkpoint using distinct Ed25519 witness keys, enforce declared administrative/custody/infrastructure diversity, retain the last accepted checkpoint, and detect a rollback or conflicting view?

## Existing work and extension

STEP-042 already provides transparency tree heads, Merkle proofs, HMAC-based witness gossip and basic client-side rollback/fork detection. STEP-043 assesses declared witness diversity, while STEP-044 models witness key lifecycle and revocation. STEP-065 adds an Ed25519 receipt format and a small client checkpoint state machine. It does not claim that witness identities or declared domains are truly independent.

## Implemented

- Canonical signed payload binds log ID, tree size, Merkle root, monotonic checkpoint sequence and predecessor checkpoint digest.
- Each receipt binds a witness ID and key ID to an Ed25519 signature.
- Verifier rejects malformed keys/signatures, duplicate witness IDs, mismatched key IDs and revoked identities.
- Quorum requires distinct valid witnesses and declared administrative, key-custody and infrastructure domain counts.
- Compromised declared domains are excluded from the eligible quorum.
- Client observation detects repeated checkpoints, same-sequence conflicting digests, rollback, sequence gaps and wrong-log checkpoints. State is not advanced on these outcomes.
- Cryptographic signature validity is kept separate from declared organisational diversity.

## Limits

Control-domain labels are supplied governance metadata. Distinct labels, keys, organizations or infrastructure names do not prove distinct beneficial ownership, operators, legal control, supply chains or common-mode failure independence. External identity vetting and independent audits remain necessary. A single verifier cannot detect a branch it never receives. The predecessor digest is signed but the state machine does not independently establish Merkle append-only consistency; callers must separately verify STEP-042 consistency proofs when advancing tree size. Sequence numbers and claimed ordering are not trusted timestamps. The checkpoint layer does not prove evidence truth or UIET's ontological proposition.

## Tests

Added 19 tests for Ed25519 receipts, signature/key tampering, duplicate and revoked witnesses, compromised domains, diversity failures, payload binding, initial acceptance, repeat, fork, rollback, gap, wrong log and explicit non-claims.

## Experimental status

No primary assignments, blinded trials, real interventions or key reveals were generated or executed. No merge to main or deployment occurred.
