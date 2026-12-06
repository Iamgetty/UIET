# UIET-STEP-017 — The Non-Reducibility Challenge

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Analytical formal comparison; no ontology empirically established

## Abstract

STEP-016 showed that a minimal unified state containing identity aspects, information aspects, bindings, and transitions can be encoded as an entity-and-relationship model. STEP-017 strengthens the baseline rather than comparing UIET with a deliberately weak database analogy.

The baseline considered here permits entities, independently persistent relation-entities, role-labelled and n-ary relations, temporal states, transition rules, and modal or counterfactual conditions. This is a broad formal language. Under such a baseline, a finite or formally specified C1/C2 structure can ordinarily be represented by reifying its primitive relations and their roles. The encoding does not settle whether the represented relation is ontologically derivative or fundamental.

The challenge therefore yields a distinction between four kinds of difference: representational, mathematical, causal/empirical, and ontological/semantic. A difference in vocabulary or interpretation is not, by itself, a distinctive empirical prediction. To advance beyond the current formal fragment, UIET must specify a constraint or consequence that changes what can occur or be observed, not merely rename a primitive.

## 1. Purpose and scope

The purpose is to test whether C1 (relation-first) or C2 (unified structure) has demonstrated non-reducibility relative to a strong entity-first baseline.

This is not a proof that entity-first ontology is true. It is not a proof that UIET is false. It is a test of the current formal claims and of what would count as a genuine difference.

The comparison concerns formal expressibility and potential empirical discrimination. It does not determine ultimate metaphysical priority.

## 2. Strong entity-first baseline (E*)

A weak baseline might permit only two record types and a foreign key. That would make relation-first models look more novel than they are. The baseline E* is deliberately more general.

E* permits:

1. **Entities:** identity-like and information-like entities with domain-specific identity/equivalence criteria.
2. **Relation-entities:** relations may themselves be entities with independent identity and persistence conditions.
3. **Role structure:** a relation may have labelled roles, ordered arguments, typed endpoints, or arbitrary arity.
4. **Relations among relations:** relation-entities may participate in higher-order relations.
5. **Temporal state:** entities and relations may change, persist, begin, end, suspend, or be revoked over time.
6. **Transition rules:** state changes may be deterministic, stochastic, partial, or constrained.
7. **Modal conditions:** the model may express possible, necessary, counterfactual, and inaccessible states.
8. **Unbound entities:** an entity may exist without any current binding.
9. **Unbound information:** information entities may exist without current identity association.
10. **Identity criteria:** persistence need not be defined by a string identifier; it may be supplied by a domain-specific equivalence or continuity criterion.
11. **Unknown mechanisms:** the model may leave a mechanism unspecified while clearly marking it as an open parameter. This is not an explanation, but neither is it a unique deficiency of E*.

E* is an abstract formal baseline, not a claim that every conventional software database implements all these features.

## 3. C1 and C2 claims to be tested

### 3.1 C1 — Relation-first

C1 treats a relation as primitive and identity-like/information-like roles as distinguishable positions or poles within that relation.

Minimum commitments:
- relation is not merely an after-the-fact link between independently individuated endpoints;
- roles are distinguishable under stated criteria;
- relation identity and continuity have rules;
- role changes and binding changes have specified semantics.

A C1 proposal that only defines a relation record with two role fields has not yet established ontological priority. It has supplied a representational encoding.

### 3.2 C2 — Unified structure

C2 treats one underlying structure as fundamental, with identity-like and information-like aspects or projections.

Minimum commitments:
- define the structure's possible states;
- define identity and information projections;
- define when either aspect persists across a structural transition;
- allow or disallow absent, inactive, or unbound projections explicitly;
- state what observations or interventions differ because the structure is unified.

If the structure can be decomposed into a set of identity aspects, information aspects, binding aspects, and transition history without loss, the current formal description is encodable in E*.

## 4. Encoding challenge

Consider a C1 primitive relation r with two roles:

- role_I(r) = identity-like pole;
- role_X(r) = information-like pole.

E* can represent r as a relation-entity e_r with two role associations:

- has-role(e_r, identity, i);
- has-role(e_r, information, x).

It can represent relation continuity with an identity criterion for e_r and represent role evolution as transitions of the relation-entity.

Likewise, consider C2 state:

U_t = (I_t, X_t, B_t, H_t)

E* can represent each member of I_t and X_t as entities, each member of B_t as a relation-entity, and H_t as temporal/transition structure. If the C2 formalism has a primitive whole that is not decomposable, E* can represent that whole as an entity with projection relations. That encoding preserves the formal distinction that the whole is treated as primitive.

### 4.1 Encoding result

For the state and transition vocabulary specified in STEPs 014–016, no counterexample has been identified that E* cannot represent.

This is a result about the present formal fragment. It is not a theorem about every possible future UIET axiom system.

### 4.2 What the encoding does not prove

The encoding does not prove:
- that relations are ontologically derivative;
- that the whole is not fundamental;
- that all reality is composed of independently existing objects;
- that an ontological distinction is meaningless;
- or that a future UIET model cannot yield different predictions.

It shows that formal representability alone cannot establish ontological priority.

## 5. Candidate non-reducibility tests

A proposed C1/C2 distinction should pass at least one of the following tests.

### Test N1 — New state

Specify a well-formed state permitted by C1/C2 but forbidden by E*, while listing E*'s relevant axioms. The exclusion must not be created by artificially weakening E*.

**Current result:** No such state identified. E* permits unbound entities, persistent relation-entities, and higher-order structure.

### Test N2 — New transition

Specify a transition that C1/C2 permits and E* cannot represent under its declared transition rules.

**Current result:** No such transition identified. Creation, evolution, reassociation, suspension, revocation, and failed continuity are all representable in E*.

### Test N3 — Invariant unavailable to the baseline

Define an invariant that is essential to C1/C2, cannot be expressed in E*, and changes a state classification or transition outcome.

**Current result:** No such invariant identified. Identity continuity, content equivalence, and binding continuity are currently stipulated criteria and can be represented in E*.

### Test N4 — Distinct observable prediction

Specify an intervention and observation for which C1/C2 and E* predict different outcome distributions.

**Current result:** None specified. A claim that the relation persists independently is not yet a prediction until the model states how that persistence changes a possible observation.

### Test N5 — Causal difference

Specify a causal influence or constraint attributable to the unified/primitive relation that cannot be reproduced by the baseline's allowed state and causal variables.

**Current result:** None specified. No causal mechanism has been identified in the present formalization.

## 6. Three thought experiments and what they establish

### 6.1 The indistinguishable twins of content

Two distinct identities have exactly the same information content and the same currently observed history.

C1/C2 may assert that the identities remain distinct because their underlying relational structures differ. E* can also represent two distinct identity entities or two distinct relation-entities with identical content.

**Finding:** This does not distinguish the models. The unresolved question is what makes the two identity instances distinct in reality, not whether a formal language can label them separately.

### 6.2 The unbound information

An information aspect exists without an active identity association.

C1 may describe it as an information-like pole not currently participating in an active relation. C2 may describe it as an information projection without an active identity projection. E* can represent an information entity with no current binding.

**Finding:** This does not distinguish the models. It clarifies the distinction between existence and association.

### 6.3 The relation after endpoint loss

Suppose identity and information endpoints become inaccessible, but the relation is claimed to persist.

C1 may say the relation is primary. C2 may say the underlying structure persists while its projections are inaccessible. E* can represent an independently persistent relation-entity whose endpoint access is unavailable.

The models would differ only if they state different conditions for relation persistence or different consequences when endpoints are inaccessible.

**Finding:** Inaccessibility does not establish endpoint absence. Endpoint absence does not establish relation persistence. A claim that the relation exists without either endpoint is a stronger B2-style claim and needs its own coherent semantics.

## 7. Four categories of difference

Do not treat every difference as a scientific discovery.

| Difference type | Meaning | What would count |
|---|---|---|
| Representational | Different symbols or data structures | Same states and transitions encoded differently |
| Mathematical | Different formal consequences | A theorem, invariant, or permitted state differs under explicit axioms |
| Causal/empirical | Different observable outcomes | A controlled intervention produces different predicted distributions |
| Ontological/semantic | Different account of what is fundamental | A coherent interpretation, possibly empirically equivalent |

A semantic or ontological proposal may be philosophically meaningful even if it is empirically equivalent within a tested domain. It must not be advertised as an experimentally verified mechanism.

## 8. The unresolved continuity principle

A central candidate for UIET is that a relation or correspondence may persist through change without being reducible to a conventional record.

The phrase “persists through change” needs a criterion. Consider a sequence:

- at t1: identity I is associated with BLUE;
- at t2: identity I is associated with RED;
- at t3: identity I is associated with no active information;
- at t4: identity I is associated with GREEN.

What makes the t4 identity the same as the t1 identity?

Possible answers include:
1. A stable identifier or surviving representation.
2. A causal chain connecting successive states.
3. A primitive identity-continuity relation.
4. An invariant of a more fundamental structure.
5. A continuity rule defined by an observer or context.

Answers 1 and 2 may be conventional carriers or causal channels. Answers 3 and 4 are possible primitives but require axioms and consequences. Answer 5 requires a theory of observer/context dependence and must guard against hidden assignment leakage.

The current UIET formalization has not selected or justified one of these answers.

## 9. Information-theoretic boundary for recovery claims

Suppose a value A is independently randomized and the resolver's entire accessible state Z is independent of A. Then no resolver using only Z can obtain assignment-specific predictive information from those inputs. For a balanced four-valued assignment, forced guessing has chance accuracy 1/4.

This is a conditional result about the experimental setup. It does not show that every conceivable form of existence is impossible. It says that a successful recovery demonstration must identify what breaks the independence premise: an accessible variable, a causal influence, a surviving correlation, a leakage path, or a revised theory of what counts as the resolver's input.

If UIET proposes a correspondence that acts on a resolver without any accessible distinction or causal influence, it must explain how the proposed effect is defined and measured. Otherwise the claim is not operationally testable.

## 10. What would count as progress?

A future UIET model will count as a substantive formal advance only if it supplies at least one of:

- a non-reducible axiom with a clear semantic interpretation;
- a state or transition not representable in the explicitly stated baseline;
- a theorem that changes the baseline's consequences;
- a measurable prediction that differs under a controlled intervention;
- a well-defined mechanism for continuity that does not merely rename a hidden carrier.

If none is found, the honest conclusion is that C1/C2 provide an alternative ontological interpretation of the same formal structure in the tested domain. That may remain worth exploring, but it is not evidence for storage-independent existence.

## 11. Provisional conclusion

The strongest reasonable entity-first baseline can represent all states and transitions specified in STEPs 014–016, including persistent relations as first-class entities and higher-order relational structure.

No non-reducible state, transition, invariant, causal rule, or distinctive observable prediction has yet been identified for C1 or C2.

This is a bounded negative result: the present formal fragment has not demonstrated non-reducibility. It is not a disproof of all possible UIET models.

The next research step should stop expanding the vocabulary and instead attempt to construct a concrete counterexample to E*. If the counterexample cannot be constructed without weakening E* or merely changing interpretation, document the equivalence boundary and focus on a new causal/operational hypothesis.

## 12. Next step — UIET-STEP-018

Develop a **continuity without identity-label** challenge:

1. Define identity continuity without assuming the same stored identifier.
2. Define the causal/structural information, if any, that can justify the continuity judgment.
3. Construct cases where labels are exchanged, duplicated, removed, or reassigned.
4. Compare a causal-chain account, a primitive-continuity account, and a structure-invariant account.
5. Identify which observations could distinguish them.
6. Do not claim that label removal equals total information erasure.
7. Do not implement a new engine until the continuity criterion is sufficiently precise.

**No empirical evidence in this step establishes independent existence, a non-conventional substrate, or storage-free information.**
