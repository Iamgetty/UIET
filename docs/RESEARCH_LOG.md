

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


## UIET-STEP-044 — Witness key lifecycle, compromise, and decentralized revocation

**Date:** 2026-12-06  
**Type:** Key epochs and rotation, dual-key transition authentication, revocation quorum, predecessor-linked revocation history, client fork/rollback detection, and bounded historical-signature assessment  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** After a witness key is rotated or later discovered compromised, how can clients evaluate historical signatures and converge on revocation state when peers may provide different histories, without relying on one central revocation server?

**Implementation:** Added `src/uiet/witness_lifecycle.py`. Key records have explicit ACTIVE, RETIRED, REVOKED, and COMPROMISED lifecycle states. Epoch-bound transitions require signatures from the old key and confirmation by the new key, and reject incorrect epochs or non-active old keys. Revocation statements carry a history identifier, sequence, predecessor digest, revoked/compromised key IDs, and declared compromise-time claims. `observe_revocation` validates a configurable unique-signer quorum and enforces contiguous predecessor-linked history. It detects same-sequence forks, rollback, gaps, and bad predecessor links without advancing the client's prior view. `assess_historical_signature` returns an indeterminate result when compromise time is unknown; when declared times can be compared, it labels the result CLAIMED_PRE_COMPROMISE or CLAIMED_POST_COMPROMISE rather than asserting trusted chronology. Retired keys can remain relevant to historical checks, while revoked keys are rejected by the current policy.

**Tests:** Added `tests/test_witness_lifecycle.py` with 16 tests covering dual-authenticated rotation, epoch mismatch, retired-key transition rejection, new-key confirmation, revocation quorum, predecessor-linked advancement, duplicate/tampered signer rejection, fork and rollback detection, missing predecessors, client convergence, unknown compromise time, declared pre/post compromise classifications, revoked-key rejection, retired-key historical verification, and bounded claims.

**Actual result:** GitHub Actions run [47642282257](https://github.com/Iamgetty/UIET/actions/runs/47642282257) completed successfully. The `unit-tests` job (ID `146059157654`) explicitly reported **380 tests run; OK**. The subsequent documentation commit also passed CI in run [47642313727](https://github.com/Iamgetty/UIET/actions/runs/47642313727).

**Interpretation and limitations:** HMAC is a shared-secret test authenticator, not asymmetric public-key identity. The signer trust map and quorum are caller-supplied; actual independence and authority legitimacy are not proven. Declared compromise times are not trusted timestamps. A quorum-signed fork can still arise through collusion, and this step does not provide automatic fork resolution or guarantee updates reach isolated clients. Clients need durable, rollback-resistant retention of accepted revocation state. Network gossip, peer discovery, anti-eclipse protections, asymmetric signatures, operational key custody, and trusted timestamping remain unimplemented. This work does not establish scientific truth or storage-independent information existence.

**Decision and next step:** STEP-045 should investigate peer-to-peer revocation gossip and divergent-history reconciliation: how clients exchange signed fork evidence, identify common predecessors, preserve conflicting branches, and avoid selecting a branch merely because it arrived first or has a larger sequence number. No external witnesses or providers were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/witness_lifecycle.py`; `tests/test_witness_lifecycle.py`; `docs/foundations/UIET_WITNESS_KEY_LIFECYCLE_REVOCATION_v0.1.md`  
**Implementation commit:** `12a6bb00db8c60f13bf172e84e83fc9b745de15e`  
**Test commit:** `a8cab6ae38487c4c5f3cdf1235f24356f7e7464d`  
**Documentation commit:** `b20140488d52ac51578b40998bf77f78c8bf4cd8`  
**CI run:** [47642282257](https://github.com/Iamgetty/UIET/actions/runs/47642282257)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-045 — Peer revocation gossip and divergent-history reconciliation

**Date:** 2026-12-06  
**Type:** Complete-history validation, peer history exchange, common-prefix comparison, signed fork evidence preservation, and order-independent conflict classification  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** When clients exchange signed revocation histories and discover different valid branches, how can they identify their common history, preserve fork evidence, and avoid choosing a branch solely because it arrived first or has a larger sequence number?

**Implementation:** Added `src/uiet/revocation_gossip.py`. `validate_history` verifies a supplied history from its initial sequence using STEP-044's signature-quorum and predecessor-chain checks. `reconcile_histories` compares two valid histories by their statement digests and classifies identical histories, either prefix direction, confirmed forks, invalid histories, and different authority namespaces. A fork result includes the common-prefix length, first conflicting sequence, and both branch digests, while retaining both original histories. `exchange_peer_history` models receiving and comparing a peer envelope without mutating local history. It never selects a winner based on arrival order or highest sequence number.

**Tests:** Added `tests/test_revocation_gossip.py` with 16 tests. The first test run exposed a fixture error: histories of different lengths were accidentally generated with different first statements, so they were not true prefix examples. The fixture was corrected to generate a shared deterministic prefix. The corrected full suite passed.

**Actual result:** GitHub Actions run [47643254481](https://github.com/Iamgetty/UIET/actions/runs/47643254481) completed successfully. The `unit-tests` job (ID `146062233703`) explicitly reported **396 tests run; OK**. The documentation commit also passed CI in run [47643274751](https://github.com/Iamgetty/UIET/actions/runs/47643274751).

**Interpretation and limitations:** This is a deterministic history-comparison model, not a live network gossip protocol. Peer discovery, authenticated transport, anti-eclipse controls, durable storage, and selective-disclosure detection are not implemented. Signer trust and quorum remain caller-supplied, and HMAC remains shared-secret test authentication. Two quorum-valid branches can still conflict; the implementation preserves evidence but cannot determine which branch has legitimate authority. A peer can withhold a branch or show only a prefix; clients cannot infer unseen histories. No trusted timestamp, scientific truth, or storage-independent information existence is established.

**Decision and next step:** STEP-046 should examine multi-peer evidence collection and fork visibility: how clients collect independently supplied histories, detect withheld or selectively disclosed branches, and maintain a durable evidence set while explicitly representing unknowns. No external peers or witnesses were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/revocation_gossip.py`; `tests/test_revocation_gossip.py`; `docs/foundations/UIET_PEER_REVOCATION_GOSSIP_RECONCILIATION_v0.1.md`  
**Implementation commit:** `185f98630a6d68125f13c462eefa3de160768033`  
**Test commit:** `7a8cb7ff40ea49ca02024210d8ff080450bf9cb7`  
**Test-fixture correction commit:** `89910c749c4657601276ebc61ee11c2799ab57b2`  
**Documentation commit:** `0a055e88ffa2fc482ae98291e21155f8a8f0b691`  
**CI run:** [47643254481](https://github.com/Iamgetty/UIET/actions/runs/47643254481)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-046 — Multi-peer evidence collection and fork visibility

**Date:** 2026-12-06  
**Type:** Multi-peer history observation, evidence-preserving branch grouping, peer inconsistency visibility, append-only observation chain, and explicit unknown-state reporting  
**Status:** Implemented on research branch; full GitHub Actions suite passed.

**Research question:** How can a client collect histories from multiple peers, group observations, preserve conflicting valid branches, and accurately represent what it has not observed?

**Implementation:** Added src/uiet/multi_peer_evidence.py. Peer observations retain the peer identifier, complete history envelope, peer-declared timestamp, locally declared observation timestamp, and optional declared administrative domain. Both timestamps remain claims, not trusted chronology. The append operation validates complete histories using STEP-045, retains invalid observations with an explicit status, creates a deterministic observation ID, and appends an event to a predecessor-linked evidence chain. Exact duplicate observations are idempotent. The history evidence digest binds statement digests and carried signatures. Assessment groups valid histories by authority and digest, exposes multiple branches without selecting a winner, and marks peers that report multiple valid branches as inconsistent. Expected peers without observations are reported as unknown; non-response is not classified as withholding.

**Tests:** Added tests/test_multi_peer_evidence.py with 15 tests covering shared branch grouping, valid forks, invalid histories, unknown peers, same-peer conflicting reports, duplicate idempotence, tampered events, reordered events, externally anchored truncation detection, declared source diversity, timestamp distinction, observation counts, envelope validation, registry verification, and empty-registry behavior.

**Interpretation and limitations:** This is a deterministic local evidence model, not live peer-to-peer gossip. Peer discovery, authenticated transport, anti-eclipse controls, real peer independence, durable external storage, rollback-resistant client state, trusted timestamps, and cryptographic proof of source identity are not implemented. Declared administrative domains do not prove separate ownership or control. Absence cannot distinguish withholding from offline status, lack of query, or lack of discovery. No majority winner is selected. The evidence log and its hashes, signatures, timestamps, and histories remain conventional information-bearing representations. No scientific truth, exhaustive channel absence, or storage-independent information existence is established.

**Decision and next step:** STEP-047 should investigate authenticated peer identity and transport-bound observation provenance while preserving the distinction between cryptographic key possession and real-world organizational independence. No external peers or witnesses were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** src/uiet/multi_peer_evidence.py; tests/test_multi_peer_evidence.py; docs/foundations/UIET_MULTI_PEER_EVIDENCE_FORK_VISIBILITY_v0.1.md  
**Branch:** research/phase-1-core-model


## UIET-STEP-047 — Authenticated peer identity and transport-bound provenance

**Date:** 2026-12-06  
**Type:** Challenge-response peer attestation, history-digest binding, transport-channel context binding, and replay detection  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** How can a client verify that a peer presenting a history can demonstrate possession of the key associated with its configured peer credential, and that the attestation is bound to a fresh challenge, the exact history, and the communication-channel context?

**Implementation:** Added `src/uiet/peer_authentication.py`. A client challenge binds requester ID, responder ID, a caller-supplied nonce of at least 32 bytes, and a channel-binding digest supplied by a transport adapter. A peer attestation binds the challenge, peer ID, key ID, channel-binding digest, and exact history evidence digest. Verification checks credential/key mapping, responder identity, challenge and nonce, channel-binding value, history digest, HMAC signature, and replay state. A successfully verified challenge ID is consumed in an immutable replay guard.

**Tests:** Added `tests/test_peer_authentication.py` with 16 tests covering valid challenge-bound attestation, replay rejection, channel-binding mismatch and tampering, wrong responder, nonce/requester mismatch, altered history, signature tampering, unknown credential, peer/envelope binding, nonce and digest validation, bounded identity claims, and key-ID mismatch.



**Regression refinement:** Review found that the initial credential-to-key guard used an unnecessarily permissive compound condition. It was tightened to require exact equality between the credential key ID and signing key ID. A regression test confirms that a peer ID equal to a key ID cannot bypass that binding.

**Actual result:** GitHub Actions run [47644396736](https://github.com/Iamgetty/UIET/actions/runs/47644396736), job `146065866755`, explicitly reported **427 tests run; OK**.

**Interpretation and limitations:** HMAC proves possession of a shared secret under the supplied key map; every secret holder can impersonate the same key. It is not asymmetric public-key identity or proof of a unique device, legal person, or organization. The channel-binding digest is caller-supplied; no TLS exporter or authenticated transport adapter is implemented. Replay protection depends on safe retention of the replay guard. No nonce expiry clock, trusted timestamp, key provisioning/revocation integration, Sybil resistance, peer discovery, or anti-eclipse protection is implemented. Declared administrative domains do not prove independence. No scientific truth, exhaustive channel absence, or storage-independent information existence is established.

**Decision and next step:** STEP-048 should design an asymmetric-signature credential profile and key lifecycle integration, with explicit trust-root provisioning, rotation, revocation, and algorithm agility. Actual network transport should remain a separate adapter and must bind to a verified channel exporter rather than a caller-asserted digest. No external peers were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/peer_authentication.py`; `tests/test_peer_authentication.py`; `docs/foundations/UIET_PEER_AUTHENTICATION_TRANSPORT_PROVENANCE_v0.1.md`  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-048 — Asymmetric peer identity and key lifecycle

**Date:** 2026-12-06  
**Type:** Ed25519 public-key credentials, trust-root provisioning, peer message signatures, dual-key rotation, epoch enforcement, and key revocation  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can UIET authenticate peer protocol messages using public-key signatures while preserving peer continuity across cryptographic key changes, without allowing verifiers to impersonate signers?

**Implementation:** Added `src/uiet/asymmetric_identity.py` using Ed25519 from the Python cryptography package. An explicitly provisioned issuer trust root verifies issuer-signed peer credentials binding peer ID, key ID, public key, epoch, and issuer ID. Registered public keys verify protocol-message signatures. Rotation advances the peer epoch and requires old-key authorization, new-key possession confirmation, and issuer authorization over one transition payload. Stale epochs and revoked keys are rejected. Rotation additionally checks that the issuer private key matches the provisioned root and that the successor key ID is unused. The project declares `cryptography>=42`, and CI installs the package before running tests.

**Tests:** Added `tests/test_asymmetric_identity.py` with 17 tests for trust-root provisioning, issuer signatures, credential and message tampering, malformed public keys, epoch policy, signature verification, revocation, dual-key rotation, stale credential rejection, root replacement protection, issuer-key mismatch, and duplicate successor key IDs.

**Interpretation and limitations:** Ed25519 signatures establish possession of the private key corresponding to the configured public key for the signed payload; they do not prove legal identity, device uniqueness, organizational independence, or honest behavior. Trust-root provisioning is out-of-band. The trust store is in-memory and not rollback-resistant. Root rotation/recovery, secure enrollment, hardware-backed keys, TLS transport binding, revocation gossip integration, and algorithm negotiation are not implemented. No scientific truth, exhaustive channel absence, or storage-independent information existence is established.

**Decision and next step:** STEP-049 should integrate asymmetric credentials with multi-peer observation evidence and revocation history, and model trust-root rotation/recovery plus revocation convergence. No external peers or witnesses were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/asymmetric_identity.py`; `tests/test_asymmetric_identity.py`; `docs/foundations/UIET_ASYMMETRIC_PEER_IDENTITY_KEY_LIFECYCLE_v0.1.md`; `pyproject.toml`; `.github/workflows/tests.yml`  
**Branch:** `research/phase-1-core-model`


### STEP-049 verification addendum

**Final verified result:** GitHub Actions run [47645340280](https://github.com/Iamgetty/UIET/actions/runs/47645340280), job `146068870188`, completed successfully. The job log explicitly reported **458 tests run; OK**. This includes 14 STEP-049 tests. A failing intermediate run exposed and corrected a continuity flaw: an unobserved epoch-2 key could initially be accepted without predecessor evidence, and an unverified transition absence was not consistently classified as an identity conflict. Final behavior requires epoch 1 for first observation and a cryptographically valid STEP-048 rotation statement to bridge a previously observed key to its successor.

**Final implementation commit:** `0187cd34bcbedd624f602c9b533f6aa0d6d744ac`  
**Final test commit:** `63df63f55b86ec7d37ee85dfc77e9849cacfbcf0`  
**Final CI run:** [47645340280](https://github.com/Iamgetty/UIET/actions/runs/47645340280)


## UIET-STEP-050 — Trust-root continuity, rotation, and recovery

**Date:** 2026-12-06  
**Type:** Threshold-authorized Ed25519 trust-root rotation, emergency recovery authorization, epoch/predecessor enforcement, full-history validation, and fork-preserving reconciliation  
**Status:** Implemented and CI-verified on research branch.

**Research question:** When the authority that provisions peer identities changes its cryptographic roots, how can clients preserve authority continuity, recover from active-root compromise, and identify conflicting authority histories without silently selecting a replacement?

**Implementation:** Added `src/uiet/trust_root_lifecycle.py`. An out-of-band genesis policy provisions an authority namespace, an active root-key set and threshold, and a distinct recovery-key set and threshold. Normal rotation requires the configured threshold of current root signatures. Emergency recovery requires the configured recovery threshold and does not require signatures from the old active roots. Both paths bind the authority ID, sequence, predecessor digest, old/new epochs, successor root set and threshold, and successor recovery set and threshold. Every accepted transition advances exactly one epoch and is appended to the same history. The module replays complete histories from genesis and reconciles identical, prefix, forked, invalid, different-authority, and different-genesis histories. It never selects a fork winner based on arrival order or the larger epoch.

**Tests:** Added `tests/test_trust_root_lifecycle.py` with 19 tests covering normal root quorum, emergency recovery quorum, wrong signer sets, insufficient quorum, transition tampering, epoch and predecessor binding, duplicate signer handling, root/recovery key separation, history validation, and preservation of valid divergent histories.

**Regression findings:** Initial CI identified that Ed25519 signature hex was incorrectly checked against the 32-byte public-key length rather than the 64-byte signature length. After correcting that check, the fork test showed that its two candidate branches had identical signed transition payloads and therefore represented the same semantic transition. The fixture was corrected to produce genuinely different successor policies. Final CI passed.

**Actual result:** GitHub Actions run [47645727185](https://github.com/Iamgetty/UIET/actions/runs/47645727185), job `146070092846`, completed successfully. The job log explicitly reported **478 tests run; OK**.

**Interpretation and limitations:** Threshold signatures establish authorization under the configured key policy, not signer independence, authority legitimacy, legal identity, or honest behavior. Recovery security depends on the original out-of-band recovery-key provisioning and custody; compromise of both active and recovery thresholds is not solved. The genesis policy remains out-of-band. The history is in-memory and not rollback-resistant; there is no external transparency anchor, trusted timestamp, network propagation, automatic fork resolution, or hardware-backed key custody. STEP-050 does not automatically mutate STEP-048's TrustStore; credential revalidation and propagation integration remain future work. No scientific truth, exhaustive channel absence, or storage-independent information existence is established.

**Decision and next step:** STEP-051 should integrate verified trust-root histories with STEP-048 credential issuance and STEP-049 authenticated peer evidence, define credential invalidation/revalidation across root changes, and model how clients exchange and retain competing trust histories. No external peers or recovery guardians were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/trust_root_lifecycle.py`; `tests/test_trust_root_lifecycle.py`; `docs/foundations/UIET_TRUST_ROOT_CONTINUITY_RECOVERY_v0.1.md`  
**Implementation commit:** `5d71e58aa5a19fb6c3f009c941aafc031ff2d7b5`  
**Final signature-validation fix:** `47dc2ed9364a1bdd4f85d0139f49e2db63581bc8`  
**Final fork-test correction:** `360c7ee98a9878b051d5d513fab0e967ca040902`  
**CI run:** [47645727185](https://github.com/Iamgetty/UIET/actions/runs/47645727185)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-051 — Governed authority, credential, and peer-evidence integration

**Date:** 2026-12-06  
**Type:** Trust-root-epoch-bound peer credentials and authenticated peer-evidence gate  
**Status:** Implemented and CI-verified on research branch.

**Research question:** How can the system verify a peer credential against the exact authority root that issued it, preserve historical validity after root rotation, and require validated authority history before accepting authenticated peer evidence?

**Implementation:** Added `src/uiet/trust_root_integration.py`. `RootBoundCredential` binds a STEP-048 issued peer credential to a trust-root epoch and root-key ID. Issuance requires a valid complete STEP-050 root history and a private key matching an active root member. Verification replays the complete root history and checks the credential signature against the specific root policy active at its recorded epoch. Results distinguish `TRUSTED_CURRENT_ROOT` from `TRUSTED_HISTORICAL_ROOT`; a rotation does not rewrite old credential provenance. `append_root_verified_observation` checks root history, credential signature, peer/key/epoch binding, optional peer-key revocation, and known competing histories before passing the observation to STEP-049's authenticated evidence verifier. Valid forks, invalid histories, different authorities, and different genesis policies block acceptance. Consistent prefix histories do not automatically count as forks.

**Tests:** Added `tests/test_trust_root_integration.py` with 21 tests covering active-root issuance, wrong root signer, credential tampering, unknown root epoch/key, wrong authority, historical verification after rotation, issuance under a new root epoch, invalid histories, peer identity/key binding, revocation, fork blocking, prefix reconciliation, peer signature failure, and bounded identity claims.

**Actual result:** GitHub Actions run [47646527143](https://github.com/Iamgetty/UIET/actions/runs/47646527143), job `146073161659`, completed successfully. The job log explicitly reported **499 tests run; OK**. A final hardening change binds root epoch and root-key ID into the Ed25519 signature over the credential digest. The first CI run after this change exposed a missing canonical-serialization helper; it was added, and the full suite then passed.

**Interpretation and limitations:** A valid historical credential proves its issuer signature against a root key that belonged to the validated policy at the recorded epoch. It does not imply that key is currently active. The supplied root history and out-of-band genesis remain trust inputs. This stage does not automatically revoke/reissue old peer credentials after root rotation. STEP-048 peer-key rotation statements do not bind the exact trust-root epoch/key member that authorized them, so coordinated peer-key rotation across root epochs remains future work. No durable rollback-resistant trust store, external root-history gossip, transparency anchoring, trusted time, hardware key custody, legal identity, organizational independence, scientific truth, exhaustive channel absence, or storage-independent information existence is established.

**Decision and next step:** STEP-052 should integrate peer-key rotation and revocation with root-history epochs, explicitly bind the authorizing root member and epoch into peer-key transition statements, and define how historical credentials are retired or reauthorized without losing provenance. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/trust_root_integration.py`; `tests/test_trust_root_integration.py`; `docs/foundations/UIET_GOVERNED_AUTHORITY_IDENTITY_INTEGRATION_v0.1.md`  
**Initial implementation:** `5cb0142ff7689dd530e66b06136ecce1ea196f33`  
**Final provenance-binding implementation:** `7d68a15067123a23645e26e9f9071921f9fd862d`  
**Tests:** `a8bad7f62e288a6fc7296373ce084edff33163f5`  
**Documentation:** `2c9baddbde6c270fee5368f1a360a13693de16c1`  
**Initial CI run:** [47646527143](https://github.com/Iamgetty/UIET/actions/runs/47646527143)  
**Final CI run:** [47646688447](https://github.com/Iamgetty/UIET/actions/runs/47646688447)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-052 — Continuous identity across changing authorities

**Date:** 2026-12-06  
**Type:** Explicit identity transition statements; authority-root epoch binding; dual-key continuity; authority succession; separate information-lineage evidence  
**Status:** Implemented and full-suite CI-verified on research branch.

**Research question:** What evidence distinguishes an authenticated transition from actual identity continuity and from continuity of the information associated with an identity when keys, authorities, and representations change?

**Implementation:** Added `src/uiet/identity_continuity.py`. The model separates three dimensions: cryptographic continuity, identity continuity, and information lineage. Transition kinds cover key rotation, authority succession, identity reaffirmation, and information transformation. Each signed transition binds an identity ID, event sequence and predecessor digest, exact authority ID/root epoch/root key ID, predecessor and successor peer/key/epoch/public-key coordinates, and optional information predecessor/successor digests plus a declared transformation. The predecessor key signs, the successor key confirms possession, and the authority root signs the same canonical payload. Authority succession additionally requires a separate signature from a root member in the successor authority's validated history. The registry independently verifies transitions before append and enforces sequence and predecessor linkage.

**Tests:** Added `tests/test_identity_continuity.py` with 13 tests covering three-signature verification, wrong authority root, predecessor and successor signature tampering, root epoch binding, peer/key-epoch constraints, separate information-lineage reporting, incomplete transformation evidence, sequence/predecessor enforcement, resistance to caller-supplied verification flags, and credential/private-key matching.

**Interpretation and limitations:** Cryptographic continuity authenticates a statement under configured keys; it does not prove metaphysical identity, legal identity, unique devices, organizational independence, or signer honesty. The identity ID remains an explicit protocol assertion, not a discovered invariant. Information digests bind exact byte sequences, not semantic equivalence or truth. A declared transformation is not proof that meaning was preserved. Authority succession requires both old- and successor-authority signatures, but the model does not adjudicate contested authority forks or automatically synchronize STEP-048/STEP-051 credential stores. No durable rollback-resistant registry, external transparency anchoring, trusted time, network gossip, exhaustive channel absence, scientific truth, or storage-independent information existence is established.

**Decision and next step:** STEP-053 should test whether identity continuity can be represented without treating a stable identity label as the decisive criterion. Compare explicit authorized transitions, independent relational evidence, and ambiguous/forked histories; require any proposed invariant to make a discriminating prediction beyond this cryptographic transition ledger. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/identity_continuity.py`; `tests/test_identity_continuity.py`; `docs/foundations/UIET_CONTINUOUS_IDENTITY_CHANGING_AUTHORITIES_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### STEP-052 verification addendum

**Final verified result:** GitHub Actions run [47647537643](https://github.com/Iamgetty/UIET/actions/runs/47647537643), job `146075818712`, completed successfully. The job log explicitly reported **513 tests run; OK**, including all 13 STEP-052 tests.

**Regression corrections:** CI caught an invalid source-line escape, use of `__dict__` on a slotted dataclass, and a test that attempted to construct an intentionally incomplete information-transformation statement despite the constructor's required digest invariant. The source now uses dataclass replacement, the source syntax is corrected, and the test asserts that incomplete transformation evidence is rejected at issuance. A dual-authority succession test was added.

**Final implementation commit:** `a12110772077e6c8459ca85d37f6cba1b6617e09`  
**Final test commit:** `623dce6828b3b52f96a25a605cb159ef0b22bd84`  
**CI run:** [47647537643](https://github.com/Iamgetty/UIET/actions/runs/47647537643)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-053 — Identity continuity without a stable identity label

**Date:** 2026-12-06  
**Type:** Label-independent evidence graph; ambiguous successor and merge handling; explicit indeterminacy  
**Status:** Implemented; CI verification pending.

**Research question:** Can identity continuity be assessed when a label changes, is reused, or disappears, without substituting a hidden permanent identifier for the label?

**Implementation:** Added `src/uiet/identity_graph.py`. The model distinguishes local observation-stage handles from identity labels. Labels are descriptive only and do not contribute positive continuity evidence. Four evidence families can support a candidate link: direct causal connection, mutual recognition, shared relation, and authorized attestation. A supported edge requires at least two distinct positive families across at least two declared independence domains. These domains are assertions, not verified organizational or causal independence. Contradictions mark an edge contested. Multiple supported successors are reported as ambiguous; multiple supported predecessors converging on one successor are reported as merge ambiguity. No winner is selected by label, score, or arrival order. Missing evidence remains indeterminate.

**Tests:** Added `tests/test_identity_graph.py` with 13 tests covering label change/loss, label reuse, evidence-family and domain thresholds, contradiction, multiple successors, merge ambiguity, no candidate, duplicate evidence IDs, unknown stage references, and threshold validation.

**Interpretation and limitations:** This is an evidence-accounting model, not a discovered invariant of identity. Local stage handles remain necessary to address observations within the bounded graph. The model cannot verify that declared evidence domains are independent, that witnesses are honest, or that causal/relational evidence does not itself carry the identity information. It does not establish metaphysical or real-world referent continuity, total-erasure recovery, scientific truth, exhaustive channel absence, or storage-independent information existence.

**Decision and next step:** STEP-054 should examine information continuity when the representation itself changes or disappears, separating semantic preservation from byte-level lineage and from a decoder or relational key that may retain the information. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/identity_graph.py`; `tests/test_identity_graph.py`; `docs/foundations/UIET_IDENTITY_CONTINUITY_WITHOUT_STABLE_LABEL_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### STEP-053 verification addendum

**Final verified result:** GitHub Actions run [47648686669](https://github.com/Iamgetty/UIET/actions/runs/47648686669), job `146079500074`, completed successfully. The job log explicitly reported **526 tests run; OK**, including the 13 STEP-053 tests.

**Implementation commit:** `189de09cf33dba3ab0ab4b7ae9e077e4f7dc96f7`  
**Test commit:** `2e9e9abba903740fbddbe621b36d8b9c3b0e6367`  
**Documentation commit:** `22f1f9379014338cb89f5216401cacaff1b1ab8b`  
**CI run:** [47648686669](https://github.com/Iamgetty/UIET/actions/runs/47648686669)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-054 — Information continuity without stable representation

**Date:** 2026-12-06  
**Type:** Representation-continuity classification; explicit dependency accounting  
**Status:** Implemented; CI verification pending.

**Research question:** Can information remain continuous when its binary representation changes or disappears, and how can this be distinguished from byte preservation, reversible encoding, semantic agreement, or unsupported assertion?

**Implementation:** Added `src/uiet/representation_continuity.py`. The evaluator separates byte identity, reversible representational lineage, semantic correspondence, unsupported assertion, indeterminacy, and contradiction. Reversible lineage requires changed representation digests, a named mechanism, a claimed verified inverse, and a non-empty dependency inventory. Dependencies are surfaced explicitly. Semantic correspondence requires a named criterion and a passing validation, but does not establish exact byte recovery. Contradiction overrides positive claims.

**Tests:** Added `tests/test_representation_continuity.py` with 15 tests covering digest identity, reversible lineage, semantic-only evidence, unsupported assertion, indeterminacy, missing mechanisms/dependencies, failed validation, contradiction, endpoint binding, digest validation, and dependency normalization.

**Interpretation and limitations:** The evaluator classifies supplied evidence; it does not execute or independently verify an inverse. Dependency and evidence-domain declarations are not externally authenticated or proven exhaustive. Semantic continuity remains conditional on the selected criterion. Successful decoding or semantic agreement does not establish existence without representation, and total-erasure recovery remains unproven. No primary blinded trial was run.

**Decision and next step:** STEP-055 should examine whether relational persistence can preserve distinguishability without being an equivalent information-bearing representation. The relation itself must be audited for encoded information, hidden records, keys, causal traces, and decoder state.

**Related files:** `src/uiet/representation_continuity.py`; `tests/test_representation_continuity.py`; `docs/foundations/UIET_INFORMATION_CONTINUITY_WITHOUT_STABLE_REPRESENTATION_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### STEP-054 verification addendum

**Final verified result:** GitHub Actions run [47648961778](https://github.com/Iamgetty/UIET/actions/runs/47648961778), job `146080354461`, completed successfully. The job log explicitly reported **541 tests run; OK**, including the 15 STEP-054 tests.

**Implementation commit:** `a8c782de42552876b2bf25e4adeba94b79e9a488`  
**Test commit:** `577c2212e1ac19c7da2b213fe732a4f094e9439f`  
**Documentation commit:** `6016eaefc438fa149baecacfbc650b2a8085cb13`  
**CI run:** [47648961778](https://github.com/Iamgetty/UIET/actions/runs/47648961778)  
**Branch:** `research/phase-1-core-model`



## UIET-STEP-055 — Relational persistence without conventional records

**Date:** 2026-12-06  
**Type:** Relationship/payload separation; addressability versus exact recovery; dependency audit  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can a relationship preserve distinguishability and continuity without itself becoming another information-bearing representation, database record, key, resolver, or equivalent dependency?

**Implementation:** Added `src/uiet/relational_persistence.py`. The model separates relationship existence, target addressability, exact payload recovery, and whether the relation itself carries payload. A link-only relation may address an already identified target but cannot reconstruct its contents. A relation carrying payload bytes is explicitly classified as information-bearing. Recovery claims must name a mechanism, declare a complete dependency inventory, mark exact recovery verified, and provide every declared dependency as available. Resolver, key, other dependency, missing-dependency, ambiguous-target, unverified-claim, indeterminate, and contradiction outcomes are distinguished. The evaluator does not independently execute or authenticate the claimed recovery mechanism.

**Tests:** Added `tests/test_relational_persistence.py` with 17 tests covering link-only addressability, unresolved targets, relation-carried payload, resolver/key/other dependencies, dependency removal, incomplete or unverified claims, multiple-target ambiguity, contradiction precedence, exact relation binding, duplicate endpoints, empty payload rejection, and non-upgrade of an unverified claim into recovery.

**Interpretation and limitations:** The implementation demonstrates a classification boundary, not a new ontological primitive. A relation that points to an existing payload provides addressability, not recovery. A relation containing payload or decoder state is itself information-bearing. Recovery through a key, resolver, index, or other declared dependency remains dependent on those states. Dependency inventories are caller declarations and may be incomplete; the evaluator trusts the supplied verification flag and does not independently execute recovery. If competing payload assignments are indistinguishable under the audited boundary, the correct outcome remains unresolved rather than an arbitrary selection. This is a constraint on exact retrieval, not proof that conventional physical storage is the only possible substrate. No total-erasure recovery, hidden-channel exclusion, independent substrate, or storage-independent information existence is demonstrated.

**Decision and next step:** STEP-056 should formulate an adversarial distinguishability challenge using independently randomized identity-to-payload assignments and a separately blinded evaluator. The challenge must test whether any proposed surviving relation makes a prediction beyond ordinary records, indexes, resolvers, keys, causal traces, or reconstruction processes. Leakage controls, dependency ablation, preregistration, and independent review are required before any primary trial. No primary assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/relational_persistence.py`; `tests/test_relational_persistence.py`; `docs/foundations/UIET_RELATIONAL_PERSISTENCE_WITHOUT_CONVENTIONAL_RECORDS_v0.1.md`  
**Implementation commit:** `04613f08647aac269caf4226af2ee5167ef4a653`  
**Test commit:** `e82201a7127447d4d1d184780ab20a3d6b34423b`  
**Documentation commit:** `9a5853e0a84680d44a598638d8cb5543c1ef8e5a`  
**Branch:** `research/phase-1-core-model`



### STEP-055 verification correction note

The first full-suite CI run exposed one test expectation mismatch: the test expected a relation with an explicitly declared external resolver to classify as link-only, while the implementation correctly retained the resolver dependency classification even when exact recovery was not claimed. The test was corrected to expect `EXTERNAL_RESOLVER_DEPENDENT` and separately assert that exact payload recovery remains false. This is a test correction; no production evaluator behavior was changed. Final CI verification remains pending.



### STEP-055 final verification addendum

**Final verified result:** GitHub Actions run [47649300942](https://github.com/Iamgetty/UIET/actions/runs/47649300942), job `146081425433`, completed successfully. The job log explicitly reported **558 tests run; OK**, including all 17 STEP-055 tests.

**Correction:** The test now expects a declared external resolver to remain classified as an external dependency even when exact recovery is not claimed; it separately verifies that exact payload recovery remains false.

**Final test correction commit:** `695d2593b1454a70dcf6d195b5c2729b0b8befdb`  
**CI run:** [47649300942](https://github.com/Iamgetty/UIET/actions/runs/47649300942)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-056 — Adversarial distinguishability challenge

**Date:** 2026-12-06  
**Type:** Paired-world distinguishability; assignment/readout comparison; synthetic audit gating  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can a proposed identity-associated relationship distinguish independently assigned information across competing worlds when the declared surviving state is held constant and ordinary recovery channels are audited?

**Implementation:** Added `src/uiet/adversarial_distinguishability.py`. The evaluator compares two synthetic worlds that use the same opaque token set but differ in at least one evaluator-side assignment. It validates one readout per token, distinct assignment-controller/system-operator/independent-reviewer roles, declared dependency inventories, and leakage-audit status. It compares observable-state bytes and readout vectors, scores each world with abstentions incorrect, and reports the union of declared dependencies. Outcomes distinguish incomplete audit, differing declared state, same state/same readout, and same state/different readout. No outcome claims independent correspondence.

**Tests:** Added `tests/test_adversarial_distinguishability.py` with 18 tests covering paired assignments, readout behavior, state differences, hidden/unaccounted variation, audit gating, abstention scoring, dependency union, order independence, invalid token/readout sets, role separation, and validation boundaries.

**Interpretation and limitations:** If observable state differs, the worlds are distinguishable through the declared surviving state; this is not evidence of storage independence. If state and readout are identical despite changed assignments, the readout cannot distinguish both worlds. If state is byte-identical but readouts differ, this indicates unaccounted state, an unenumerated channel, or stochastic variation; it is not promoted to independent correspondence. The evaluator trusts caller-supplied audit flags and inventories, compares only the supplied observable-state bytes, and does not inspect hardware, execute a blinded trial, or verify actual channel isolation. The module uses synthetic fixtures only. No primary assignments or trials were generated or executed.

**Decision and next step:** STEP-057 should develop an explicit adversarial channel inventory and intervention matrix covering process memory, filesystem, swap, environment, logs, caches, network, credentials, operator context, timing, and nondeterminism. UIET-EXP-001 remains gated on isolation validation and independent review. No merge to main or deployment occurred.

**Related files:** `src/uiet/adversarial_distinguishability.py`; `tests/test_adversarial_distinguishability.py`; `docs/foundations/UIET_ADVERSARIAL_DISTINGUISHABILITY_v0.1.md`  
**Implementation commit:** `c86ab81475c41cfd409e2f0993eed48c6a773410`  
**Test commit:** `e1c7c17fd1cddc1910ebddbdcaf4d0268c49a9d5`  
**Documentation commit:** `0bdfdfecda3d4f0106f0e267f3162f0a5387fec4`  
**Branch:** `research/phase-1-core-model`


### STEP-056 CI fixture correction note

The first full-suite run reported 576 tests with one failure in the assignment-order test. Inspection showed that the second world's readout fixture had values attached to reversed token keys, so it represented different readouts rather than the same token-aligned readout vector. The fixture was corrected to preserve the same token-to-readout mapping across worlds. The assessor's token-keyed comparison was not changed. Final verification pending.


### STEP-056 final verification addendum

**Final verified result:** GitHub Actions run [47650802075](https://github.com/Iamgetty/UIET/actions/runs/47650802075), job `146086156924`, completed successfully. The job log explicitly reported **576 tests run; OK**, including all 18 STEP-056 tests.

**Correction:** The assignment-order test fixture now preserves the same token-to-readout mapping across the paired worlds. The evaluator logic was not weakened or changed.

**Test fixture correction commit:** `c362e7cb7740e9a46f460a8e87e2128fbabd938f`  
**CI run:** [47650802075](https://github.com/Iamgetty/UIET/actions/runs/47650802075)  
**Branch:** `research/phase-1-core-model`



## UIET-STEP-057 — Adversarial channel inventory and intervention matrix

**Date:** 2026-12-06  
**Type:** Channel-family inventory, scoped removal/isolation semantics, dependency closure, intervention-history consistency, and unknown-channel handling  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** What declared or overlooked channels could still carry assignment information, identity correspondence, decoder state, or causal influence after a system appears to have been cleared? How can removal, isolation, reset, reintroduction, and absence verification be represented without conflating them?

**Implementation:** Added `src/uiet/channel_intervention_matrix.py`. The model defines twelve channel families: process memory, filesystem, swap/hibernation, OS/runtime, application state, network, credentials/cryptography, external services, human/operator context, timing/nondeterminism, physical/virtual infrastructure, and dynamic/unclassified channels. It distinguishes PRESENT, REMOVED, ISOLATED, NOT_TESTED, UNKNOWN, NOT_APPLICABLE, and REINTRODUCED. Intervention kinds include OBSERVE, REMOVE, ISOLATE, RESET, REINTRODUCE, and VERIFY_ABSENCE. The evaluator validates unique channel/intervention references, evidence references, dependency closure, intervention transitions, final-state/history agreement, family coverage, unknown and untested channels, and dependency cycles. Removal requires a verification-of-absence event; isolation requires an isolation event; reintroduction is explicit. Reports keep removed, isolated, reintroduced, unknown, and untested channels separate.

**Tests:** Added `tests/test_channel_intervention_matrix.py` with 25 tests covering status semantics, evidence requirements, invalid transitions, reintroduction, dependency resolution and cycles, duplicate references, missing family coverage, incomplete inventories, and the non-exhaustiveness invariant.

**Interpretation and limitations:** A removal claim is scoped to a named channel, declared environment, time, and supplied evidence. Isolation is not destruction. Untested and unknown channels cannot be counted as absent. Dependencies must be declared; cycles require review. Even an inventory covering all twelve declared families is finite and cannot prove that every possible information-bearing channel has been discovered. `ELIGIBLE_WITHIN_DECLARED_BOUNDARY` means only that supplied records pass this model's checklist. The evaluator does not inspect machines, erase resources, block networks, authenticate evidence, or independently verify the truth of inventory claims. This step does not demonstrate storage-independent information existence or a non-conventional substrate; neither does it prove that conventional storage is the only possible substrate.

**Decision and next step:** STEP-058 should model intervention sequences over time, including reset order, observation windows, delayed replication, cache refill, asynchronous recovery, retries, and channel reintroduction. Apparent disappearance/reappearance must be tested against these known mechanisms before being interpreted as a novel continuity phenomenon. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/channel_intervention_matrix.py`; `tests/test_channel_intervention_matrix.py`; `docs/foundations/UIET_ADVERSARIAL_CHANNEL_INTERVENTION_MATRIX_v0.1.md`  
**Implementation commit:** `8db5fa599fee2560c91861a71a8b63fe92031086`  
**Test commit:** `a62807e05624fcb74659a00436564efbc6bb9be0`  
**Documentation commit:** `e609fa79e28072111a62c18b715a43e559161cb8`  
**Branch:** `research/phase-1-core-model`



### STEP-057 test correction note

The initial full-suite run reported 602 tests with one failure in the test that covered all twelve channel families. The test expected the inventory to be eligible even though one family was explicitly DYNAMIC_UNCLASSIFIED. The evaluator correctly treats that family as unresolved regardless of the record's PRESENT status. The fixture expectation was corrected to require DECLARED_INVENTORY_INCOMPLETE and to assert that the unclassified channel is surfaced. Evaluator behavior was not weakened.

### STEP-057 final verification addendum

**Final verified result:** GitHub Actions run [47651615567](https://github.com/Iamgetty/UIET/actions/runs/47651615567), job `146088725532`, completed successfully. The job log explicitly reported **602 tests run; OK**, including all 25 STEP-057 tests.

**Correction:** The all-family-coverage test now correctly expects an unresolved inventory while the DYNAMIC_UNCLASSIFIED family remains present. The evaluator logic was not changed.

**Test correction commit:** `67c84ebc8fafb675e8e22b752577dd30d84ee7c6`  
**CI run:** [47651615567](https://github.com/Iamgetty/UIET/actions/runs/47651615567)  
**Branch:** `research/phase-1-core-model`



## UIET-STEP-058 — Temporal intervention and reappearance

**Date:** 2026-12-06  
**Type:** Temporal sequence model, intervention ordering, observation windows, reappearance classification, and known-mechanism controls  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** When a readout becomes unavailable after an intervention and later becomes available, what occurred during the interval? Can the sequence be explained by delayed replication, cache refill, asynchronous recovery, retries, channel reintroduction, or other declared events?

**Implementation:** Added `src/uiet/temporal_intervention.py`. It defines typed timeline events for channel interventions, observations, and known-mechanism activity; intervention kinds for remove, verify absence, isolate, reset, and reintroduce; outcomes AVAILABLE, UNAVAILABLE, and ABSTAIN; and known mechanisms DELAYED_REPLICATION, CACHE_REFILL, ASYNCHRONOUS_RECOVERY, and RETRY. The evaluator checks monotonic event ordering, unique event references, event-window bounds, required fields, declared channel references, and evidence references. A known mechanism only counts as a candidate explanation when its activity occurs after an unavailable observation and no later than the subsequent available observation. It separates no reappearance, channel-path reappearance, known-mechanism reappearance, and reappearance unexplained within the declared model.

**Tests:** Added `tests/test_temporal_intervention.py` with 25 tests covering event ordering, time bounds, channel reintroduction/isolation, known mechanism timing, abstention, missing evidence, malformed events, repeated reappearances, and the non-independence invariant.

**Interpretation and limitations:** An unexplained reappearance means only that the supplied timeline contains no declared explanation in the evaluated interval. It is not evidence of storage-independent existence or a novel substrate. Omitted channels, omitted mechanisms, clock errors, provenance problems, measurement error, and stochastic effects remain alternatives. The evaluator trusts supplied timestamps and evidence; it does not authenticate clocks, observe real systems, enforce interventions, or verify channel absence. Temporal ordering and correlation do not establish causation.

**Decision and next step:** STEP-059 should compare repeated temporal signatures under matched counterfactual controls: known replication/cache/retry mechanisms enabled, disabled, delayed, and deliberately reintroduced. Time windows and outcome rules should be predefined. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/temporal_intervention.py`; `tests/test_temporal_intervention.py`; `docs/foundations/UIET_TEMPORAL_INTERVENTION_REAPPEARANCE_v0.1.md`  
**Implementation commit:** `ec74e626b819e1fcfbf0f8fb3eb374a70d653287`  
**Test commit:** `e2917e702641079bb00a219a5430c34b50497cae`  
**Documentation commit:** `cd18fd0e0cdfaaf73907ed30cc11b143c1236fc8`  
**Branch:** `research/phase-1-core-model`



### STEP-058 final verification addendum

**Final verified result:** GitHub Actions run [47692774065](https://github.com/Iamgetty/UIET/actions/runs/47692774065), job `146218820035`, completed the unit-test step successfully. The job log explicitly reported **627 tests run; OK**, including all 25 STEP-058 tests.

**Implementation commit:** `ec74e626b819e1fcfbf0f8fb3eb374a70d653287`  
**Test commit:** `e2917e702641079bb00a219a5430c34b50497cae`  
**Documentation commit:** `cd18fd0e0cdfaaf73907ed30cc11b143c1236fc8`  
**Research log milestone commit:** `dd2dccbdbf9dc3f65b212bebfe5ceed09327e653`  
**CI run:** [47692774065](https://github.com/Iamgetty/UIET/actions/runs/47692774065)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-059 — Repeated temporal signatures and counterfactual experiments

**Date:** 2026-12-06  
**Type:** Matched repeated trials, counterfactual condition coverage, raw outcome signatures, within-condition variability, and causal-gate safeguards  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Under repeated matched observations, do availability signatures remain consistent, vary within the same condition, or change across declared counterfactual conditions? Can known mechanisms and channel reintroduction be challenged without confusing association with causation?

**Implementation:** Added `src/uiet/temporal_counterfactuals.py`. It defines five conditions: BASELINE, MECHANISMS_ENABLED, MECHANISMS_DISABLED, RECOVERY_DELAYED, and CHANNEL_REINTRODUCED. Trial records include matched-set and trial references, condition, replicate index, outcome (AVAILABLE, UNAVAILABLE, ABSTAIN), declared environment, matching signature, evidence references, mechanism declarations, channel-state reference, optional elapsed time, and explicit randomization/intervention-fidelity verification flags. The evaluator checks unique trial references and replicate indices, condition membership and coverage, minimum replicates, shared declared environment and matching signature, evidence references, condition-specific declarations, and nonnegative timing. It reports raw counts, sorted outcome signatures, elapsed-time ranges, baseline contrasts, and within-condition variability. It does not calculate p-values or statistical significance.

**Tests:** Added `tests/test_temporal_counterfactuals.py` with 26 tests covering repeated consistency, condition-associated differences, within-condition variability, missing conditions, under-replication, duplicate identifiers, mismatched environment/protocol, evidence omissions, mechanism and channel declaration errors, negative indices/timing, separate abstention accounting, timing ranges, and causal-gate restrictions.

**Interpretation and limitations:** Identical repeated signatures are descriptive consistency, not proof of a unique mechanism. Differences between conditions are condition-associated observations, not causal proof. Within-condition differences are surfaced rather than averaged away. ABSTAIN remains distinct. The causal interpretation gate requires supplied verification flags for every trial's random assignment and intervention fidelity; those flags are caller-provided and not authenticated. Even a passed gate would not replace independent measurement, protocol review, and a sound statistical design. Two replicates are only a structural minimum, not a sample-size justification. The evaluator trusts supplied records and does not execute interventions, verify mechanism states, authenticate evidence, inspect hidden channels, or establish independent continuity. No p-values, confidence intervals, or ontological conclusions are produced.

**Decision and next step:** STEP-060 should specify a preregistered experimental design and analysis plan for separating true condition effects from shared environment, measurement drift, clock/provenance errors, and common-mode leakage. Sample-size rationale, randomization, blinding, independent measurement, and intervention fidelity require independent review before any real or primary blinded trial. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/temporal_counterfactuals.py`; `tests/test_temporal_counterfactuals.py`; `docs/foundations/UIET_REPEATED_TEMPORAL_SIGNATURES_COUNTERFACTUALS_v0.1.md`  
**Implementation commit:** `ebad56d35898c30d294ebdf7c58d880105fb4d2e`  
**Test commit:** `75ef244ccfc1d9fe8afa1784f243e6f703176afd`  
**Documentation commit:** `ea7ee0edb17d567a9cd5b2c4ebddb2b1c0227844`  
**Branch:** `research/phase-1-core-model`


### STEP-059 CI correction note

The initial full-suite run reported 653 tests with 26 errors caused by the new test helper passing `matched_set_ref` twice. After correcting that fixture, the next run exposed three stale assertions using the earlier name of the design-verification gate and one test that changed only one replicate, correctly triggering within-condition variability rather than a stable between-condition contrast. The assertions were updated to the final field name, and both replicates in the mechanism-enabled condition were changed for the condition-level contrast test. The evaluator's classification rules were not weakened.

### STEP-059 final verification addendum

**Final verified result:** GitHub Actions run [47693545565](https://github.com/Iamgetty/UIET/actions/runs/47693545565), job `146221250822`, completed successfully. The job log explicitly reported **653 tests run; OK**, including all 26 STEP-059 tests.

**Test fixture correction commit:** `d79e3145bcfb33742d6adf3a8c54e74fedbfdae6`  
**Evaluator terminology commit:** `3d72aee4ba3003a9a3b89ef9d95b6fd20cfe54e4`  
**Test contrast correction commit:** `c8332557ccd804e201a7540505c1399cc61324bb`  
**CI run:** [47693545565](https://github.com/Iamgetty/UIET/actions/runs/47693545565)  
**Branch:** `research/phase-1-core-model`


## UIET-STEP-060 — Preregistered experimental design and exact statistical analysis

**Date:** 2026-12-06  
**Type:** Exact binomial power analysis, sample-size planning, exact confidence intervals, design-readiness gate  
**Status:** Implemented on research branch; full-suite CI verified.

**Research question:** What design safeguards and sample-size rationale are required before UIET-EXP-001 can distinguish an above-chance discrimination result from chance under explicit statistical assumptions?

**Implementation:** Added `src/uiet/experimental_design.py` and 24 tests in `tests/test_experimental_design.py`. The module calculates exact binomial upper/lower tails, one-sided critical success counts, power for a specified alternative, minimum sample size for a target power, two-sided Clopper-Pearson intervals, and a result summary. Its design gate checks declared independent assignments, one query per identity, blinding, independent evaluator, fixed stopping/exclusion rules, and references to the frozen analysis, randomization protocol, leakage audit, and independent reviewer. The strongest gate outcome is READY_FOR_INDEPENDENT_REVIEW; it does not authorize an experiment.

**Important design finding:** Under the illustrative assumptions `p0=0.50`, `p1=0.60`, one-sided `alpha=0.001`, and target power `0.90`, the existing 400-trial proposal has exact power approximately **0.8073947364 (80.74%)**, with critical success count 232. The smallest sample size reaching 90% power under those same assumptions is **479**. The 60% alternative is an explicit design assumption, not an empirically established effect size or a recommendation to change the preregistration automatically. It requires independent scientific justification before sample size is frozen.

**Interpretation and limitations:** All calculations assume independent Bernoulli observations, fixed hypotheses, a valid one-sided exact binomial model, and no leakage or adaptive querying. The code cannot authenticate randomization, independence, blinding, leakage audits, or reviewer approval. A statistically significant result rejects only the specified statistical null under the model assumptions; it does not prove that every information-bearing channel was removed or establish storage-independent existence. The design gate indicates readiness for independent review only. No assignments, primary trials, or real interventions were generated or executed.

**Related files:** `src/uiet/experimental_design.py`; `tests/test_experimental_design.py`; `docs/experiments/UIET_STEP_060_PREREGISTERED_DESIGN_ANALYSIS_v0.1.md`  
**Implementation commit:** `19f860c117ccd0583e0edf31d4809d93135dad53`  
**Test commit:** `ce72e56f6b4db2f38735ad1a7e105e34c1f00ccd`  
**Documentation commit:** `06ae7ca82b9848fbdf37046c4e2cdb1b76a9550b`  
**CI run:** [47693947178](https://github.com/Iamgetty/UIET/actions/runs/47693947178), job `146222526629`; log verified **677 tests run; OK**.  
**Branch:** `research/phase-1-core-model`

**Decision and next step:** STEP-061 should develop a dependency-aware and leakage-resistant trial-record protocol, including assignment custody, per-identity query uniqueness, immutable pre-key-reveal outputs, timing/provenance checks, and explicit handling of protocol deviations. Independent review remains mandatory before any real trial. No merge to main or deployment occurred.


## UIET-STEP-061 — Dependency-aware experimental evidence and leakage-resistant trial records

**Date:** 2026-12-06  
**Type:** Trial evidence schema, custody-event validation, pre-key-reveal sealing, dependency closure, role separation, provenance and timing audit  
**Status:** Implemented on research branch; automated verification pending.

**Research question:** Can we structure and audit trial evidence so the system under test receives only opaque identity tokens, evaluator assignments remain outside it, outputs are sealed before key reveal, and declared dependencies and custody events are reviewable?

**Implementation:** Added `src/uiet/experiment_evidence.py`. The model defines evidence artifacts, trial records, custody events, dependency records, experiment bundles, per-trial audits, and an overall evidence assessment. It checks unique trial/artifact/event/dependency references; one query per opaque identity token; one use per query; opaque assignment-commitment references without plaintext assignment fields; raw-output artifact association and digest consistency; SHA-256 syntax; creation sequence; custody predecessor and sequence integrity; CREATE/HASH/SEAL events; digest agreement; pre-key-reveal chronology; timezone-aware timestamps; declared clock sources; role separation; assignment-key custodian separation; evidence-reference resolution; dependency closure/cycles; protocol, analysis, randomization, reviewer, leakage-audit and channel-inventory declarations. Deviations are surfaced, not silently excluded. ABSTAIN remains a distinct response and is flagged as incorrect under the preregistered primary scoring rule.

**Tests:** Added `tests/test_experiment_evidence.py` with 31 tests covering valid bounded assessments, duplicate trial/token/query identifiers, missing and mismatched artifacts, digest format and mismatch, missing seals, broken custody chains, sequence errors, pre-reveal violations, explicit reveal events, role conflicts, custodian overlap, clock/timestamp validation, unresolved/cyclic dependencies, incomplete channel inventory, deviations, ABSTAIN, external-anchor limitations, and empty bundles.

**Documentation:** Added `docs/experiments/UIET_STEP_061_EVIDENCE_CUSTODY_PROTOCOL_v0.1.md`.

**Interpretation and limitations:** `ELIGIBLE_WITHIN_DECLARED_BOUNDARY` means only that no modeled blocker was found in the supplied records. It is not independent review, authorization, proof of isolation, or proof of exhaustive channel removal. The module receives metadata, not payload bytes; it does not recompute payload digests or authenticate actors, clocks, external anchors, authorship, secrecy, or truth. A local hash chain can be rewritten or truncated without independently retained anchoring. The dependency inventory remains finite and caller-declared. The assessment always sets `scientific_truth_established=False` and `primary_trial_authorized=False`.

**Experimental status:** No primary assignments, trials, real interventions, or key reveals were generated or executed. No merge to main or deployment occurred.

**Next step:** STEP-062 should define canonical, versioned evidence-bundle serialization and an independent verifier, including unambiguous encoding, payload-byte digest verification, and a signed/anchored manifest with separately managed trust roots. The assignment key must remain outside the system under test.


### STEP-061 implementation addendum — fixture correction and verification status

The initial STEP-061 test count of 31 was superseded by two additional tests covering pre-key-reveal sealing status and the separation of external provenance references from external-anchor references. The current test file contains **33 test methods**. External provenance references and external-anchor references are now distinct fields; provenance references are not treated as external anchors.

**Verification status:** No GitHub Actions workflow run or commit status was returned for the current branch head during this session, and the execution environment could not reach GitHub to clone the repository for a local run. Therefore the 33 tests and full repository suite are **not yet verified as executed**. No passing test count is claimed for STEP-061. The draft review PR is [#1](https://github.com/Iamgetty/UIET/pull/1); it remains unmerged and no deployment or primary experiment occurred.


### STEP-061 final verification addendum

The current branch's STEP-061 implementation was included in full-suite GitHub Actions run [47694902534](https://github.com/Iamgetty/UIET/actions/runs/47694902534), job `146225565560`. The job log explicitly reported **710 tests run; OK**. This supersedes the earlier pending-verification note above. No primary experiment was executed.

### STEP-062 final verification addendum

The initial STEP-062 CI run [47697236025](https://github.com/Iamgetty/UIET/actions/runs/47697236025) ran 731 tests and exposed two incorrect test expectations. The implementation was retained; the tests were corrected to distinguish canonical/schema validity from evidence-audit blockers and to test a genuinely noncanonical key order.

**Final verified result:** GitHub Actions run [47697356261](https://github.com/Iamgetty/UIET/actions/runs/47697356261), job `146233266245`, completed successfully. The job log explicitly reported **731 tests run; OK**.

**Implementation file:** `src/uiet/evidence_bundle_codec.py`  
**Test file:** `tests/test_evidence_bundle_codec.py` — 21 test methods  
**Protocol document:** `docs/experiments/UIET_STEP_062_CANONICAL_EVIDENCE_BUNDLE_v0.1.md`  
**Verified branch head at test run:** `0d5e0135d6075b1486fa359abdbc4c9335eed54b`  
**Branch:** `research/phase-1-core-model`

**Limitations:** The verifier confirms canonical encoding and recomputes a digest over the bytes it receives, then re-audits supplied metadata. It does not authenticate authorship, trusted time, external anchors, custody, or factual truth. It never establishes scientific truth or authorizes the primary trial. No primary assignments, blinded trials, or real interventions were generated or executed. No merge to `main` or deployment occurred.


## UIET-STEP-062 — Canonical evidence-bundle serialization and independent verification

**Date:** 2026-12-06  
**Type:** Versioned canonical serialization, strict decoding, exact-byte digest recomputation, independent metadata re-audit  
**Status:** Implemented on research branch; code and test suite verified by CI.

**Research question:** Can a trial evidence bundle be exported as a deterministic, versioned byte sequence and independently checked without trusting a digest value supplied inside the bundle?

**Implementation:** Added `src/uiet/evidence_bundle_codec.py`. Schema `uiet.experiment-evidence.v1` uses canonical UTF-8 JSON with sorted keys, compact separators, preserved Unicode, and non-finite numbers prohibited. The decoder rejects duplicate JSON keys, invalid UTF-8, unsupported versions, missing/unknown fields, invalid enum values, inappropriate type coercions, empty/non-byte inputs, and payloads over 16 MiB. The independent verifier computes SHA-256 over the exact received bytes, decodes and re-serializes the bundle, requires byte-for-byte canonical equality, and reruns STEP-061's declared-boundary audit. It preserves blockers and warnings and never authorizes a primary trial or claims scientific truth.

**Tests:** Added `tests/test_evidence_bundle_codec.py` with 21 test methods for round-trip equality, deterministic output, schema version, exact-byte digest, tampering, canonical encoding, duplicate keys, unsupported schema, unknown/missing fields, invalid enum/type values, invalid UTF-8, size limits, and preservation of STEP-061 audit results.

**Documentation:** Added `docs/experiments/UIET_STEP_062_CANONICAL_EVIDENCE_BUNDLE_v0.1.md`.

**Interpretation and limitations:** A locally recomputed digest establishes the digest of the bytes received, not authorship, trusted time, secrecy, custody, or factual truth. Canonical/schema validity does not authenticate assertions. STEP-061's declared-boundary audit remains dependent on supplied metadata and cannot prove exhaustive channel absence. This milestone does not yet implement digital signatures, trusted timestamping, independent trust-root bootstrap, or a real external anchor service.

**Experimental status:** No primary assignments, blinded trials, or real interventions were generated or executed. No merge to main or deployment occurred.

**Next step:** STEP-063 should specify detached signed manifests and independent trust-root verification, with evaluator keys held outside the system under test and explicit trust-root bootstrap, rotation, compromise, and trusted-time assumptions.


## UIET-STEP-063 — Detached cryptographic evidence manifests

**Date:** 2026-12-06  
**Type:** Detached Ed25519 signatures, exact-bundle digest binding, externally pinned public-key verification  
**Status:** Implemented on research branch; full-suite CI verification pending.

**Research question:** Can a verifier authenticate the binding between an evidence bundle and its detached manifest without trusting a public key supplied by the system under test?

**Implementation:** Added `src/uiet/detached_evidence_manifest.py`. Versioned manifest schema `uiet.detached-evidence-manifest.v1` signs canonical UTF-8 JSON containing the exact evidence-bundle SHA-256, bundle schema, signer/key IDs, key epoch, claimed timestamp, protocol/analysis references, and reviewer reference. The verifier recomputes the digest from received bundle bytes and checks the Ed25519 signature against a public key explicitly pinned in an independently provisioned `ManifestTrustStore`. It rejects malformed/noncanonical manifests, duplicate JSON keys, invalid field types, unknown/revoked keys, signer/key binding mismatches, stale epochs, invalid signatures, and bundle digest mismatches. Private key material is never serialized.

**Tests:** Added `tests/test_detached_evidence_manifest.py` with 20 test methods covering valid verification, canonical round trips, payload/metadata tampering, trust/key errors, revocation/epoch handling, invalid encoding, and explicit security non-claims.

**Documentation:** Added `docs/experiments/UIET_STEP_063_DETACHED_SIGNED_EVIDENCE_MANIFEST_v0.1.md`.

**Trust assumptions and limitations:** The verifier is only as trustworthy as the independently provisioned public-key pin and its governance. This module consumes a trust store; it does not bootstrap or distribute trust roots, protect private keys, provide trusted timestamps, prove signer independence, or authenticate the referenced reviewer. The reviewer reference is signed metadata, not a reviewer countersignature. A valid signature authenticates the manifest relative to the pinned key; it does not prove evidence truth, channel completeness, or UIET's ontological proposition.

**Experimental status:** No primary assignments, blinded trials, or real interventions were generated or executed. No merge to main or deployment occurred.

**Next step:** STEP-064 should define a separately governed trust-root provisioning and transition verifier, with pinned genesis, threshold-signed rotation/recovery, rollback/fork detection, and independent witness requirements. Reviewer countersignatures should be added if reviewer approval is to be asserted.


### STEP-063 final verification addendum

GitHub Actions run [47699486965](https://github.com/Iamgetty/UIET/actions/runs/47699486965), job `146240021069`, completed successfully. The job log explicitly reported **751 tests run; OK**. This is the verified full-suite result for commit `05dfe634bcbb4e266e12c2051df2db96711c43af`.

## UIET-STEP-064 — Governed trust-anchor provisioning and transition verification

**Date:** 2026-12-06  
**Type:** Canonical trust-history export/import, out-of-band genesis pinning, transition replay, STEP-063 trust-store derivation  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can an independent verifier import a complete trust-root history, verify descent from a genesis policy provisioned outside the evidence system, replay all governed transitions, and derive the active signer pins used by the detached evidence-manifest verifier?

**Implementation:** Added `src/uiet/trust_anchor_provisioning.py`. It serializes STEP-050's validated genesis policy and complete signed transition chain as deterministic, versioned canonical JSON. Strict import rejects duplicate JSON keys, unsupported schemas, malformed fields, noncanonical bytes, invalid UTF-8, and exports exceeding 4 MiB. Provisioning requires an externally supplied canonical-genesis SHA-256 pin; missing/malformed pins and mismatches are rejected, with no trust-on-first-use path. Imported transitions are replayed using STEP-050's threshold, epoch, sequence, and predecessor-digest checks. Only a successfully pinned and validated history can be converted into STEP-063's `ManifestTrustStore`; the adapter exposes the current root keys and epoch, not retired keys. Two provisioned histories can be reconciled while preserving forks without selecting a winner.

**Tests:** Added `tests/test_trust_anchor_provisioning.py` with 18 test methods covering deterministic round trips, genesis and rotated histories, required/mismatched external pins, invalid transition signatures/payloads, manifest-store derivation, historical-key exclusion, duplicate JSON keys, noncanonical serialization, unsupported schema, invalid UTF-8, size limits, fork preservation, and alternate-genesis substitution.

**Documentation:** Added `docs/experiments/UIET_STEP_064_GOVERNED_TRUST_ROOT_TRANSITIONS_v0.1.md`.

**Trust assumptions and limitations:** The genesis pin must arrive through a channel independent of the export and system under test. The code cannot prove the legitimacy of the authority that supplied the pin. Threshold signatures do not prove signer independence or uncompromised custody. Recovery still depends on the separately configured recovery quorum. Fork detection requires independently obtained views to compare; one client cannot infer all withheld branches. No trusted timestamp is created. The adapter's binding convention is authority ID as manifest signer ID and root-key ID as manifest key ID. A trusted history does not establish the truth of signed evidence or UIET's ontological proposition.

**Experimental status:** No primary assignments, blinded trials, real interventions, or key reveals were generated or executed. No merge to `main` or deployment occurred.

**Next step:** Add a formal independent-witness checkpoint protocol for exchanging and retaining trust-history heads, with explicit witness diversity constraints and split-view evidence. Do not treat witness count alone as proof of independent control.


### STEP-064 final verification addendum

Corrected implementation commit `fa5a55c01d050f1752be6fe28563b8a5a0f7f111` passed GitHub Actions run [47701395634](https://github.com/Iamgetty/UIET/actions/runs/47701395634), job `146246038965`. The log reported **770 tests run** with a successful job conclusion. The earlier 2 failures were caused by conflating canonical-byte validation with cryptographic-history validation; this was corrected, and the tampering tests now exercise the intended invalid-history path.

## UIET-STEP-065 — Independent witness checkpoint receipts and split-view detection

**Date:** 2026-12-06  
**Type:** Ed25519 witness receipts, declared diversity checks, client checkpoint state machine  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can a client validate a checkpoint using distinct Ed25519 witness keys, enforce declared administrative/custody/infrastructure diversity, retain the last accepted checkpoint, and detect rollback or conflicting views?

**Existing work and extension:** STEP-042 already provides Merkle transparency heads, HMAC witness gossip and basic rollback/fork detection. STEP-043 evaluates declared witness diversity, and STEP-044 models witness key lifecycle and revocation. STEP-065 adds Ed25519 checkpoint receipts and a compact client state machine; it does not replace those earlier modules.

**Implementation:** Added `src/uiet/witness_checkpoint_network.py`. The signed canonical payload binds log ID, tree size, Merkle root, sequence and predecessor checkpoint digest. Receipts bind witness and key IDs to Ed25519 signatures. Verification rejects malformed keys/signatures, duplicate witness IDs, key-ID mismatches and revoked identities. Quorum requires distinct valid witnesses and declared administrative, custody and infrastructure domain counts; explicitly compromised domains are excluded. Client observation detects repeated checkpoints, same-sequence forks, rollback, sequence gaps and wrong-log checkpoints, without advancing state on rejection.

**Tests:** Added `tests/test_witness_checkpoint_network.py` with 19 tests covering signatures, tampering, key binding, duplicates, revocation, compromised domains, diversity, signed-field binding, initial acceptance, repeat, fork, rollback, gap, wrong log and non-claims.

**Documentation:** Added `docs/experiments/UIET_STEP_065_INDEPENDENT_WITNESS_CHECKPOINTS_v0.1.md`.

**Limitations:** Domain labels are declarations, not proof of independent ownership, operation, legal control or infrastructure. Distinct keys do not establish distinct controllers. A verifier cannot detect a branch it never receives. The state machine binds predecessor digests but does not itself prove Merkle append-only consistency; STEP-042 consistency proofs must be checked separately when advancing tree size. Sequence is not trusted time. These mechanisms do not prove evidence truth or UIET's ontological proposition.

**Experimental status:** No primary assignments, blinded trials, real interventions or key reveals were generated or executed. No merge to main or deployment occurred.

**Next step:** Bind the checkpoint client state machine to independently verified STEP-042 Merkle consistency proofs and STEP-064 provisioned witness identities, then test cross-client fork exchange without allowing an untrusted peer to advance another client's retained state.


### STEP-065 verification and correction addendum

The corrected STEP-065 test expectation passed in GitHub Actions run [47701799111](https://github.com/Iamgetty/UIET/actions/runs/47701799111), job `146247289317`: **790 tests run; OK**. The initial failing test had incorrectly expected a 3-of-3 quorum to remain accepted after one of three signatures was tampered with. The correct result is `INVALID_QUORUM`, and the invalid witness is excluded. A further security review identified that checkpoint advancement also needed to compare the signed predecessor digest against the client's retained checkpoint digest. That check and a regression test were added after this 790-test run; they require the subsequent CI result.

## UIET-STEP-066 — Integrated witness and Merkle continuity gate

**Date:** 2026-12-06  
**Type:** Integrated Ed25519 witness verification, declared-diversity assessment, predecessor linkage and STEP-042 Merkle consistency  
**Status:** Implemented on research branch; CI verification pending.

**Objective:** Advance a client checkpoint only when its witness quorum, declared diversity, signed predecessor digest and Merkle append-only proof all validate.

**Implementation:** Added `src/uiet/witness_checkpoint_integration.py`. It composes STEP-065 Ed25519 checkpoint verification with STEP-042 `verify_consistency`. Initial checkpoints require a valid witness quorum. Successors require the retained checkpoint view to match the retained tree head, a valid consistency proof, and STEP-065's immediate-successor predecessor-digest check. Failure does not advance retained state. Added an explicit `INVALID_CONSISTENCY_PROOF` status to STEP-065.

**Tests:** Added `tests/test_witness_checkpoint_integration.py` with six tests for initial acceptance, valid append-only advancement, missing proof, tampered proof, wrong predecessor and mismatched retained view. STEP-065 also gained a regression test ensuring a signed but incorrect predecessor digest cannot advance the checkpoint.

**Documentation:** Added `docs/experiments/UIET_STEP_066_INTEGRATED_CHECKPOINT_CONTINUITY_v0.1.md`.

**Limitations:** STEP-042's v0.1 proof transmits the complete old leaf-hash prefix and appended hashes; it is auditable but inefficient and is not a compact RFC 6962 proof. The integration does not supply durable client storage; callers must persist the checkpoint view and tree head together without rollback. Declared witness diversity does not prove actual independent control. Withheld forks cannot be detected unless another view is obtained. No trusted time is provided. These checks do not prove evidence truth or UIET's proposition.

**Experimental status:** No primary blinded assignments or trials were generated or executed. No merge to main or deployment occurred.


### STEP-066 verification correction and additional guard

A GitHub Actions run exposed a source syntax error caused by a literal escaped newline in the checkpoint status enum. This was corrected in commit `fb135cfcfbb377b48a8058f02ead4def7438a8ac`. Subsequent review tightened the initial checkpoint rule: a new client history must begin at sequence 1 with no predecessor and no retained prior head. Added a regression test and updated STEP-066 documentation. The initial syntax-error run is not a passing verification. The corrected full-suite run is pending at the time of this entry; report only a later completed run and exact test count as verification.

## UIET-STEP-067 — Three-mechanism continuity comparison

**Date:** 2026-12-06  
**Type:** Deterministic comparison of distributed shared representation, identity correspondence through a resolver, and independent reconstruction from per-observer constraints  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** When multiple observers receive different representations, what operational evidence distinguishes fragments of one shared representation, links to a common payload resolver, and independent reconstruction from distinct constraints?

**Implementation:** Added `src/uiet/continuity_mechanism_comparison.py`. The shared-representation evaluator aggregates byte fragments by offset and requires complete coverage and agreement on overlaps. The correspondence evaluator requires all observers' identity links to resolve to one target and requires that resolver to contain the payload. The independent-reconstruction evaluator uses Gaussian elimination over GF(2) and requires each observer's own equation set to be consistent and full rank, with all observers recovering the same payload. Results report classifications, observer-level recovery, explicit dependencies, and limitations.

**Tests:** Added `tests/test_continuity_mechanism_comparison.py` with 14 deterministic tests covering distributed fragments, missing coverage, contradictory overlaps and representation IDs, resolver dependence and absence, conflicting correspondence targets, full-rank reconstruction, underdetermined and inconsistent equations, distinct encodings of the same payload, conflicting observer results, duplicate observer IDs, and dependency reporting.

**Interpretation:** All three mechanisms retain information-bearing state. Fragments collectively encode the payload; a resolver stores the payload; and equations encode enough information to uniquely determine it. The comparison makes engineering mechanisms operationally distinguishable but does not establish carrier-free existence, storage-independent existence, or a new physical substrate. The independent reconstruction case is not information-free: its constraints are sufficient information.

**Limitations and next step:** This is a deterministic software model, not a blinded experiment. It assumes honest input construction and does not yet model side channels, hidden state, lossy channels, adversarially incomplete dependency inventories, or real distributed operators. STEP-068 should implement dependency ablation and adversarial channel-removal tests across all three models, including checks that removing a necessary dependency prevents recovery. Later experiments require independent evaluation, leakage controls, preregistration, and authorization. No primary blinded assignments or trials were generated or executed. No merge to main or deployment occurred.

**Related files:** `src/uiet/continuity_mechanism_comparison.py`; `tests/test_continuity_mechanism_comparison.py`; `docs/experiments/UIET_STEP_067_THREE_MECHANISM_COMPARISON_v0.1.md`  
**Implementation commit:** `823e6f9b0479c9ede2f4adce816191a019d38087`  
**Test commit:** `cf619e42887c224d0c10bb199ba02ef9a3159ebc`  
**Documentation commit:** `cc395596a80168f24effeb09c37af86605c1a67e`  
**Branch:** `research/phase-1-core-model`


### STEP-066 and STEP-067 verification addendum

GitHub Actions run [47702512829](https://github.com/Iamgetty/UIET/actions/runs/47702512829), job `146249539214`, completed successfully on commit `31000853c509890801fc5b3931bcc9e69d817804`. The job log explicitly reported **811 tests run; OK**. This verifies the integrated checkpoint/Merkle continuity gate and the three-mechanism comparison software. It does not validate storage-independent information existence.

## UIET-STEP-068 — Adversarial dependency ablation across continuity mechanisms

**Date:** 2026-12-06  
**Type:** Controlled removal of declared fragment, identity-correspondence, resolver, and GF(2) equation dependencies; necessary-versus-redundant dependency classification  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Which declared inputs are necessary for each continuity mechanism, and which are redundant in a given constructed case?

**Implementation:** Added `src/uiet/mechanism_dependency_ablation.py`. The harness runs each STEP-067 evaluator before and after isolated dependency removal. Shared-representation cases remove selected fragment records and test byte coverage. Shared-correspondence cases remove selected identity links and/or resolver payload. Independent-reconstruction cases remove selected equations per observer and re-check consistency and full rank. Each result preserves baseline and ablated assessments and marks whether exact recovery was lost in that case.

**Tests:** Added `tests/test_mechanism_dependency_ablation.py` with 14 deterministic tests covering necessary and redundant fragments, sole-fragment loss, invalid indices, redundant and sole identity links, resolver loss, missing intervention, full-rank loss, redundant equations, per-observer rank requirements, unknown observers, duplicate indices, and empty equation removals.

**Interpretation and limitations:** Necessity is relative to the declared model and fixture. Redundant fragments, links, or equations can be removed without loss of recovery. Removing a unique dependency can prevent recovery by this evaluator. The tests do not prove that the dependency inventory is exhaustive or that hidden caches, side channels, external resolvers, observer memory, or covert encodings are absent. A failed reconstruction is not proof that information ceased to exist under every possible ontology; it means only that the evaluator cannot recover from the remaining declared inputs.

**Experimental status:** This is deterministic in-process software, not a physical erasure experiment. No primary blinded assignments or trials were generated or executed. No external system was contacted. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/mechanism_dependency_ablation.py`; `tests/test_mechanism_dependency_ablation.py`; `docs/experiments/UIET_STEP_068_ADVERSARIAL_DEPENDENCY_ABLATION_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### STEP-068 verification addendum

GitHub Actions run [47702979576](https://github.com/Iamgetty/UIET/actions/runs/47702979576), job `146251023265`, completed successfully on commit `6bbda49017280c06fddaaa089a96678b066befda`. The job log explicitly reported **825 tests run; OK**. STEP-068 dependency-ablation tests are therefore verified on the research branch.

## UIET-STEP-069 — Incomplete dependency inventories and hidden-channel injection

**Date:** 2026-12-06  
**Type:** Bounded adversarial channel-inventory simulation  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can an evaluator appear to have removed a declared dependency while an undeclared information-bearing channel still carries the exact target payload?

**Implementation:** Added `src/uiet/channel_inventory_audit.py`. The evaluator compares a target byte payload against a finite supplied candidate-artifact universe. It distinguishes declared exact matches, discovered undeclared exact matches, unobservable undeclared candidates, undeclared nonmatching artifacts, and malformed artifacts. It records the target SHA-256, counts observed matches, bounded candidate-set coverage, and whether exact recovery remains possible from observed candidates.

**Tests:** Added `tests/test_channel_inventory_audit.py` with 17 deterministic tests for declared matches, injected hidden matches, unobservable channels, unrelated payloads, multiple hidden replicas, no-match cases, partial payloads, malformed/duplicate identifiers, empty payloads, observability and digest correctness.

**Interpretation and limitations:** The simulation demonstrates that removing a dependency from a declared inventory is not equivalent to removing it from the system. An undeclared but observable artifact containing the exact target permits continued recovery. An unobservable artifact cannot be used by the evaluator and cannot be inferred absent. The bounded-completeness indicator means only that all artifacts in the supplied finite candidate set are declared; it does not establish real-world inventory completeness. This is not a live forensic scanner, physical erasure experiment, or evidence for an independent informational substrate. Exact byte matching does not cover transformed channels unless they are decoded into candidate payloads first.

**Experimental status:** No primary blinded assignments or trials were generated or executed. No external system was contacted. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/channel_inventory_audit.py`; `tests/test_channel_inventory_audit.py`; `docs/experiments/UIET_STEP_069_INCOMPLETE_INVENTORY_HIDDEN_CHANNELS_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### STEP-069 verification addendum

GitHub Actions run [47707150414](https://github.com/Iamgetty/UIET/actions/runs/47707150414), job `146264210060`, completed successfully. The job log explicitly reported **842 tests run; OK**. STEP-069's bounded hidden-channel inventory audit is verified on the research branch.

## UIET-STEP-070 — Transformed and fragmented channel recovery

**Date:** 2026-12-06  
**Type:** Bounded reversible-transform and fragment-reconstruction simulation  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can an information-bearing channel remain recoverable when the original byte sequence is encoded, compressed, reversibly transformed, or divided across fragments?

**Implementation:** Added `src/uiet/transformed_channel_audit.py`. The evaluator supports explicit Base64 decoding, bounded zlib decompression, and repeating-key XOR decoding. It supports fragment reconstruction by shared channel/representation ID, byte offsets, and declared total length. Complete coverage is required; identical overlaps are accepted and conflicting overlaps or gaps are rejected. Decoded artifacts are passed to the STEP-069 inventory audit.

**Tests:** Added `tests/test_transformed_channel_audit.py` with 17 deterministic tests covering Base64, zlib, XOR, transform chains, missing keys, fragment reconstruction, gaps, conflicting and identical overlaps, unobservable channels, malformed encodings, size limits, inconsistent lengths, invalid offsets, duplicate fragment records, and empty candidate sets.

**Interpretation and limitations:** Exact information can remain recoverable when its original byte sequence is transformed or fragmented, provided the decoder, keys, metadata, and fragments remain available. Those inputs are information-bearing dependencies. This demonstrates encoded/distributed persistence, not carrier-free or storage-independent existence. Only explicitly supported transforms are decoded; the caller supplies keys and metadata; the candidate inventory may be incomplete. No authenticity, provenance, or trusted custody is established.

**Experimental status:** No primary blinded assignments or trials were generated or executed. No external system was contacted. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/transformed_channel_audit.py`; `tests/test_transformed_channel_audit.py`; `docs/experiments/UIET_STEP_070_TRANSFORMED_FRAGMENTED_CHANNELS_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### STEP-070 implementation hardening addendum

A code review identified two edge cases before CI verification. First, a truncated zlib stream could yield a partial output unless the decoder's end-of-stream state was checked; the decoder now rejects incomplete streams. Second, multiple representation IDs under one channel ID could create ambiguous duplicate candidate IDs; the evaluator now rejects that ambiguous input explicitly. Two regression tests were added, bringing the STEP-070 test file to **19 tests**. The experiment document was updated accordingly. These changes tighten input validation; they do not change the research interpretation or extend the supported transform set.


### STEP-070 verification addendum

GitHub Actions run [47707502145](https://github.com/Iamgetty/UIET/actions/runs/47707502145), job `146265311123`, completed successfully. The job log explicitly reported **861 tests run; OK**. This run includes the STEP-070 decoder hardening and its 19 regression tests.

## UIET-STEP-071 — Ablation of transformation keys and reconstruction dependencies

**Date:** 2026-12-06  
**Type:** Controlled ablation of transform keys, transform declarations, and fragment records  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Which transform parameters and fragment records are necessary for exact recovery in a supplied transformed representation?

**Implementation:** Added `src/uiet/transform_dependency_ablation.py`. It compares baseline STEP-070 audits with audits after removing one XOR key, one transform stage, or one selected fragment. Each result preserves both audits and reports whether observed exact recovery was lost.

**Tests:** Added `tests/test_transform_dependency_ablation.py` with 10 deterministic tests covering required and unused XOR keys, Base64 stage removal, transform-chain stage removal, unique and redundant fragments, invalid fragment indices, channel/index binding, transform index validation, and boolean-index rejection.

**Interpretation and limitations:** Recovery may depend on decoding keys, transform declarations, fragment bytes, and reconstruction metadata. Removing a required dependency can prevent exact recovery; removing redundant data may not. Necessity is relative to the declared mechanism and supplied fixture. Alternate decoders, keys, side channels, and unlisted fragments are not discovered. This is not physical erasure or proof of storage-independent existence.

**Experimental status:** No primary blinded assignments or trials were generated or executed. No external system was contacted. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/transform_dependency_ablation.py`; `tests/test_transform_dependency_ablation.py`; `docs/experiments/UIET_STEP_071_TRANSFORM_DEPENDENCY_ABLATION_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### STEP-071 verification addendum

GitHub Actions run [47707650123](https://github.com/Iamgetty/UIET/actions/runs/47707650123), job `146265777503`, completed successfully. The job log explicitly reported **871 tests run; OK**. STEP-071 key, transform-stage, and fragment dependency ablation is verified on the research branch.

## UIET-STEP-072 — Distinguishing preservation from reconstruction

**Date:** 2026-12-06  
**Type:** Controlled comparison of direct representation, undeclared-channel recovery, and constraint reconstruction  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** When an exact target is recovered, can the evaluator identify whether the supplied evidence directly contains the target, reconstructs it from constraints, or recovers it from an undeclared channel?

**Implementation:** Added `src/uiet/recovery_route_comparison.py`. It evaluates the same target against direct declared artifacts, direct undeclared artifacts, and independently solvable GF(2) constraint sets using the existing STEP-067 solver. It reports exact recovery routes, inventory audit, constraint classification, recovered bytes, evidence references, and dependencies. A constraint solution counts only when its bytes exactly equal the target; a different unique solution is not target recovery.

**Tests:** Added `tests/test_recovery_route_comparison.py` with 12 deterministic tests for direct declared and undeclared representations, nonmatching and unobservable candidates, exact and wrong constraint reconstructions, multiple observers, underdetermined constraints, simultaneous routes, invalid target, empty candidate universe, and bounded-inventory limitation.

**Interpretation and limitations:** Direct byte availability is preservation in the supplied model. Solving equations is reconstruction, but the equations carry determining information. An undeclared exact artifact reveals an incomplete declared inventory within the supplied candidate universe. These routes can coexist. Candidate universe and equations are caller-supplied; unknown channels and mechanisms are not discovered. No physical erasure or primary blinded trial is performed. No storage-independent or carrier-free existence claim follows.

**Experimental status:** No primary blinded assignments or trials were generated or executed. No external system was contacted. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/recovery_route_comparison.py`; `tests/test_recovery_route_comparison.py`; `docs/experiments/UIET_STEP_072_PRESERVATION_VS_RECONSTRUCTION_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### STEP-072 verification addendum

GitHub Actions run [47707959100](https://github.com/Iamgetty/UIET/actions/runs/47707959100), job `146266733841`, completed successfully on commit `e30ef29ab364c781527a3de9ac225f86ed3e3f74`. The job log explicitly reported **883 tests run; OK**. STEP-072's preservation-versus-reconstruction route comparison is verified on the research branch. This verifies the supplied-model evaluator and its regression tests; it does not establish storage-independent existence or validate UIET's ontological proposition.


## UIET-STEP-073 — Bounded minimum recovery-state search

**Date:** 2026-12-06  
**Type:** Exhaustive subset search over direct representations, distributed fragments, and constraint-bearing state  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** When multiple supplied representations can recover the same exact target, what is the minimum-cost subset of information-bearing components sufficient for recovery, and how does that minimum differ by route?

**Implementation:** Added `src/uiet/recovery_state_minimization.py`. The evaluator exhaustively searches all non-empty subsets of up to 16 caller-supplied components. It supports direct byte representations, distributed fragments with explicit representation IDs/offsets/lengths, and per-observer GF(2) constraint sets using STEP-067's solver. It reports the minimum-cost subset, all equal-cost minima, recovery route(s), candidate count, and subsets evaluated. The cost estimate counts explicit data bytes and metadata needed to interpret each component. Constraint reconstruction is bounded to 512-byte targets, matching the existing solver's 4096-bit bound.

**Tests:** Added `tests/test_recovery_state_minimization.py` with 18 deterministic tests covering direct recovery, complete/incomplete fragments, constraint reconstruction, multi-observer agreement, incorrect reconstruction, competing route costs, equal-cost minima, redundant state, conflicting overlaps, representation separation, invalid targets, exhaustive subset counts, component limits, solver bounds, malformed constraint records, and rejection of unmodeled metadata on direct components.

**Interpretation and limitations:** This identifies a minimum-cost recovery subset only within a finite caller-supplied fixture and an explicit abstract encoding-size model. The bit estimate counts selected bytes and metadata; it is not Shannon entropy, a universal information measure, a physical storage measurement, or a universal lower bound. Hidden channels, caches, keys, external state, unmodeled mechanisms, and alternative encodings remain outside the evaluator. Successful recovery establishes sufficiency of the selected supplied state only; it does not establish storage-independent existence or UIET's ontological proposition.

**Experimental status:** Deterministic software over synthetic fixtures only; no physical erasure or blinded primary trial. No primary assignments or trials were generated or executed. No external system was contacted. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/recovery_state_minimization.py`; `tests/test_recovery_state_minimization.py`; `docs/experiments/UIET_STEP_073_MINIMUM_RECOVERY_STATE_v0.1.md`  
**Branch:** `research/phase-1-core-model`


### STEP-073 verification addendum

GitHub Actions run [47710522789](https://github.com/Iamgetty/UIET/actions/runs/47710522789), job `146274882403`, completed successfully on commit `39b4c0c6480b8bb14fdd9ca50dc9836c8b9b4fec`. The job log explicitly reported **901 tests run; OK**. STEP-073's bounded minimum recovery-state search is verified on the research branch. This verifies the finite-fixture evaluator and its regression tests only; it does not establish a universal minimum information quantity, storage-independent existence, or UIET's ontological proposition.


## UIET-STEP-074 — Adversarial encoding-cost sensitivity

**Date:** 2026-12-06  
**Type:** Sensitivity analysis of STEP-073 minimum-recovery-state rankings  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Does the minimum recovery-state subset remain the same when the accounting convention changes, or can arbitrary labels, metadata conventions and representation overhead change the apparent winner?

**Implementation:** Added `src/uiet/encoding_cost_sensitivity.py`. It exhaustively enumerates the same finite non-empty subsets as STEP-073, retains subsets that recover the exact target under STEP-073's evaluators, and ranks them under three explicit accounting models: (1) `PRIMITIVE_LOWER_BOUND`, counting payload bytes and equation coefficient/value bits while omitting labels and structural references; (2) `FIXED_REFERENCE`, adding declared fixed-width 32-bit observer/representation references and fragment offset/length integer fields; and (3) `RAW_LABEL_UTF8`, adding UTF-8 bit lengths of caller-selected component, observer and representation labels. The result reports each model's minimum cost, all tied minimum component sets, exhaustive subset count, and whether the winning sets agree across models.

**Tests:** Added `tests/test_encoding_cost_sensitivity.py` with 13 deterministic tests covering stable and changing rankings, identifier-renaming invariance under fixed references, label-length sensitivity under raw-label accounting, fragment structural overhead, equation costs, no-recovery cases, ties, exhaustive enumeration, component and solver bounds, and invalid targets.

**Interpretation and limitations:** The experiment demonstrates that an apparent minimum can depend on accounting assumptions. Literal UTF-8 label charging can change a ranking even when the operational recovery route is unchanged. Fixed-width references remove spelling-length sensitivity but still depend on chosen reference widths and metadata conventions. The primitive lower-bound model omits interpretation metadata and is not a self-describing executable encoding. None of these measures is Shannon entropy, a universal lower bound, a physical storage measurement, or evidence of storage-independent existence. The candidate universe and recovery evaluator remain finite and caller-supplied.

**Experimental status:** Deterministic software over synthetic fixtures only. No physical erasure, external system test or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/encoding_cost_sensitivity.py`; `tests/test_encoding_cost_sensitivity.py`; `docs/experiments/UIET_STEP_074_ENCODING_COST_SENSITIVITY_v0.1.md`  
**Branch:** `research/phase-1-core-model`

### STEP-074 verification addendum

GitHub Actions run [47710882195](https://github.com/Iamgetty/UIET/actions/runs/47710882195), job `146276014145`, completed successfully on commit `0e48ba3079f2c23d233692daf3d73bb9b41ee552`. The job log explicitly reported **914 tests run; OK**. STEP-074's adversarial encoding-cost sensitivity implementation and regression tests are verified on the research branch. The result demonstrates sensitivity to the three declared accounting conventions only; it does not establish a universal information measure, physical storage cost, storage-independent existence, or UIET's ontological proposition.

## UIET-STEP-075 — Recovery invariance under representation changes

**Date:** 2026-12-06  
**Type:** Metamorphic tests of recovery-evaluator invariance  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Which changes to a finite recovery fixture should leave exact-recovery conclusions unchanged, and which apparent invariances are properties of the evaluator rather than evidence for an independent informational substrate?

**Implementation:** Added `src/uiet/recovery_invariance.py` with `audit_recovery_invariance`. It compares baseline recovery routes against component permutations, component-ID-only renaming, injection of an unrelated direct byte candidate, and duplication of the first component under a fresh ID. All permutations are evaluated for fixtures of at most seven components. Larger fixtures receive four deterministic orderings (original, reverse, identifier-sorted, and one-position rotation), explicitly marked as sampled rather than exhaustive. The result reports baseline and variant routes, invariance booleans, permutation count/mode, and limitations.

**Tests:** Added `tests/test_recovery_invariance.py` with 10 deterministic tests covering direct recovery, fragment reconstruction and overlap, GF(2) reconstruction, conflicting fragments, no-recovery fixtures, empty candidate universes, sampled-order bounds, invalid targets, and the inherited 16-component limit.

**Interpretation and limitations:** These are metamorphic software tests over a finite caller-supplied fixture, not physical experiments. The transformations preserve observer IDs, representation IDs, offsets, lengths, payloads and equations. Removing those fields is not superficial and may legitimately destroy recovery; metadata ablation must be treated as a dependency intervention rather than an invariance requirement. Exhaustive order coverage is limited to seven components; larger fixtures receive only four deterministic orderings. The duplicate check tests one specific duplication transformation, not all possible redundancy. Passing results do not establish channel completeness, absence of hidden state, physical persistence, storage-independent existence, or UIET's ontological proposition.

**Experimental status:** Deterministic software over synthetic fixtures only. No physical erasure, external system test or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/recovery_invariance.py`; `tests/test_recovery_invariance.py`; `docs/experiments/UIET_STEP_075_RECOVERY_INVARIANCE_v0.1.md`  
**Branch:** `research/phase-1-core-model`

### STEP-075 verification addendum

GitHub Actions run [47711654110](https://github.com/Iamgetty/UIET/actions/runs/47711654110), job `146278499926`, completed successfully on the STEP-075 research branch head. The job log explicitly reported **924 tests run; OK**. STEP-075's bounded metamorphic invariance audit and regression tests are verified. This validates only the tested software transformations over supplied fixtures; it does not establish physical persistence, exhaustive channel completeness, storage-independent existence, or UIET's ontological proposition.

## UIET-STEP-076 — Equivalent encoding invariance

**Date:** 2026-12-06  
**Type:** Metamorphic comparison of fragment and GF(2) encodings  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** When distinct binary encodings are asserted to represent the same target information, do the existing recovery evaluators recover the exact same target from each encoding?

**Implementation:** Added `src/uiet/equivalent_encoding_audit.py`. It accepts caller-declared fragment variants and GF(2) constraint variants. Fragment variants are evaluated by STEP-067's shared-representation evaluator; constraint variants are evaluated by independent reconstruction, requiring every observer's system to uniquely determine the same payload. Results include evaluator classifications, recovered bytes, exact-target flags, family-level success/agreement and the target SHA-256 digest.

**Tests:** Added `tests/test_equivalent_encoding_audit.py` with 12 deterministic tests covering different fragment boundaries, fragment ordering, incomplete coverage, conflicting overlaps, distinct full-rank GF(2) bases, equation ordering, duplicate/redundant equations, underdetermined systems, insufficient observer equations, duplicate variant IDs, invalid targets, the 512-byte solver bound and empty variant families.

**Interpretation and limitations:** The audit checks recovery, not equivalence itself. The caller asserts that variants are intended to encode the same target; the evaluators test whether each recovers those exact bytes. Fragment bytes and GF(2) coefficients remain information-bearing state. Results are bounded to supplied variants and declared algorithms. Passing tests do not establish exhaustive channel completeness, carrier-free persistence, storage-independent existence, or UIET's ontological proposition.

**Experimental status:** Deterministic software over synthetic fixtures only. No physical erasure, external system experiment, or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/equivalent_encoding_audit.py`; `tests/test_equivalent_encoding_audit.py`; `docs/experiments/UIET_STEP_076_EQUIVALENT_ENCODING_INVARIANCE_v0.1.md`  
**Branch:** `research/phase-1-core-model`

### STEP-076 verification addendum

GitHub Actions run [47711917044](https://github.com/Iamgetty/UIET/actions/runs/47711917044), job `146279350862`, completed successfully on commit `fcd80f1267ba6858dcb14452431aa154f4a31ad9`. The job log explicitly reported **936 tests run; OK**. STEP-076's equivalent fragment-encoding and GF(2)-encoding recovery audit is verified on the research branch. This verifies the bounded evaluators and deterministic regression tests only; it does not independently establish semantic equivalence, exhaustive channel completeness, carrier-free persistence, storage-independent existence, or UIET's ontological proposition.

## UIET-STEP-077 — Transformation-chain integrity and hidden dependencies

**Date:** 2026-12-06  
**Type:** Deterministic audit of continuous reversible binary transformations, intermediate-state commitments, and dependency loss  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can a target remain exactly recoverable while its binary representation changes through a sequence of transformations, and which parts of that sequence must remain available for continuity to be demonstrated?

**Implementation:** Added `src/uiet/transformation_chain_audit.py`. The model supports repeating-key XOR, left byte rotation, and byte reversal. A builder applies a declared sequence and records SHA-256 commitments to each intermediate output. The auditor recomputes each transition, checks every commitment and the terminal representation, then applies inverse operations in reverse order. It distinguishes `VERIFIED_RECOVERY`, `INVALID_CHAIN`, and `INSUFFICIENT_DEPENDENCY`, and reports the stage IDs and explicit dependencies.

**Tests:** Added `tests/test_transformation_chain_audit.py` with 14 deterministic tests covering mixed transformations, intermediate digest tampering, terminal mismatch, missing and incorrect XOR keys, missing rotation amounts, reordered and removed stages, malformed digests, identity chains, duplicate IDs, invalid payloads, and reverse-stage recovery.

**Interpretation and limitations:** Exact recovery is demonstrated only when the declared operation order, keys, rotation amounts, intermediate digests, initial bytes, and terminal bytes remain available. These are information-bearing dependencies in this model. Intermediate SHA-256 digests detect divergence relative to the supplied chain but do not prove external custody, trusted time, or exhaustive absence of alternate representations. The three operations are illustrative and do not model arbitrary continuous processes, distributed systems, physical hardware, or sub-millisecond timing. This does not establish carrier-free persistence, storage-independent existence, or UIET's ontological proposition.

**Experimental status:** Deterministic software over synthetic byte strings only. No physical erasure, external system experiment, or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/transformation_chain_audit.py`; `tests/test_transformation_chain_audit.py`; `docs/experiments/UIET_STEP_077_TRANSFORMATION_CHAIN_INTEGRITY_v0.1.md`  
**Branch:** `research/phase-1-core-model`

### STEP-077 verification addendum

GitHub Actions run [47712462752](https://github.com/Iamgetty/UIET/actions/runs/47712462752), job `146281087721`, completed successfully. The job log explicitly reported **950 tests run**; the unit-test step and job both concluded successfully. STEP-077's bounded transformation-chain audit and its 14 deterministic regression tests are verified on the research branch. This validates the supplied software model only; it does not establish exhaustive channel absence, carrier-free persistence, storage-independent existence, or UIET's ontological proposition.

## UIET-STEP-078 — Compact regeneration versus explicit transformation history

**Date:** 2026-12-07  
**Type:** Deterministic comparison of explicit per-stage transform history with compact deterministic regeneration parameters  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can a long sequence of changing binary representations be regenerated from a compact parameter set without retaining every per-stage transformation mask, and which information-bearing dependencies remain necessary?

**Implementation:** Added `src/uiet/compact_regeneration_audit.py`. A versioned compact schedule uses a seed, schedule identifier, and round count to derive per-round XOR masks using domain-separated HMAC-SHA256. The forward process applies masks without retaining them; the reverse process regenerates them in reverse round order. The audit checks exact target recovery and verifies that regenerating the target yields the supplied terminal representation. Outcomes distinguish exact recovery, mismatch, insufficient dependency, and unsupported schedule.

**Tests:** Added `tests/test_compact_regeneration_audit.py` with 16 deterministic tests covering zero/odd/even/many rounds, exact recovery, wrong seed, wrong round count, unsupported schedule, missing/short seed, invalid/bounded round counts, terminal tampering, length preservation, schedule digest binding, dependency disclosure, and empty payloads.

**Interpretation and limitations:** Explicit per-round masks need not be retained if they can be regenerated from a compact deterministic schedule. The seed, schedule identifier/algorithm definition, and round count remain information-bearing dependencies. This is compression of transformation history into a regenerable rule, not persistence without information-bearing state. The HMAC-based construction is a deterministic synthetic mechanism, not a reviewed encryption scheme or key-management protocol; no secrecy claim is made. This finite software model does not demonstrate arbitrary continuous transformation, unknown-schedule discovery, physical erasure, carrier-free persistence, or storage-independent existence.

**Experimental status:** Deterministic software over synthetic byte strings only. No physical erasure, external system experiment, or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/compact_regeneration_audit.py`; `tests/test_compact_regeneration_audit.py`; `docs/experiments/UIET_STEP_078_COMPACT_REGENERATION_v0.1.md`  
**Branch:** `research/phase-1-core-model`

### STEP-078 verification addendum

GitHub Actions run [47835611757](https://github.com/Iamgetty/UIET/actions/runs/47835611757), job `146685606966`, completed successfully. The unit-test log reported **966 tests run** and the job conclusion was success. STEP-078's compact regeneration audit and its 16 deterministic tests are verified on the research branch. This validates the bounded synthetic software model only; it does not establish absence of all information-bearing dependencies, carrier-free persistence, storage-independent existence, or UIET's ontological proposition.

## UIET-STEP-079 — Continuity across generations of evolving regeneration rules

**Date:** 2026-12-07  
**Type:** Deterministic audit of recursively evolving rules and compact generation state  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can a system evolve its own regeneration rule across generations while preserving exact recovery, and can per-generation rules be omitted from retained history without eliminating prior dependencies?

**Implementation:** Added `src/uiet/evolving_rule_continuity.py`. Each generation derives a new seed recursively from the preceding seed using domain-separated HMAC-SHA256 and a generation index; a separate domain derives the generation XOR mask. The forward engine does not retain a per-generation seed list. The reverse engine regenerates seeds from the root and inverts masks in reverse order. The audit verifies ordered per-generation output commitments, terminal bytes, and exact recovery.

**Tests:** Added `tests/test_evolving_rule_continuity.py` with 19 deterministic tests covering exact recovery, omitted per-generation seed inputs, zero/one/odd/even/many generations, wrong or missing root seed, wrong generation count, unsupported evolution ID, missing/reordered/tampered commitments, terminal tampering, invalid generation bounds, dependency digest changes, and empty payloads.

**Interpretation and limitations:** Per-generation rule state can be recomputed rather than retained as a list. However, the root seed, evolution algorithm, generation index/order, and terminal representation remain information-bearing dependencies. The generation commitments are extra verification records; they are not needed to derive masks but are needed by this audit to verify every intermediate output. This bounded synthetic HMAC/XOR model is not a reviewed cryptographic protocol and does not show continuity without prior state, total information erasure, carrier-free persistence, storage-independent existence, or the UIET ontological proposition.

**Experimental status:** Deterministic software over synthetic byte strings only. No physical erasure, external system experiment, or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/evolving_rule_continuity.py`; `tests/test_evolving_rule_continuity.py`; `docs/experiments/UIET_STEP_079_EVOLVING_RULE_CONTINUITY_v0.1.md`  
**Branch:** `research/phase-1-core-model`

### STEP-079 verification addendum

GitHub Actions run [47836077392](https://github.com/Iamgetty/UIET/actions/runs/47836077392), job `146687232561`, completed successfully. The unit-test log reported **985 tests run** and the job conclusion was success. STEP-079's evolving-rule continuity audit and its 19 deterministic tests are verified on the research branch. This validates the bounded synthetic software model only; the root seed, evolution algorithm, generation order and terminal representation remain dependencies. No carrier-free or storage-independent existence is demonstrated.

## UIET-STEP-080 — Identity continuity across changing representations

**Date:** 2026-12-07  
**Type:** Signed identity/version-chain audit  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** Can identity-associated correspondence remain verifiable while the associated payload changes, without treating the payload's byte representation as identity itself?

**Implementation:** Added `src/uiet/identity_continuity_chain.py`. A domain-separated fingerprint is derived from an Ed25519 public key. Each signed version record binds the fingerprint, sequence number, payload SHA-256 digest, and preceding signed-record digest. The auditor verifies identity binding, ordered sequence, predecessor linkage, payload digest and signature. It reports whether payload representations changed and lists dependencies and limitations.

**Tests:** Added `tests/test_identity_continuity_chain.py` with 20 deterministic tests covering changing/unchanged payloads, stable identity fingerprint, payload binding, predecessor linkage, wrong public key, payload/signature/predecessor tampering, record reordering, missing records/payloads, single-version chains, invalid inputs and dependency disclosure.

**Interpretation and limitations:** This tests a cryptographic correspondence mechanism in which one public-key identity anchor is associated with changing payload versions. The public key, private signing capability, signed records, and payload bytes or trusted digests remain information-bearing dependencies. A verifier cannot detect a conflicting history it never receives; independent checkpoints or gossip would be required for split-view detection. The public key identifies a cryptographic signing authority, not a human, legal or metaphysical identity. No carrier-free persistence, storage-independent existence, or validation of the UIET ontological proposition is demonstrated.

**Experimental status:** Deterministic software over synthetic payload versions only. No external identity provider, hardware key, physical erasure, or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/identity_continuity_chain.py`; `tests/test_identity_continuity_chain.py`; `docs/experiments/UIET_STEP_080_IDENTITY_CONTINUITY_CHAIN_v0.1.md`  
**Branch:** `research/phase-1-core-model`

### STEP-080 verification addendum

GitHub Actions run [47836539825](https://github.com/Iamgetty/UIET/actions/runs/47836539825), job `146688875810`, completed successfully. The unit-test log reported **1,005 tests run** and the job conclusion was success. STEP-080's signed identity/version-chain audit and its 20 deterministic tests are verified on the research branch. This validates the operational cryptographic model only; it does not establish identity continuity after all identity-bearing or correspondence-bearing information is erased, nor carrier-free or storage-independent existence.

## UIET-STEP-081 — Dependency-aware identity mechanism diversity

**Date:** 2026-12-07  
**Type:** Multi-mechanism evidence agreement and dependency-ablation audit  
**Status:** Implemented on research branch; CI verification pending.

**Research question:** When multiple mechanisms claim continuity for the same identity and payload, do they provide distinct evidence or depend on shared information-bearing state?

**Implementation:** Added `src/uiet/mechanism_diversity_audit.py`. The audit compares cryptographic, distributed-relational and independent-observation evidence classes. Each record binds caller-supplied identity and payload digests and a canonical unkeyed metadata digest. The audit checks identity/payload agreement, mechanism diversity, pairwise overlap of declared dependency IDs, and reports missing mechanism classes. A leave-one-evidence-item-out ablation reports whether multi-mechanism independence classification survives removal.

**Tests:** Added `tests/test_mechanism_diversity_audit.py` with 20 deterministic tests covering multi-mechanism agreement, dependency overlap, duplicate mechanism labels, identity/payload conflict, malformed inventories, duplicate identifiers/dependencies, metadata tampering, pairwise intersections, ablation with and without redundant evidence, factory validation, digest binding, and limitation disclosure.

**Interpretation and limitations:** Different mechanism labels do not automatically mean independent evidence. Shared declared dependencies classify the evidence as dependent; disjoint declared dependencies permit only a bounded multi-mechanism-independent classification within this supplied model. Dependency IDs are caller-declared; they do not prove independent operators, ownership, infrastructure, causal origins, or absence of hidden common dependencies. The metadata digest is unkeyed and is not authentication. This is a dependency-inventory and ablation instrument, not proof of real-world independence, total-erasure continuity, carrier-free persistence, storage-independent existence, or the UIET ontological proposition.

**Experimental status:** Deterministic software over synthetic evidence records only. No external experiment or primary blinded trial. No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.

**Related files:** `src/uiet/mechanism_diversity_audit.py`; `tests/test_mechanism_diversity_audit.py`; `docs/experiments/UIET_STEP_081_MECHANISM_DIVERSITY_v0.1.md`  
**Branch:** `research/phase-1-core-model`
