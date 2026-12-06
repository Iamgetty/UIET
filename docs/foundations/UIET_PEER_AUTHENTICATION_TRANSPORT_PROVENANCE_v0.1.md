# UIET STEP-047 — Authenticated peer identity and transport-bound provenance (v0.1)

## Research question
How can a client verify that a peer presenting a history can demonstrate possession of the key associated with its configured peer credential, and that the attestation is bound to a fresh challenge, the exact history, and the communication channel context?

## Model
The implementation defines peer credentials, client challenges, peer attestations, a replay guard, and explicit verification outcomes. A challenge binds requester ID, responder ID, a caller-supplied nonce of at least 32 bytes, and a SHA-256 digest supplied by a transport adapter as its channel-binding value. The peer attestation binds the challenge, responder identity, key ID, channel-binding digest, and digest of the exact history envelope. Verification checks the configured credential/key mapping, challenge and responder binding, current channel-binding value, history digest, HMAC signature, and replay state. A successful challenge ID is consumed in an immutable replay guard.

## Security interpretation
A successful result establishes only that the holder of the configured shared secret generated a matching attestation for this challenge and history under the supplied channel-binding value. HMAC is shared-secret authentication: every party holding the same secret can produce the same valid attestation. It is not public-key identity, proof of a unique device, or proof of a legal person or organization.

The channel-binding digest is supplied by the caller. This package does not establish that it came from a secure TLS exporter or authenticated transport. The transport adapter must obtain and validate it using the actual transport protocol. Without that adapter, channel binding is only a caller-provided claim.

## Explicit non-claims
No network listener/client, TLS session, certificate validation, asymmetric signature scheme, key provisioning, key revocation integration, nonce expiry clock, trusted timestamp, organizational ownership verification, Sybil resistance, or anti-eclipse protection is implemented. A replay guard is only effective if its state is retained safely and shared across relevant verifier instances. A fresh challenge must use a cryptographically secure random nonce supplied by the caller. Declared administrative domains do not establish independence.

This step does not establish scientific truth, complete peer honesty, durable evidence storage, exhaustive information-channel absence, or storage-independent information existence.

## Tests
15 tests cover valid challenge-bound attestations, replay, channel binding mismatch/tampering, wrong responder, nonce/requester mismatch, altered history, signature tampering, unknown credentials, envelope identity mismatch, nonce and digest validation, bounded identity claims, and key-ID mismatch.
