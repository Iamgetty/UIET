# UIET-STEP-022 — Chained Binary Regeneration

**Version:** 0.1  
**Date:** 2026-12-06  
**Status:** Executable conventional comparison model; no storage-independent mechanism demonstrated.

## 1. Research question

Can each new binary manifestation be generated directly from the preceding binary manifestation, rather than decoding the original information and re-encoding that value from scratch?

This is a stronger test of the user's proposed continuity-through-transformation idea. It asks whether the information can be recovered from the latest manifestation even when historical manifestations are not retained.

## 2. Competing implementations

### DBE-R: re-encode from recovered value (STEP-021)

At each tick:
1. Decode the current representation to the original information.
2. Generate a new generation-specific nonce.
3. Encode the original information again.
4. Replace the current representation.

The transformation path passes through the recovered information value on every tick.

### DBE-C: chained regeneration (this step)

At each tick:
1. Take the current binary representation itself.
2. Apply a reversible keyed transformation.
3. Replace it with the successor representation.
4. Do not retain the preceding representation in the model.

To recover the original, reverse the chain from the current representation to generation zero.

For key (k), seed (s), and generation-specific stream (G(k,s,n)):

[
B_{n+1}=B_n\oplus G(k,s,n+1)
]

Because XOR is self-inverse:

[
B_n=B_{n+1}\oplus G(k,s,n+1)
]

The original is recovered by applying the inverse transformations in descending generation order.

## 3. Implementation

Added:
- `src/uiet/chained_binary.py`
- `tests/test_chained_binary.py`

The model stores one active representation, a key, a nonce seed, generation counter, identity, and transformation code. It rotates logical location labels. It derives each successor from the previous representation directly. The prior representation is replaced, not retained as history by the model.

The implementation reuses the STEP-021 HMAC-derived XOR stream helper. This is a research teaching construction, not authenticated encryption and not suitable for protecting real data.

## 4. Invariants under test

- Identity remains constant.
- Generation increments by one per logical tick.
- Each tested successor representation differs from its predecessor.
- Exact original bytes are recovered after each tick.
- Only one active representation is retained by the model.
- Logical location label changes in a cycle.
- Snapshots are detached immutable records.

## 5. What this model does and does not show

It shows that a reversible chain can replace each preceding representation while preserving recoverability from the current representation plus the declared transformation dependencies.

It does **not** show that the information is independent of storage or carriers. The current representation is still present. The key and seed encode the transformation rule; the generation counter determines how many inverse steps to perform; the identity and object state remain conventional program state. The complete continuity mechanism is therefore not removed.

The location values are logical labels, not physically separate nodes. A tick is an explicit method call, not a real-time millisecond scheduler.

## 6. Critical comparison

| Question | STEP-021 re-encoding | STEP-022 chained regeneration |
|---|---|---|
| Successor derived from | Recovered original value | Previous representation |
| Historical representations retained | No | No |
| Recovery operation | One decode | Reverse all transformations |
| Key/seed required | Yes | Yes |
| Generation state required | Current nonce/generation | Generation count |
| Fixed physical location eliminated | No | No |
| Carrier-free existence shown | No | No |

The chain does not eliminate continuity state. It changes its form and concentrates the recovery burden in the key, seed, generation count, and current representation. Long chains also introduce a growing recovery cost proportional to the number of generations.

## 7. Destructive-intervention questions

The next tests should independently remove:
1. Current representation — expected recovery failure.
2. Key — expected recovery failure.
3. Nonce seed — expected recovery failure.
4. Generation count — exact reverse-chain length becomes unknown.
5. Identity label — value bytes may still be recoverable, but identity-specific addressing is no longer established.

These interventions must be run in isolated copies so that the baseline remains intact. A successful recovery after removing one component must trigger a search for hidden copies, caches, process state, deterministic derivation inputs, and alternate channels.

## 8. Interpretation and next step

A chain of reversible transformations is still conventional computation. Its value for UIET is diagnostic: it demonstrates that the latest representation can be sufficient when paired with a compact set of transformation dependencies, without retaining every historical representation.

The next step should build a controlled continuity-dependency ablation harness comparing STEP-021 and STEP-022. It should report which components are necessary for exact recovery and separately test identity-specific addressing. It must not claim storage independence merely because old representations have been discarded.

No primary blinded experiment is authorized by this step. UIET-EXP-001 remains subject to its previously recorded isolation, leakage-audit, pre-registration, analysis-validation, and independent-review requirements.
