# UIET STEP-044 — Witness key lifecycle, compromise, and decentralized revocation (v0.1)

## Research question

When a witness signing key is rotated, retired, revoked, or later discovered compromised, how can clients evaluate new and historical signatures while receiving revocation information from different peers and without depending on one central revocation server?

## Model

`src/uiet/witness_lifecycle.py` adds:

- Explicit key lifecycle states: `ACTIVE`, `RETIRED`, `REVOKED`, and `COMPROMISED`.
- Epoch-bound key transitions authenticated by both the old key and a new-key possession confirmation. Epochs advance exactly one; a non-active old key cannot authorize a transition.
- Revocation statements with history identity, monotonic sequence, predecessor digest, cumulative revoked/compromised key IDs, and declared compromise-time claims.
- Multi-signer quorum verification with signer deduplication.
- Client-retained revocation views detecting rollback, same-sequence forks, sequence gaps, and bad predecessor links. Rejected statements never advance the view.
- Historical signature assessment distinguishing current-record validity, claimed pre/post compromise ordering, unknown compromise time, invalid signature, and revoked key state.

## Historical-validity rule

A signature's claimed creation time is not proof of when it was created. If a key is later marked compromised and no compromise time can be established, the implementation returns `INDETERMINATE_COMPROMISE_TIME_UNKNOWN`. If declared timestamps can be compared, it returns `CLAIMED_PRE_COMPROMISE` or `CLAIMED_POST_COMPROMISE`; these labels deliberately do not imply independently trusted chronology.

A retired key may remain relevant to historical verification, while it must not authorize a new key transition. Revocation is treated more conservatively and causes historical assessment to return invalid key state. A future policy may need a richer distinction between future-use revocation and retrospective invalidation.

## Decentralized propagation model

There is no single network endpoint designated as the revocation authority. Clients can obtain the same signed, predecessor-linked sequence from multiple peers and independently verify signatures and chain continuity. Clients holding the same accepted predecessor can converge when they receive the same valid next statement. They detect conflicting statements at the same sequence and refuse rollback.

This is not a complete consensus or gossip transport protocol. It does not guarantee that isolated clients receive updates, resolve forks automatically, or determine which of two quorum-signed forks is legitimate. The `authority_id` is a namespace for a revocation history, not proof of legitimate authority. A quorum can still collude.

## Security and scientific limitations

- HMAC is a deterministic test authenticator. Every holder of a shared secret can produce signatures for that key ID; this is not asymmetric public-key authentication.
- Signer identities, quorum membership, and trust maps are caller-supplied. Independence and ownership are not established.
- Key-transition signatures prove possession under HMAC test assumptions, not real-world operator identity.
- Declared timestamps are untrusted claims. No trusted timestamp authority, secure clock, or consensus ordering is implemented.
- A revocation quorum does not prove when compromise began. Unknown compromise time remains indeterminate.
- Clients need durable, rollback-resistant retention of their accepted revocation view. In-memory state is not sufficient against a hostile administrator.
- Network gossip, peer discovery, authenticated transport, anti-eclipse measures, compact proofs, asymmetric signatures, and operational key custody are outside this step.
- This module does not establish scientific truth, complete channel absence, independent information existence, or storage-independent existence.

## Tests

`tests/test_witness_lifecycle.py` adds 16 tests covering dual-authenticated rotation, epoch mismatch, retired-key transition rejection, new-key confirmation, revocation quorum, predecessor-linked advancement, duplicate/tampered signer rejection, fork and rollback detection, missing predecessors, client convergence, unknown compromise time, declared pre/post compromise classifications, revoked-key rejection, retired-key historical verification, and bounded claims.

## Decision

STEP-044 establishes a testable protocol model for key lifecycle and revocation-history consistency. It does not solve trusted compromise-time determination or decentralized fork resolution. A subsequent step should examine peer-to-peer revocation gossip, fork evidence exchange, and recovery when clients have diverged histories, while preserving the distinction between cryptographic consistency and authority legitimacy.

No external witnesses or providers were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to `main` or deployment occurred.

**Branch:** `research/phase-1-core-model`
