

## UIET-STEP-042 — Witnessed transparency and client gossip

**Date:** 2026-12-06  
**Type:** Merkle transparency log, inclusion proofs, append-only consistency proofs, witness quorum, client-retained checkpoints, rollback and split-view detection  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** Can multiple observers help clients detect a log operator presenting inconsistent histories, without requiring one observer to be the sole authority?

**Implementation:** Added `src/uiet/transparency_gossip.py`. Event digests are committed as domain-separated Merkle leaves. Tree heads bind a log ID, tree size, and Merkle root. Inclusion proofs let a verifier check a leaf against a tree head. Witness authenticators sign tree heads, and the client requires a configurable quorum of trusted witness signatures. A client retains its last accepted tree head and will not advance without a valid consistency proof. It detects a smaller tree as rollback and a different root at the same tree size as a fork. Invalid witness quorum or invalid consistency proof leaves the prior client view unchanged.

**Proof-format limitation:** The v0.1 consistency proof contains the full prior leaf-hash prefix and appended suffix, making it O(n) in tree size. It is intentionally simple and auditable, not a compact RFC 6962 consistency proof. Inclusion proofs are logarithmic for the implemented Merkle tree. A compact standard proof is required before production use.

**Tests:** Added `tests/test_transparency_gossip.py` with 19 tests covering inclusion proofs across non-power-of-two tree sizes, altered leaves and paths, consistency across every prefix size, tampered proofs, log separation, witness quorum, duplicate-signature handling, invalid signatures, client initialization, consistent growth, repeated heads, rollback, same-size fork detection, missing/invalid consistency proofs, and bounded claims.

**Actual result:** GitHub Actions run [47640920366](https://github.com/Iamgetty/UIET/actions/runs/47640920366) completed successfully. The `unit-tests` job (ID `146054878145`) explicitly reported **351 tests run; OK**.

**Interpretation and limitations:** This is a concrete engineering model for detecting certain log rewrites and split-view presentations under assumptions about witness trust, key custody, proof correctness, client-state retention, and communication. HMAC witnesses are shared-secret identities, not independently authenticated public identities. Witness IDs do not prove separate organizations or control domains. Isolated clients that never exchange heads cannot detect each other's divergent views. A colluding witness quorum can endorse a malicious view. The client must retain its prior head in state the log operator cannot silently roll back. The log, hashes, signatures, proofs, and retained client heads are conventional information-bearing representations. No trusted timestamp, provider independence, scientific truth, exhaustive channel absence, or storage-independent information existence is established.

**Decision and next step:** STEP-043 should examine witness independence and collusion resistance: model operator/witness control domains explicitly, test quorum failure under shared ownership or compromised keys, and define witness rotation and revocation threats. A later implementation should replace the linear consistency proof with a compact standard proof and use asymmetric signatures with independently governed keys. No external witnesses or providers were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/transparency_gossip.py`; `tests/test_transparency_gossip.py`; `docs/foundations/UIET_WITNESSED_TRANSPARENCY_GOSSIP_v0.1.md`  
**Implementation commit:** `95ca40e5acd0480da644a6e50f88857621d8b388`  
**Test commit:** `e74ebe9c986195e3a69deaef894f2c88713736b9`  
**Documentation commit:** `f100740771b74f24c2eb7b6f37079ff66157b4f7`  
**CI run:** [47640920366](https://github.com/Iamgetty/UIET/actions/runs/47640920366)  
**Branch:** `research/phase-1-core-model`
