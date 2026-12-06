# UIET STEP-046 — Multi-peer evidence collection and fork visibility (v0.1)

## Research question
How can a client collect histories from multiple peers, group observations, preserve conflicting valid branches, and accurately represent what it has not observed?

## Design
The implementation adds a local append-only observation model. Each observation retains a peer identifier, complete history envelope, peer-declared timestamp, locally declared observation timestamp, and optional declared administrative domain. Both timestamps remain claims, not trusted chronology.

The history evidence digest binds the authority namespace, each revocation statement digest, and the signatures carried with each statement. Each event receives a deterministic ID and is linked to the previous event digest. Exact duplicate observations are idempotent. Invalid histories remain in the evidence log with an explicit invalid status rather than being silently discarded.

Valid histories are grouped by authority and evidence digest. Multiple valid branch groups under one authority are reported as a fork. If one peer supplies more than one valid branch across observations, that peer is marked as having conflicting observations. The system never chooses a winning branch by peer count, arrival order, or sequence length.

Expected peer IDs can be supplied to the assessment. A peer with no observation is reported as unknown/not yet observed. Non-response alone does not establish withholding or selective disclosure.

An externally retained expected registry head can detect truncation or rollback relative to that expected digest. The local hash chain alone does not make the registry durable or prevent a party controlling all copies from rewriting it.

## Limitations
This is a deterministic local evidence model, not live peer-to-peer gossip. Peer discovery, authenticated transport, anti-eclipse controls, real peer independence, durable external storage, rollback-resistant client state, trusted timestamps, and cryptographic proof of source identity are not implemented. Declared administrative domains do not prove distinct ownership or control. Absence cannot distinguish withholding from offline status, lack of query, or lack of discovery. A valid quorum-signed branch can still be false or malicious. Majority voting is intentionally absent.

The observation log, hashes, signatures, timestamps, and histories remain conventional information-bearing representations. This step does not establish storage-independent information existence, exhaustive channel absence, or scientific truth.

## Tests
The 15 tests cover shared branch grouping, valid forks, invalid histories, unknown peers, same-peer conflicting reports, duplicate idempotence, tampered and reordered events, externally anchored truncation detection, declared source diversity, timestamp distinction, observation counts, envelope validation, registry verification, and empty-registry behavior.

## Next question
STEP-047 should investigate authenticated peer identity and transport-bound observation provenance while preserving the distinction between cryptographic key possession and real-world organizational independence.
