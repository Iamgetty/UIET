# UIET STEP-051 — Governed authority, credential, and peer-evidence integration (v0.1)

## Objective
Connect STEP-048 Ed25519 peer credentials, STEP-049 authenticated peer observations, and STEP-050 governed trust-root history into one explicit verification path. Preserve the difference between current-root authorization and historically valid credential issuance.

## Root-bound credentials
A `RootBoundCredential` binds an existing issued peer credential to the trust-root epoch and root-key ID that signed it. Issuance requires a valid complete trust-root history, an active root member in the current policy, and a private key matching that member. Verification replays the full authority history, locates the policy at the recorded root epoch, and verifies the issuer signature against that exact historical root key. The result distinguishes `TRUSTED_CURRENT_ROOT` from `TRUSTED_HISTORICAL_ROOT`; a root rotation does not rewrite or erase the fact that an earlier credential was signed by a then-authorized key.

## Authenticated observation gate
`append_root_verified_observation` verifies the root history and root-bound credential before forwarding the peer observation to STEP-049's signature and identity-continuity verifier. Peer ID, peer key ID, and peer credential epoch must match exactly. A caller-supplied revoked peer-key set can block use. Known root histories are reconciled first: valid forks, incompatible authorities/genesis policies, or invalid histories block acceptance. A consistent prefix relationship does not itself create a fork; the supplied complete history remains the explicit trust input selected by the caller.

## Important semantics
- A root signature authenticates issuance under a particular policy epoch; it does not prove a human/legal identity or independent custody.
- Historical-root validity means the credential signature verifies against the root policy recorded at that point in a validated chain. It does not mean that the old root remains active.
- Root-history validation is only as trustworthy as the out-of-band genesis policy and retained history.
- This integration does not automatically revoke or reissue peer credentials after root rotation. A separate policy decision is needed to decide whether historical credentials remain usable, require reissuance, or require additional revocation evidence.
- The integration uses STEP-049's authenticated evidence registry and retains its existing limitations.

## Limitations
No durable or rollback-resistant trust store, external root-history gossip, transparency anchor, trusted time, network protocol, automatic fork resolution, hardware key custody, or root-key independence proof is implemented. The bridge handles peer observations signed by the bound peer key; coordinated peer-key rotation across root epochs remains a follow-up integration problem because STEP-048 rotation statements do not identify the exact root-history epoch/key member that authorized the rotation. No real-world identity, organizational independence, scientific truth, exhaustive channel absence, or storage-independent information existence is established.

## Tests
21 tests cover active-root issuance, wrong root signer, tampered credentials, unknown epoch/key, tampered root-provenance metadata, wrong authority, historical verification after rotation, current-root issuance, invalid histories, peer identity/key/epoch binding, revocation, valid and forked history reconciliation, peer signature failure, and bounded identity claims.


## Verification addendum

GitHub Actions run [47646527143](https://github.com/Iamgetty/UIET/actions/runs/47646527143), job `146073161659`, completed successfully. The job log explicitly reported **499 tests run; OK**, including 21 STEP-051 tests. A follow-up hardening change made the Ed25519 credential signature cover the root epoch and root-key ID as well as the credential digest, preventing provenance metadata from being independently rewritten. CI caught a missing canonical-serialization helper during this change; it was added and the full suite passed.
