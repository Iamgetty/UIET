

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


## UIET-STEP-043 — Witness independence and collusion resistance

**Date:** 2026-12-06  
**Type:** Multi-dimensional witness governance, administrative/key/infrastructure diversity, compromised-domain exclusion, and collusion-resistance policy tests  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** Does a witness signature quorum represent independent observers, or can multiple witness identities be controlled by one administrator, key custodian, or infrastructure operator? How should the quorum react when one of those control domains is compromised?

**Implementation:** Added `src/uiet/witness_governance.py`. `WitnessTrustRecord` captures witness identity, declared administrative domain, key-custody domain, infrastructure domain, key fingerprint, and revocation state. `WitnessDiversityPolicy` defines a signature quorum and minimum distinct domains across the three control dimensions. `assess_witness_quorum` validates signatures, deduplicates witness identities, excludes revoked witnesses, collapses repeated key fingerprints for diversity counting, and excludes witnesses in caller-declared compromised domains before assessing quorum. It distinguishes insufficient signatures, insufficient diversity, compromised quorum, and acceptance under declared diversity metadata.

**Tests:** Added `tests/test_witness_governance.py` with 12 tests for independent declared domains, one-administrator concentration, repeated key fingerprints, shared infrastructure, compromised-domain removal, survival after one-domain compromise, revocation, tampered and duplicate signatures, invalid thresholds, bounded non-claims, and duplicate trust records. The initial CI run revealed an incorrect expected status in the compromised-domain scenario. Because the original valid signatures met quorum before compromised domains were removed, the correct outcome was `COMPROMISED_QUORUM`; the test expectation was corrected.

**Actual result:** GitHub Actions run [47641318104](https://github.com/Iamgetty/UIET/actions/runs/47641318104) completed successfully. The `unit-tests` job (ID `146056150580`) explicitly reported **363 tests run; OK**.

**Interpretation and limitations:** The implementation checks declared governance metadata; it does not authenticate legal ownership, beneficial control, cloud account ownership, network topology, key custody, or key-fingerprint provenance. A dishonest or stale inventory can still claim independence. HMAC remains shared-secret authentication. A compromised-domain list is supplied by the caller, not discovered automatically. Collusion outside declared domains, common supply-chain compromise, and correlated software vulnerabilities remain possible. The accepted status means only that supplied signatures and declared diversity thresholds pass. It does not establish actual cryptographic or organizational independence, scientific truth, trusted time, or storage-independent information existence.

**Decision and next step:** STEP-044 should model witness key rotation, compromise time, revocation propagation, and historical checkpoint validity. It should determine how clients can assess signatures created before a later key compromise and how revocation state can converge without a single central revocation authority. No external witnesses or providers were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/witness_governance.py`; `tests/test_witness_governance.py`; `docs/foundations/UIET_WITNESS_INDEPENDENCE_COLLUSION_v0.1.md`  
**Implementation commit:** `1f338d4a237a8eac0bcae622a9c75325b884ad15`  
**Key-diversity refinement commit:** `18f7f945af9bc69cfb9d96dba4818c05a945d39e`  
**Test commit:** `27052cc28c9f50da2b9ff3475aa2cdf756ceb514`  
**Test correction commit:** `8f1ebfa835fd522a95f4ad403117a85c188aa8e4`  
**Documentation commit:** `0384b0aa8e6ef00f999086201dde17540b65b712`  
**CI run:** [47641318104](https://github.com/Iamgetty/UIET/actions/runs/47641318104)  
**Branch:** `research/phase-1-core-model`
