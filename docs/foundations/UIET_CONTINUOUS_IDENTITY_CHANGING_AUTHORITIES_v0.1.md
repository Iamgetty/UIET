# UIET STEP-052 — Continuous Identity Across Changing Authorities v0.1

## Research question

What evidence, if any, allows a declared identity to be treated as continuous while peer keys, governing trust roots, authority, and information representations change?

STEP-052 keeps three propositions separate:

1. **Cryptographic continuity:** signatures authenticate a transition statement under keys selected by a validated authority history.
2. **Identity continuity:** a declared identity identifier is explicitly carried across a transition, with predecessor authorization and successor-key confirmation. This is a protocol-level continuity rule, not proof of metaphysical or real-world identity.
3. **Information lineage:** explicit predecessor and successor content digests plus a transformation claim describe a representation change. Digests authenticate references to byte sequences; they do not establish semantic equivalence or truth.

These dimensions are independently reported. A valid signature does not establish information lineage. Matching information digests do not establish identity. A stable identity label does not establish either.

## Implemented model

Added `src/uiet/identity_continuity.py`.

Transition kinds:
- `KEY_ROTATION`: preserves peer ID and requires exactly one-step key-epoch advancement.
- `AUTHORITY_SUCCESSION`: requires predecessor authority authorization and a separate signature from the successor authority's root key at its declared epoch.
- `IDENTITY_REAFFIRMATION`: records reaffirmation without assuming a key rotation.
- `INFORMATION_TRANSFORMATION`: requires predecessor/successor SHA-256 digests and a declared transformation claim.

Every transition payload binds:
- identity ID and sequence;
- predecessor event digest;
- authority ID, root epoch, and root key ID;
- predecessor and successor peer IDs, key IDs, epochs, and public keys;
- optional successor-authority coordinates;
- optional information predecessor/successor digests and transformation claim.

The predecessor key signs the transition, the successor key confirms possession, and the selected authority root signs the same canonical payload. Authority succession adds a signature from the successor authority's selected root member. Root history is replay-validated and the exact recorded epoch/key member is used for verification.

The append operation independently re-verifies the transition rather than trusting caller-supplied status flags. It enforces sequential event numbers and predecessor digests and does not silently switch identity IDs.

## Critical interpretation

This is an authenticated transition ledger, not a discovery of an independent identity substrate. The identity ID is an explicit protocol assertion. A signature establishes control of the corresponding private key for the signed payload under the configured key assumptions. It does not prove that the same person, organization, device, or abstract entity persists.

Information lineage is deliberately conservative. A transformation claim plus two digests documents declared input/output representations; it does not prove that the transformation preserved meaning. Semantic equivalence needs a separately specified and tested criterion.

Authority succession is not inferred from recency, matching names, or possession of a new root. It requires both the predecessor authority's signature and successor authority root authorization. Conflicting histories remain a governance problem; this module does not choose a winning branch.

## Tests

Added `tests/test_identity_continuity.py` covering:
- three-signature key transition verification;
- wrong authority root, predecessor signature tampering, and successor confirmation tampering;
- binding to exact root epoch and key ID;
- peer identity and key-epoch constraints;
- independent information-lineage reporting;
- incomplete transformation evidence;
- registry sequence and predecessor enforcement;
- private-key/credential correspondence.

## Limitations and next work

- No real-world identity proof, legal authority discovery, signer independence, or Sybil resistance.
- No durable or rollback-resistant registry, external transparency anchoring, trusted time, or network gossip.
- No automatic synchronization with STEP-048 TrustStore or STEP-051 credential issuance/revocation.
- Authority histories and genesis policies remain supplied trust inputs.
- Information digests describe exact bytes, not meaning.
- No proof of storage-independent information existence, exhaustive channel absence, or scientific truth.
- The model does not resolve a disputed identity succession or authority fork; it preserves evidence and returns explicit failure states.

## Decision

STEP-053 should test whether identity continuity can be represented without relying on a stable identity label as the decisive criterion. It should compare (a) explicit authorized transitions, (b) independent relational evidence, and (c) intentionally ambiguous/forked histories. Any proposed invariant must make a discriminating prediction beyond the current cryptographic ledger.
