# UIET STEP-048 — Asymmetric peer identity and key lifecycle (v0.1)

## Objective
Replace shared-secret peer authentication with public-key credentials whose signatures can be verified without giving verifiers the ability to impersonate the signer.

## Implementation
This step uses Ed25519 from the Python cryptography package. Trust roots are provisioned explicitly by issuer ID and public-key bytes. An issuer signs peer credentials binding peer ID, key ID, public key, epoch, and issuer ID. Credential verification checks the configured root, issuer signature, key encoding, and current epoch. Registered peer keys sign arbitrary protocol messages and can be verified using public material only.

Rotation creates a successor credential at the next epoch and requires three proofs over one canonical transition payload: old-key authorization, new-key possession confirmation, and issuer authorization. The trust store advances the peer epoch. Previously issued credentials become stale under the current-epoch policy. Registered keys can be explicitly revoked, and revoked keys are rejected for message verification.

## Security boundaries
Ed25519 provides asymmetric signatures: the private key signs; the public key verifies. The private key is not stored in the trust store. Trust-root provisioning remains an out-of-band governance decision. A compromised issuer root can mint peer credentials; root rotation/recovery is not implemented. The trust store is an immutable in-memory model, not durable or rollback-resistant. The rotation helper signs using the issuer private key supplied by the caller; a production service must isolate that key and enforce issuer policy.

A successful signature proves possession/control of the private key corresponding to a configured public key for the signed message. It does not prove a legal person's identity, device uniqueness, organizational independence, or honest behavior. Sybil resistance and ownership verification remain separate problems.

## Dependency and algorithm agility
The project declares the cryptography dependency and CI installs the project before running tests. The algorithm identifier is fixed to Ed25519 in v0.1; a future versioned credential profile should support algorithm negotiation and migration without silently accepting downgrade.

## Limitations
No hardware-backed key storage, secure enrollment, TLS transport adapter, trusted timestamp, root rotation/recovery, durable trust-store persistence, revocation gossip integration, or external identity verification is implemented. This step does not establish scientific truth, complete channel absence, or storage-independent information existence.

## Tests
15 tests cover trust-root provisioning, issuer credential signatures, tampering, malformed public keys, epoch policy, Ed25519 message signing and verification, key revocation, dual-key plus issuer-authorized rotation, stale credential rejection, and root replacement protection.
