# UIET STEP-043 — Witness independence and collusion resistance v0.1

**Status:** Implemented on `research/phase-1-core-model`; full GitHub Actions suite passed (363 tests).

## Research question

When a transparency protocol uses a witness quorum, how much does the quorum actually diversify trust? Can a nominal quorum be controlled by one administrator, one key-custody domain, or one infrastructure provider? How should the protocol react when a control domain is declared compromised?

## Threat model

The protocol distinguishes four different concepts:

1. **Witness identity:** the protocol-level name attached to a signature.
2. **Administrative domain:** the entity or control group able to direct the witness.
3. **Key-custody domain:** the entity or operational boundary controlling signing-key access.
4. **Infrastructure domain:** the cloud account, hosting operator, network, or operational platform on which the witness depends.

These dimensions are not interchangeable. Different witness IDs may be operated by one administrator. Separate administrators may use one key custodian. Different key custodians may deploy on one infrastructure platform. A quorum should therefore evaluate diversity across multiple declared dimensions rather than merely count signatures.

## Implementation

Added `src/uiet/witness_governance.py`.

- `WitnessTrustRecord` records the witness identity, three control-domain identifiers, a key fingerprint, and revocation state.
- `WitnessDiversityPolicy` sets a signature quorum and minimum distinct administrative, key-custody, and infrastructure domains.
- `assess_witness_quorum` verifies supplied witness signatures against configured authenticators, deduplicates witness IDs, excludes revoked witnesses, and evaluates declared diversity requirements.
- Repeated key fingerprints collapse key diversity even when supplied custody-domain labels differ.
- Callers can mark administrator, key-custody, or infrastructure domains compromised. Witnesses within those domains are excluded before quorum and diversity are assessed.
- Results distinguish an accepted quorum under declared metadata from authenticated independence. All actual independence and storage-independent existence flags remain false.

## Tests and CI

Added `tests/test_witness_governance.py` with 12 tests covering independent declared domains, one-administrator control, repeated key fingerprints, shared infrastructure, compromised-domain removal, resilience after a single-domain compromise, witness revocation, tampered signatures, duplicate signatures, invalid thresholds, bounded non-claims, and duplicate trust-record handling.

GitHub Actions run [47641318104](https://github.com/Iamgetty/UIET/actions/runs/47641318104), job [146056150580](https://github.com/Iamgetty/UIET/actions/runs/47641318104), completed successfully. The job log explicitly reports **363 tests run; OK**. The first test run exposed an incorrect expected status in the compromised-domain scenario: because enough valid signatures existed before the declared compromised domains were excluded, the correct classification is `COMPROMISED_QUORUM`, not generic insufficient quorum. The test was corrected and the complete suite passed.

## Important limitations

- Domain identifiers and key fingerprints are supplied by the caller. This prototype does not independently verify corporate ownership, beneficial control, legal relationships, cloud account ownership, network topology, key-custody arrangements, or fingerprint provenance.
- A false or stale governance inventory can claim independence where none exists. Real deployment requires independently audited control-domain evidence and change monitoring.
- HMAC remains a shared-secret authenticator. A shared secret allows every holder to forge signatures for the corresponding witness identity. The model does not provide asymmetric signatures, hardware-backed keys, threshold cryptography, or remote attestation.
- A compromised domain list is an operator-supplied threat input, not an automated compromise detector.
- Collusion outside the declared domains, undisclosed common ownership, supply-chain compromise, and correlated software vulnerabilities remain possible.
- Excluding compromised witnesses may make quorum unavailable. The system prefers an explicit compromised/insufficient result over silently lowering the threshold.
- This module assesses quorum policy; it does not itself implement witness discovery, cross-client gossip, key rotation certificates, or a production trust registry.
- No result proves scientific truth, globally consistent observation, trusted time, or information existence without representation.

## Security interpretation

A signature quorum is not equivalent to an independent quorum. A governance-aware quorum can reject obvious concentration in the declared control inventory, but it cannot authenticate the truth of that inventory. Independence is partly a property of the organisations and infrastructure behind the cryptographic identities, not merely the number of signatures.

A useful future production design should require independently governed asymmetric keys, published and auditable witness control records, signed key-transition and revocation statements, and an explicit policy for unavailable or compromised domains. The trust registry itself must be resistant to unilateral rewriting.

## Next step

STEP-044 should model witness rotation, compromise time, revocation propagation, and historical checkpoint validity. It should answer whether a witness signature made before a later key compromise remains acceptable, what evidence establishes compromise time, and how clients converge on revocation state without one central revocation authority.

No external witnesses or providers were contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to `main` or deployment occurred.
