# UIET STEP-055 — Relational persistence without conventional records

**Version:** 0.1  
**Status:** Software model implemented; CI verification pending  
**Research branch:** `research/phase-1-core-model`

## Research question

Can a relationship preserve distinguishability and continuity without itself becoming another information-bearing representation, database record, key, resolver, or equivalent dependency?

This step separates five claims that are often conflated:

1. **Relationship existence:** a relation is asserted between endpoints.
2. **Addressability:** the relation identifies which existing endpoint is to be contacted.
3. **Payload recovery:** the associated information can be reproduced exactly.
4. **Semantic correspondence:** an independently specified criterion says two payloads correspond in meaning.
5. **Persistence of the relation:** the relation itself remains available across the tested transition.

A successful address lookup is not equivalent to payload recovery. A surviving relation is not, by itself, evidence that its target's information survives.

## Three candidate cases

### A. Link-only relation

A relation connects an identity-stage reference to an already-existing payload reference. It can make the target addressable. Unless it also contains the payload or invokes another recovery mechanism, it cannot reconstruct the target's contents.

This is a meaningful relational function, but it does not yet escape conventional representation: the endpoint reference and the relation are information-bearing state.

### B. Information-bearing relation

The relation carries payload bytes or an encoding sufficient to distinguish/reconstruct a value. It can support recovery, but the relation is itself a representation carrying the relevant information. Calling it a relationship does not change that dependency.

### C. Proposed independent correspondence

A relation is hypothesized to preserve correspondence without an identifiable payload, key, resolver, index, causal trace, or other information-bearing state. This is not established merely because the relation is opaque, difficult to locate, or described using a new term.

To qualify as a distinct mechanism, it must specify:
- what remains invariant while ordinary representations change;
- how two competing payload assignments remain distinguishable;
- what observation would differ from a conventional record/resolver model;
- how hidden channels and evaluator leakage are excluded;
- what result would falsify the proposal.

## Executable model

Added `src/uiet/relational_persistence.py`.

- `RelationState` represents a relation, its source, one or more targets, and optional payload bytes.
- `RelationEvidence` declares a recovery mechanism, dependency inventory, resolver/key references, verification claims, and contradiction.
- `assess_relational_persistence` classifies the relation while reporting addressability, exact payload recovery, payload-bearing status, dependencies, and limitations separately.

The evaluator distinguishes link-only addressability, unresolved links, relation-carried payload, external resolver dependence, key dependence, other dependencies, unverified recovery claims, missing dependencies, ambiguous targets, indeterminacy, and contradiction.

A claimed exact recovery is accepted by this software model only when the evidence names a mechanism, declares a complete dependency inventory, marks recovery verified, and every declared dependency is supplied as available. This is still conditional on caller-supplied evidence; the evaluator does not independently execute or authenticate the recovery mechanism.

## Test matrix

Added `tests/test_relational_persistence.py` with 17 tests:

- link-only relation can address but not recover payload;
- unresolved link cannot select an unknown target;
- payload carried by relation is explicitly information-bearing;
- external resolver, key, and other dependencies are distinguished;
- missing dependencies block recovery;
- removing one declared dependency blocks recovery;
- incomplete or unverified recovery claims remain unverified;
- multiple targets remain ambiguous;
- contradiction overrides positive claims;
- evidence must bind the exact relation;
- duplicate endpoints and empty payloads are rejected;
- an unverified recovery claim does not upgrade a link into payload recovery.

## Findings and interpretation

The model exposes a sharp boundary:

`identity -> relation -> payload reference`

can provide **addressability**, while:

`identity -> relation containing payload/decoder state`

can provide **recovery**, but only because the relation or its dependencies carry the distinctions needed for recovery.

This does not rule out a different informational primitive. It specifies the burden of proof for one: the proposed mechanism must distinguish competing assignments after all ordinary and non-ordinary candidate dependencies are controlled, and must make a prediction not already made by a record, index, resolver, key, causal trace, or reconstruction process.

If Daniel is associated with BLUE and David with RED, and all surviving states are indistinguishable under the tested boundary, the model must not arbitrarily return BLUE for Daniel and RED for David. The correct result is unresolved/indeterminate. This is a constraint on exact retrieval, not proof that conventional physical storage is the only possible substrate.

## Limitations

- The model is a software classification framework, not an ontological proof.
- Dependency inventories are declared, not guaranteed exhaustive.
- The evaluator trusts the supplied `exact_recovery_verified` assertion; it does not independently perform the inverse operation.
- The current model treats a relation-carried byte payload as recoverable bytes; it does not establish that those bytes are truthful or semantically correct.
- Addressability does not establish persistence of the target payload.
- No total-erasure recovery, hidden-channel exclusion, independent substrate, or storage-independent information existence is demonstrated.
- No primary blinded experiment was run.

## Next research direction

STEP-056 should convert the conceptual distinction into an adversarial distinguishability challenge: generate two independently assigned identity-to-payload mappings, expose only the candidate surviving relation/dependency state to a separately blinded evaluator, then ablate declared and discovered channels. The experiment must be preregistered, leakage-audited, and independently reviewed before any primary trial is authorized.

No primary assignments or trials were generated or executed. No merge to `main` or deployment occurred.
