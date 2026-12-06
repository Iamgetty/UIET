# UIET STEP-042 — Witnessed transparency and client gossip v0.1

**Status:** Implemented on `research/phase-1-core-model`; full GitHub Actions suite passed (351 tests).

## Research question

Can multiple observers help clients detect a log operator presenting inconsistent histories, without requiring one observer to be the sole authority?

## Protocol model

Added `src/uiet/transparency_gossip.py` with these components:

- **Append-only Merkle log:** event digests become domain-separated leaf hashes; internal nodes use a separate domain prefix. The tree head commits to log ID, tree size, and root digest.
- **Inclusion proofs:** a client can verify that a particular event digest is committed by a supplied tree head without receiving every event.
- **Consistency proofs:** a client can check that a later tree extends an earlier tree without changing its committed prefix.
- **Witness signatures:** a configurable quorum of trusted witnesses signs the tree head. The implementation uses HMAC-SHA256 test authenticators and explicit witness IDs.
- **Client gossip state:** a client retains its last accepted tree head. It detects a smaller tree (rollback), a different root at the same size (fork), and refuses to advance to a larger tree unless a valid consistency proof links it to the retained head.
- **Fail-closed transitions:** invalid witness quorum or consistency proof leaves the client's prior view unchanged.

## Deliberate v0.1 proof-format trade-off

The consistency proof carries the complete prior leaf-hash prefix plus the appended leaf hashes. This is intentionally simple and auditable, but is **O(n)** in tree size and is not the compact RFC 6962 consistency-proof algorithm. It allows independent verification that the prior root is a prefix of the new root, but is not suitable as a production-scale proof format. Inclusion proofs are logarithmic for the implemented Merkle tree.

## Security and trust assumptions

- Witness IDs are labels supplied by the caller. Distinct IDs do not establish separate organizations, owners, administrators, cloud accounts, networks, or legal control.
- HMAC keys are shared secrets. Every holder can produce signatures for that witness ID; this prototype does not use asymmetric witness identities, hardware-backed custody, or public key transparency.
- The client must actually retain its last accepted tree head in a state the log operator cannot silently rewrite. The library models this as an immutable value object; it does not implement durable client storage, secure enclaves, or rollback-resistant local state.
- Gossip only detects split views when clients or witnesses exchange heads or when a client compares a new head against its own retained head. Isolated clients that never communicate cannot detect each other's divergent views.
- A witness quorum can collude, share infrastructure, or sign a malicious view. Quorum is a governance policy, not a proof of truth or independence.
- The log and witness state are conventional information-bearing representations. Merkle roots, signatures, proofs, and retained client heads all encode information.
- No trusted timestamp, external provider independence, complete channel inventory, scientific truth, or storage-independent information existence is established.

## Tests

Added `tests/test_transparency_gossip.py` with 19 tests covering inclusion proofs across non-power-of-two tree sizes, altered leaves and paths, consistency across every prefix size, tampered consistency proofs, log separation, witness quorum, duplicate-signature handling, invalid signatures, client initialization, consistent growth, repeated heads, rollback, same-size fork detection, missing/invalid consistency proofs, and bounded claims.

## Actual verification

GitHub Actions run [47640920366](https://github.com/Iamgetty/UIET/actions/runs/47640920366), job [146054878145](https://github.com/Iamgetty/UIET/actions/runs/47640920366), completed successfully. The job log explicitly reports **351 tests run; OK**.

## Interpretation

This step provides a concrete engineering model for detecting certain forms of log rewriting and split-view presentation, conditional on witness trust, key custody, proof correctness, client-state retention, and communication. It does not make the log storage-free. It instead makes the information-bearing dependencies more explicit: event digests, Merkle nodes, witness keys/signatures, proof material, and client-retained checkpoints.

## Decision and next step

STEP-043 should examine **witness independence and collusion resistance**: model operator/witness control domains explicitly, test quorum failure under shared ownership or compromised keys, and define a threat model for witness rotation and revocation. A later implementation should replace the linear consistency proof with a standard compact proof and use asymmetric signatures with independently governed keys.

No external witnesses or providers were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to `main` or deployment occurred.
