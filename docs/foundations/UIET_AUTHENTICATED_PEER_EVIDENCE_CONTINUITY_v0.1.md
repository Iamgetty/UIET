# UIET STEP-049 — Authenticated peer evidence and identity continuity (v0.1)

## Objective
Bind STEP-046 multi-peer history observations to STEP-048 asymmetric peer credentials, and make key-rotation continuity explicit rather than inferred from a reused peer label.

## Implementation
A peer signs a canonical observation payload binding peer ID, key ID, epoch, authority ID, exact history evidence digest, and the declared peer/local observation metadata. Verification uses the registered Ed25519 public key in the trust store and checks current epoch and revocation state. The resulting authenticated evidence registry stores signed observations in a predecessor-linked digest chain.

The first observed key must be epoch 1 and establishes a credential continuity record. A first-seen higher epoch is rejected because no predecessor is available to verify. Repeated observations under the same current key preserve that credential continuity. A new key at the next epoch is not automatically accepted as the same peer: the caller must supply a cryptographically verified STEP-048 rotation statement linking old and new key IDs. The registry records predecessor key and transition digest. Revocation views can be applied to known registered keys; this helper assumes the view was already validated and does not validate revocation gossip itself.

## Identity and continuity semantics
The peer ID is a namespace label in the credential, not proof of a real-world entity. A valid signature establishes control of the private key corresponding to the configured credential. Continuity across key rotation is accepted only when a separate transition reference is supplied and the new key is at the next epoch. This is an explicit trust decision, not a mathematical proof that the operator or person remained the same.

## Limitations
Rotation statements are verified against the old credential, new-key confirmation, and configured issuer root before continuity is accepted. The evidence registry is in-memory and its hash chain requires an external retained head for truncation resistance. Revocation gossip and trust-root changes remain separate operations. Declared timestamps are not trusted time. Organizational independence, legal identity, honest behavior, Sybil resistance, durable storage, and rollback resistance are not established. No scientific truth or storage-independent information existence is demonstrated.

## Tests
14 tests cover signature binding, peer/envelope mismatch, unknown and revoked keys, revocation view application, same-key continuity, transition-gated key rotation, stale epoch rejection, bounded identity claims, and registry integrity.
