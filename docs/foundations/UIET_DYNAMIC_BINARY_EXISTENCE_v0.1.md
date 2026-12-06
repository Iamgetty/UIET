# UIET-STEP-021 — Dynamic Binary Existence: Persistence Through Continuous Transformation

**Version:** 0.1  
**Date:** 2026-12-06  
**Status:** Research specification and conventional reference prototype; no storage-independent mechanism demonstrated.

## 1. Research question

Can an identity-associated information value remain continuous while its binary representation is repeatedly regenerated, its manifestation/location changes, and each prior representation is replaced?

The user's proposal is broader than a faster database or a moving file. It questions whether persistence must mean that a fixed spatial location continuously contains an unchanged representation. UIET will investigate that question without assuming that a changing representation eliminates the need for an information-bearing mechanism.

## 2. Working hypothesis

**Dynamic Binary Existence (DBE)** is the provisional name for the hypothesis that information may maintain identity-associated continuity through successive binary manifestations even though no one manifestation or location remains fixed.

For identity (i), information value (x), and discrete millisecond index (n), define:

- (I): identity domain;
- (X): information-value domain;
- (B_n): binary manifestation at step (n);
- (L_n): location or manifestation domain;
- (C_n): correspondence relation between identity and current manifestation;
- (K_n): any transformation/decoding state;
- (M_n): manifestation event.

The desired behaviour is:

[
B_{n+1} \ne B_n, \qquad L_{n+1} \ne L_n
]

while the identity-associated information remains continuous:

[
\operatorname{Recover}(B_n,K_n,C_n)=x
]

This equation is a specification target, not an explanation. The research burden is to identify what (K_n) and (C_n) are, whether they are independent of conventional carriers, and how they survive transitions.

A more ambitious version would not preserve a fixed decoding key or mapping. It would require a transition rule that generates each next manifestation while maintaining correct identity-specific correspondence. That stronger version is not implemented here.

## 3. Four simultaneous dimensions

The proposal contains four separable processes:

1. **Transformation:** the bit pattern changes.
2. **Relocation:** the active manifestation changes location.
3. **Replacement/regeneration:** the prior active representation is superseded by a new one.
4. **Identity continuity:** the same identity remains associated with the same information value across steps.

These processes must be measured independently. A new ciphertext at a new address does not by itself show that information exists independently of storage.

## 4. Conventional baseline implemented in this step

Added `src/uiet/dynamic_binary.py` and `tests/test_dynamic_binary.py`.

The reference model:
- advances one logical millisecond per explicit `tick()` call;
- decodes the current representation;
- derives a new nonce for the next generation;
- re-encodes the same information using an HMAC-SHA256-derived XOR stream;
- changes a logical location label in a six-location cycle;
- replaces the current immutable snapshot;
- keeps the identity label constant.

The implementation intentionally exposes its conventional dependencies: the current ciphertext, nonce, key, identity-to-current-state object reference, and code implementing the transformation. The logical locations are labels, not separate physical storage nodes. The model is a control for representation turnover, not a proposed final UIET architecture.

## 5. Invariants and measurable outputs

For every successful tick:

- generation increments by exactly one;
- identity remains unchanged;
- decoded information remains byte-for-byte equal to the initial value;
- binary representation changes;
- logical location advances;
- only the latest snapshot is held as active state by the model.

Record at each step: generation, representation digest, bit length, location label, decode success, and timing measured by an external harness. Do not log secret keys or plaintext in a real security experiment.

## 6. What this prototype establishes

If its tests pass, it establishes only that ordinary software can repeatedly re-encode a value, rotate a logical location label, replace the active representation, and recover the original bytes while conventional decoding state remains available.

It does **not** establish:
- storage-free or carrier-free information;
- a new physical substrate;
- identity persistence independent of a software object or key;
- actual movement between physical machines or storage devices;
- a real-time one-millisecond scheduling guarantee;
- resistance to an administrator or memory inspector;
- recovery after removal of all representations and correspondence state.

## 7. The critical bridge problem

The strongest UIET version cannot simply say that (C_n) preserves correspondence. If (C_n) contains the identity-to-value assignment, it may itself be the storage-like carrier under a different name.

For each candidate mechanism, ask:

1. What distinguishes two identities with different information values?
2. What survives from step (n) to step (n+1)?
3. If the old binary representation is destroyed, what determines the new representation?
4. Is the transition deterministic, stochastic, or externally conditioned?
5. Where is the transformation state, and can it be removed or independently audited?
6. Can two otherwise indistinguishable identities be addressed correctly?
7. What observation would distinguish this mechanism from conventional dynamic encoding?

The research must allow the answer “not yet specified” rather than silently inserting an identifier, seed, key, log, or hidden context.

## 8. Candidate model families

| Model | Description | Current status |
|---|---|---|
| DBE-C1: dynamic conventional carrier | Ciphertext changes; key and current state remain | Implemented as baseline |
| DBE-C2: distributed turnover | Representation moves across independently controlled nodes | Not implemented |
| DBE-C3: chained regeneration | Each new manifestation derives from prior state through an explicit transition relation | Specification needed |
| DBE-C4: identity-associated correspondence | Identity-to-information correspondence is proposed to persist independently of the current representation | Hypothesis only |
| DBE-C0: no surviving distinction | No assignment-bearing state or relation remains | Negative control to design |

## 9. Proposed experimental sequence

### EXP-021-A — Millisecond-step baseline
Run the conventional reference model for a predeclared number of ticks. Verify changing representations, location labels, stable identity, and exact recovery. Measure actual execution intervals; do not assume each call took one millisecond.

### EXP-021-B — Representation destruction
After each transition, overwrite or discard the prior representation in a controlled environment. Verify that the current representation alone plus declared key/nonce state is sufficient for recovery. Audit copies, logs, caches, crash dumps, and process memory.

### EXP-021-C — Correspondence removal
Remove one candidate correspondence component at a time (key, nonce, identity map, transition state, prior-state link). Record whether recovery fails and whether any alternative channel remains.

### EXP-021-D — Identity-specific blind challenge
Only after independent evaluator/SUT trust domains, leakage audit, pre-registration, analysis validation, and independent review: assign random values to opaque identities, withhold the assignment key, and test whether the proposed mechanism can recover them after the declared conventional state is removed. Primary UIET-EXP-001 remains blocked until its existing readiness criteria are satisfied.

## 10. Falsification and interpretation

- If recovery fails when a declared key or correspondence state is removed, that implementation depends on that state.
- If recovery succeeds, search for undeclared copies, side channels, shared context, operator leakage, deterministic seeds, and evaluator leakage before interpreting the result.
- If a model makes no prediction that differs from conventional dynamic encoding, it is not yet empirically distinguishable from that baseline.
- Above-chance recovery is an observation requiring replication and independent investigation, not immediate proof of a new substrate.
- Failure of this implementation does not falsify every possible UIET ontology; it falsifies or limits only the tested mechanism and boundary.

## 11. Next engineering step

Implement a transition-chain comparator in which each generation is derived from the previous generation, then compare it with the re-encode-from-decoded-value baseline. Add explicit deletion and state-removal interventions. Keep the evaluator key outside the system-under-test boundary. Do not run the primary blinded trial or merge this research branch into `main` without the required approvals.

## 12. Conclusion

UIET now has a concrete, testable baseline for the user's proposal that binary representation, location, and manifestation all change at millisecond-scale logical steps. The baseline makes the conventional continuity carrier visible. The central unresolved research question remains whether any identity-associated continuity mechanism can be specified and experimentally distinguished without simply relocating or renaming the information-bearing state.


## 13. Cryptographic implementation caveat

The HMAC-derived XOR stream is a compact deterministic teaching mechanism for producing changing byte strings. It is not a vetted authenticated-encryption construction, provides no ciphertext integrity by itself, and must not be used to protect real user data. A production security implementation would require a reviewed AEAD scheme, nonce lifecycle guarantees, key management, and independent cryptographic review. Those engineering controls would still constitute conventional information-bearing dependencies and would not establish the stronger UIET hypothesis.
