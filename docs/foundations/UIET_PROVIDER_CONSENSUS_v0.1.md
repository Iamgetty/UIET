# UIET STEP-041 — Checkpoint equivocation and multi-provider trust v0.1

**Status:** Implemented on research branch; full GitHub Actions suite passed (332 tests).

## Research question

Can checkpoint continuity be assessed when multiple providers publish histories, and can the system detect conflicting authenticated histories, provider unavailability, invalid signatures, and revoked signing keys without treating quorum as truth?

## Model

The new `src/uiet/provider_consensus.py` module compares provider histories under an explicit trusted-key policy:
- `KeyPolicy` binds a key ID to a checkpoint authenticator and an operator-controlled revoked flag.
- Each provider report is checked for trusted key IDs, valid signatures, anchor identity, strictly increasing event counts, and consistency between `latest()` and the end of `history()`.
- Cross-provider checkpoint identities are compared at each event count. Two different authenticated checkpoint identities for the same anchor and event count are classified as EQUIVOCATION.
- A provider behind the highest valid event count is treated as lagging, not automatically as an equivocator.
- A configured quorum is required before agreement is reported.
- Unavailable and invalid providers are listed separately.

Statuses: QUORUM_AGREEMENT, EQUIVOCATION, INSUFFICIENT_QUORUM, INVALID_REPORT, KEY_REVOKED, and INDETERMINATE.

## Key rotation and revocation

A new key may be added to the trusted key map while an older key remains active, allowing histories signed under both keys to be checked. Revocation is an explicit policy input; once a key is marked revoked, signatures under it are rejected by this verifier.

This v0.1 policy is deliberately conservative and does not model trusted revocation time, historical validity windows, emergency key compromise cutoffs, or signed key-transition certificates. It cannot decide whether a checkpoint signed before a real-world compromise should remain valid because the checkpoint timestamp is only declared and not trusted. Those require a separately governed key lifecycle design.

## Tests

Added `tests/test_provider_consensus.py` for same-count fork detection, internal provider equivocation, lagging providers, quorum thresholds, provider outage, invalid signatures, key revocation, key rotation, and explicit non-claims.

## Interpretation and limitations

A quorum is agreement among authenticated reports under the configured key policy. It is not proof of scientific truth, complete history, trusted time, physical immutability, or provider independence. Provider IDs are caller-supplied labels and do not establish separate organizations, administrators, networks, cloud accounts, or control planes. Multiple keys do not guarantee multiple independent custodians.

HMAC-SHA256 keys are shared secrets. Anyone holding a given key can generate valid signatures for that key ID. Independent provider operators therefore require distinct key custody, not merely distinct names.

A malicious provider can present different histories to different clients. This implementation detects conflicts only among the reports supplied in one comparison call; it does not provide a global gossip protocol, public transparency log, durable witness network, or proof that every client saw the same view.

No external provider was contacted. No primary UIET-EXP-001 trial was run or authorized. No merge or deployment occurred.


## Automated verification

GitHub Actions run [47640586732](https://github.com/Iamgetty/UIET/actions/runs/47640586732) completed successfully. The `unit-tests` job (ID `146053822750`) reported **332 tests run; OK**.

The first test attempts revealed two test-design defects: an invalid hexadecimal digest was used to create a synthetic fork (so the provider call correctly failed before presenting the fork), and an invalid-quorum test expected a runtime quorum failure when the requested quorum exceeded the number of configured providers. The fixtures and expectations were corrected. The final full suite passed.
