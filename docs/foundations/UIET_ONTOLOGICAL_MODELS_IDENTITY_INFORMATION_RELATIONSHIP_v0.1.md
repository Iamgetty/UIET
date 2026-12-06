# UIET-STEP-014 — Ontological Models of Identity, Information, and Relationship

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Conceptual ontology and discriminating research programme; no ontology empirically established

## Abstract

STEP-010 separated identity, information value, relationship, and correspondence as analytical elements. STEP-012 classified candidate correspondence mechanisms. STEP-013 implemented a local synthetic challenge for conventional software controls. This document moves one level deeper: it asks whether identity and information are independently existing entities, or whether both are distinguishable aspects of a more fundamental relational structure.

Three broad ontological models are compared:

- **A — Entity-first:** identity and information are distinct entities; a relationship connects them.
- **B — Independently existing entities with independent relation:** identity, information, and their relationship can each have distinct existence conditions.
- **C — Relation-first / unified structure:** the relationship or underlying structure is ontologically primary; identity and information are roles, aspects, or projections within it.

These models are philosophical and theoretical proposals, not discoveries. They must not be confused with implementation architectures or claims that information exists without any information-bearing state. The central task is to derive precise differences, identify what observations could distinguish them, and state where empirical methods may be unable to decide between them.

## 1. Why an ontological step is needed

The earlier model used separate symbols for identity (i), information (x), relationship (r), and correspondence (c). That separation is useful for analysis, but notation does not prove that the world contains four independently existing things.

There are at least three possibilities:

1. The symbols refer to distinct entities, and relationships connect them.
2. The entities can exist independently, while a relationship has its own persistence or validity conditions.
3. The apparent entities are distinctions made within a more fundamental relational structure.

The third possibility cannot be dismissed merely because conventional databases represent identities and values as separate fields. Conversely, calling a relation “fundamental” does not explain how it behaves. It must make commitments that can be examined.

## 2. Terminology and formal vocabulary

Let:

- I be the domain of identity candidates.
- X be the domain of information contents or distinguishable information states.
- R be the domain of relationship candidates.
- t denote a time or stage.
- E(i,t) mean identity i exists at t.
- E(x,t) mean information x exists at t.
- E(r,t) mean relationship r exists at t.
- B(r,i,x,t) mean relationship r binds identity i to information x at t.
- A(i,t) mean identity i is addressable or recognizable at t.
- M(x,t) mean information x is manifested or observable at t.
- P(r,t) mean relationship r is permitted to be accessed at t.

These are bookkeeping predicates for comparing theories. They are not physical equations, and their use does not imply that identity or information is literally a database object.

### 2.1 Do not collapse the predicates

- Existence is not addressability.
- Addressability is not authorization.
- Authorization is not manifestation.
- Manifestation is not proof of persistence during the unobserved interval.
- A binding relation is not automatically a mechanism that preserves or retrieves its endpoints.

For example, an identity may exist but be unknown to a particular resolver; information may exist but not be manifested; a relationship may be valid while access is denied.

## 3. Model A — Entity-first ontology

### 3.1 Core claim

Identity and information are distinct entities. A relationship is established between them.

A simple representation is:

`E(i,t) \land E(x,t) \land E(r,t) \land B(r,i,x,t)`

The model permits identity to exist without an associated information value, and information to exist without being associated with a particular identity.

### 3.2 Consequences

- Identity can persist while its associated information changes.
- Information can be reassigned from one identity to another.
- A relationship can be suspended or revoked without necessarily destroying either endpoint.
- The theory must explain how the relationship is preserved or reconstructed across time.

### 3.3 Main explanatory burden

If identity and information are distinct, what establishes the correct binding? If a binding is itself represented or carried, Model A may reduce to a conventional representation or carrier model. If it is not, the model must specify what makes it persist and remain identity-specific.

### 3.4 Discriminating questions

- Can identity be independently detected when no information is bound to it?
- Can the same information be associated with two identities, and under what rules?
- Can the relationship change while both endpoints remain invariant?
- What evidence would distinguish a persistent relationship from a relationship reconstructed from a surviving carrier?

## 4. Model B — Independently existing entities and relationship

### 4.1 Core claim

Identity, information, and relationship are each granted distinct existence conditions. The relationship is not merely a temporary description made by an observer; it may persist as a distinct fact even when one or both endpoints are inaccessible.

A cautious formulation is:

`E(i,t) \land E(x,t) \land E(r,t)`

with binding validity separately expressed by `B(r,i,x,t)`. The model does not require all three to be observable at the same time.

### 4.2 Important ambiguity

“Relationship exists independently” can mean at least two different things:

- **B1 — Independently persistent relation:** the binding fact continues to hold when the endpoints are not observed or accessible.
- **B2 — Endpoint-independent relation:** the relation can exist even if its relata do not exist.

B1 is coherent as a persistence proposal, provided the identity and information are still well-defined. B2 is a much stronger claim: a relation with no relata may no longer be a relation between those relata. It may instead be a different entity or a structural possibility. UIET must not treat B1 and B2 as interchangeable.

### 4.3 Consequences

- A binding may remain valid while neither endpoint is being queried.
- The relationship may have its own lifecycle, including establishment, evolution, suspension, revocation, and restoration.
- Access to the relationship may be controlled separately from its existence.
- The model still owes an account of how a later resolver can identify the relevant relationship without hidden assignment-bearing information.

### 4.4 Main explanatory burden

What does the independent relationship consist in, and what makes it persist? If a relationship is a fact, how does that fact constrain a later observation? If it cannot constrain any observation or produce any difference, it may be empirically indistinguishable from a model in which no relationship persists.

## 5. Model C — Relation-first or unified-structure ontology

### 5.1 Core claim

Identity and information may not be fundamentally separate objects that are subsequently connected. Instead, a more fundamental structure may contain distinguishable identity-like and information-like aspects. The relationship is primary, or the complete structure is primary, and the familiar entities are identified through roles within it.

This is not the claim that a conventional database relation is the underlying reality. Nor is it sufficient to say “everything is connected”. The theory must define the structure and show what it explains that entity-first models do not.

### 5.2 Two variants

**C1 — Relation-first:** the relation is ontologically primary. Identity and information are defined as relata or roles within the relation. The relation is not an extra link added after two fully constituted entities; it partly constitutes what those entities are in this context.

**C2 — Unified-structure:** one underlying informational structure has distinguishable identity and content aspects. The aspects are analytically separable but are not necessarily independently existing substances. A change in one aspect may or may not alter the whole structure, depending on its rules.

C1 and C2 are related but not identical. C1 gives primacy to relationality; C2 gives primacy to a unified structure with multiple aspects.

### 5.3 Consequences that a serious version must specify

- **Identity individuation:** what makes one identity distinguishable from another within the structure?
- **Content individuation:** what makes one information value different from another?
- **Binding:** what makes an identity-role correspond to a particular content-role?
- **Persistence:** what remains invariant when the structure evolves?
- **Change:** can the identity aspect remain stable while the content aspect changes?
- **Multiplicity:** can one identity have multiple information associations, or one information value participate in multiple identity relations?
- **Revocation:** does revocation destroy the relation, change its status, or alter access to it?
- **Manifestation:** what conditions make an aspect observable without assuming observation creates the entire structure?

### 5.4 The circularity risk

A relation-first account can become circular if it says:
- the identity is whatever the relation identifies;
- the information is whatever the relation returns;
- the relation is whatever connects that identity to that information.

That merely renames the original problem. To avoid circularity, the model needs independent criteria for distinguishing identity-role, content-role, and relation-state, or a formal structure whose internal constraints generate those distinctions and yield testable consequences.

### 5.5 Main explanatory burden

What invariant structure preserves identity-specific distinction through change and non-observation? What observable prediction follows from relation-first ontology that an entity-first model with an appropriately rich relation cannot reproduce?

If no possible observation differs, the models may be empirically equivalent even if they differ philosophically.

## 6. Comparison of the three models

| Question | Model A: Entity-first | Model B: Independent relation | Model C: Relation-first / unified |
|---|---|---|---|
| Identity existence | Independent entity | Independent entity | Role/aspect or constituted entity |
| Information existence | Independent entity | Independent entity | Role/aspect or constituted entity |
| Relationship | Connects entities | Has its own persistence conditions | Ontologically primary or part of primary structure |
| Identity without binding | Allowed | Allowed | Depends on whether identity-role can be instantiated outside a relation |
| Information without binding | Allowed | Allowed | Depends on whether content-role can be instantiated outside a relation |
| Relationship when unobserved | Must be separately explained | May persist as an independent fact | Persistence is a property of the underlying relational structure |
| Key challenge | Explain binding continuity | Explain relation persistence and causal relevance | Avoid circularity and derive distinctive predictions |

The table compares conceptual commitments. It does not show that one model is true or that they are mutually exclusive in every possible formalization.

## 7. The six separation tests

The following are conceptual tests, not yet executable empirical experiments. Each must be translated into an operational domain before implementation.

### Test 1 — Identity without associated information

Construct or specify an identity i for which no information value is currently bound.

Question: does the identity remain a well-defined entity or role?

- Model A: yes, directly.
- Model B: yes, directly.
- Model C: possible only if identity can be individuated without an active binding, or if an identity-role can exist as an unbound structural potential.

### Test 2 — Information without associated identity

Specify information x that is not bound to any identity.

Question: does the content remain distinguishable?

- Model A: yes.
- Model B: yes.
- Model C: depends on whether content-aspect can be individuated outside a relation.

### Test 3 — Relationship without observation

Establish B(r,i,x,t1), then consider a period with no query or manifestation.

Question: what exactly is asserted to persist during the interval?

All three models can describe persistence. The difference is what is fundamental and what carries the persistence claim. Lack of observation alone does not demonstrate that the relationship survives.

### Test 4 — Change one aspect while preserving the others

Change x to x2 while attempting to preserve i and the continuity of the relevant relationship.

- Model A: replace or evolve the binding while retaining identity.
- Model B: relationship has a revision or evolution rule.
- Model C: the unified structure must explain how its content aspect changes while its identity aspect remains invariant.

### Test 5 — Exchange information between identities

Given i1↔x1 and i2↔x2, exchange the content associations.

Question: does identity remain stable while the content-role changes, and what records or invariants define the exchange?

A relation-first model must state whether this is a change of relation, a change within one structure, or a change of the identity/content roles themselves.

### Test 6 — Remove all identified assignment-bearing channels

Remove all known representations and candidate carriers within a declared experimental boundary, then query for independently randomized assignments.

This is the hardest empirical challenge. Correct retrieval would require extensive leakage challenges and independent replication. Failure would constrain the tested implementation, not disprove every possible ontology. Success would not establish M4 unless hidden channels and alternative explanations were addressed.

## 8. Logical independence versus causal mechanism

A critical distinction:

- **Logical independence:** a model allows E(i), E(x), or E(r) to vary separately in its definitions.
- **Ontological independence:** the model claims those things exist independently in reality.
- **Causal independence:** changing one has no causal effect on another under specified conditions.
- **Operational independence:** an experiment can manipulate or measure one without unintentionally changing the others.
- **Storage independence:** persistence does not depend on any information-bearing representation within a specified boundary.

These are not equivalent. For example, an identity and its associated information may be logically distinct but causally linked. A relation may be ontologically primary while its observable manifestation still depends on a physical carrier. A model that permits independent existence has not thereby demonstrated storage-independent existence.

## 9. What would count as progress?

A useful ontology should do more than offer a new vocabulary. It should:

1. define its primitives and derived concepts;
2. avoid circular definitions;
3. specify identity and content individuation;
4. explain relationship establishment and persistence;
5. define change, multiplicity, and revocation;
6. distinguish existence from observability and access;
7. produce at least one prediction that differs from a competing model, or explicitly acknowledge empirical equivalence;
8. state what observation would count against it.

If Model C cannot produce a distinctive prediction, it may remain a coherent philosophical interpretation without being experimentally distinguishable from Model A or B. That is a legitimate outcome, not a reason to invent evidence.

## 10. Provisional assessment

No model is selected as true.

- Model A is the clearest baseline and aligns with conventional entity-and-relation representations.
- Model B makes the stronger claim that the binding itself has persistence conditions distinct from observation and access.
- Model C opens the possibility that identity and information are not fundamental separate entities, but its explanatory value depends on a non-circular account of individuation and a distinctive consequence.

The most productive next task is to formalize C1 and C2 separately, construct counterexamples, and determine whether either yields predictions unavailable to a sufficiently general entity-first model.

## 11. Next research step

**UIET-STEP-015 — Formal Consistency and Counterexample Review**

Proposed work:

1. Define a minimal formal vocabulary for C1 relation-first and C2 unified-structure.
2. Construct examples where identity persists while content changes.
3. Construct examples where content persists while identity association changes.
4. Test whether either model can represent unbound identity and unbound information without contradiction.
5. Test whether a relation can be said to exist without its relata, and distinguish this from a potential or uninstantiated relation.
6. Identify counterexamples that expose circularity, hidden storage assumptions, or untestable claims.
7. Compare expressive power and empirical predictions against Model A and Model B.

No new code should be written until these definitions produce a clear computational or empirical distinction. The synthetic challenge remains a control harness only. UIET-EXP-001 primary trials remain blocked.

## 12. Conclusion

UIET now has three distinct ontological directions to investigate: separate entities connected by a relation, independently persistent entities and relation, and a relation or unified structure from which identity and information distinctions arise.

The third direction is conceptually important, but it is not yet an explanation. Its success depends on showing how identity and information become distinguishable within the proposed structure, how that structure persists and changes, and what it predicts that other models do not.

**No empirical evidence in this step establishes independent existence, storage-free information, or a relation-first substrate.**
