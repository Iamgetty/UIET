# UIET STEP-045 — Peer revocation gossip and divergent-history reconciliation (v0.1)

## Research question

When clients exchange signed revocation histories and discover different valid branches, how can they identify their common history, preserve fork evidence, and avoid choosing a branch solely because it arrived first or has a larger sequence number?

## Implementation

`src/uiet/revocation_gossip.py` introduces immutable `RevocationHistory` and `PeerHistoryEnvelope` records, `validate_history`, `reconcile_histories`, and `exchange_peer_history`.

A received history is validated from its genesis sequence. Every statement must:

- use the same authority namespace;
- have the exact next sequence number;
- link to the previous statement digest;
- pass the configured unique-signer quorum through STEP-044 verification.

Two valid histories are compared by their statement digests. The result distinguishes identical histories, either history being a prefix of the other, and a confirmed fork. A fork report includes the common-prefix length, first conflicting sequence, and both conflicting digests. Both complete histories are retained in the result. The implementation does not select a winner, mutate the caller's local history, or treat a larger sequence number or arrival order as authority.

## Reconciliation semantics

A longer history that extends the other from the same digest chain is a valid extension under the supplied trust policy, not proof of greater legitimacy or truth. If two independently valid statements diverge after a common predecessor, the model preserves both branches and reports a fork. It does not merge their revocation contents, because doing so could conceal the fact that the signed histories conflict. It also does not attempt automatic social, legal, or governance arbitration.

## Tests

`tests/test_revocation_gossip.py` adds 16 tests for identical histories, either prefix direction, two valid competing branches, evidence preservation, refusal to prefer a higher sequence, invalid local/remote histories, sequence gaps, bad predecessors, different authority namespaces, peer exchange without mutation, quorum validation, tampered signatures, empty histories, and arrival-order invariance.

## Limitations

- This is a deterministic history-exchange and comparison model, not a live peer-to-peer network protocol.
- Peer discovery, authenticated transport, anti-eclipse protections, rate limiting, privacy, bandwidth controls, and persistent storage are not implemented.
- Signer trust and quorum configuration are inherited from STEP-044 and remain caller-supplied. HMAC remains shared-secret test authentication; signer independence and real-world authority legitimacy are not established.
- A fork can be reported, but the model cannot determine which branch reflects legitimate governance. Even a quorum-signed branch can be malicious or collusive.
- Clients that never exchange histories cannot discover divergence. A malicious peer may withhold a branch or provide only a prefix; the receiver cannot infer unseen history.
- Prefix consistency is verified only for the complete histories supplied. No compact proof or external trusted timestamp is provided.
- This work does not establish scientific truth, complete channel absence, independent information existence, or storage-independent existence.

## Decision and next step

STEP-045 establishes a bounded method for validating, comparing, and preserving divergent revocation histories without arbitrary winner selection. STEP-046 should examine multi-peer evidence collection and fork visibility: how clients can collect independently supplied histories, detect withheld or selectively disclosed branches, and maintain a durable evidence set while clearly representing what remains unknown. A robust implementation should also consider standard asymmetric signatures and compact authenticated history proofs.

No external peers or witnesses were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to `main` or deployment occurred.

**Branch:** `research/phase-1-core-model`
