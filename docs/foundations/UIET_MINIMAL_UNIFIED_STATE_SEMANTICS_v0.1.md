# UIET-STEP-016 — Minimal State Semantics for Unified and Relation-First Models

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Formal specification and representational comparison; no ontology empirically established

## Abstract

This step defines a minimal state vocabulary for the relation-first (C1) and unified-structure (C2) proposals and compares it with the existing entity-first lifecycle model. It deliberately asks whether the new ontology adds formal expressive power, rather than assuming that a new vocabulary represents a new kind of existence.

The minimal state has identity aspects, information aspects, and binding aspects. It supports unbound identities, unbound information, identical content associated with distinct identities, content evolution, reassociation, suspension, and revocation. A continuity rule is stated explicitly rather than inferred from a repeated label.

The main result is a representational warning: if a unified structure can be completely decomposed into identity aspects, information aspects, binding aspects, and their transition rules, then its state description can be encoded as an entity-and-relation model. This does not prove that the ontologies are metaphysically identical. It shows that the current formalization has not yet demonstrated additional expressive or empirical power. A future C1/C2 proposal must identify a non-decomposable invariant or a prediction that cannot be reproduced by the entity-first baseline.

## 1. Scope and non-claims

This step specifies a formal state model for comparing ontologies. It does not identify a physical substrate, implement storage-independent information, or claim that a relation exists independently of all information-bearing state.

The words “structure”, “aspect”, and “projection” are formal terms in this document. They do not imply a physical object, field, energy, dimension, or medium.

No empirical trial was run. No primary UIET-EXP-001 assignments were generated.

## 2. Minimal state vocabulary

At a stage t, define a candidate unified state:

`U_t = (I_t, X_t, B_t, H_t)`

where:

- `I_t` is a set of identity aspects;
- `X_t` is a set of information aspects;
- `B_t` is a set of binding aspects;
- `H_t` is a transition/history description used by this formal model.

An identity aspect `i ∈ I_t` has an identity-continuity criterion. An information aspect `x ∈ X_t` has a content-equivalence criterion. A binding aspect `b ∈ B_t` refers to an identity aspect and an information aspect and has a status.

The state is a mathematical description. It is not assumed to be stored as a tuple in any real system.

### 2.1 Identity aspects

An identity aspect is a distinguishable subject-role in the model. Its continuity cannot be defined solely as “the same ID string appears again”, because that would make the label itself the unexplained continuity carrier.

For this version, identity continuity is a primitive equivalence relation `≈I_t` supplied by the model's transition semantics. A transition from `i_t` to `i_{t+1}` preserves identity only when the declared continuity rule relates them.

This is intentionally incomplete: a future theory must explain or operationalize the rule rather than simply assume it.

### 2.2 Information aspects

An information aspect represents a distinguishable content value. Content equality `≈X` is defined by a declared equivalence rule for the domain.

For the synthetic examples in this specification, BLUE equals BLUE and differs from RED, GREEN, and GOLD. This is a stipulated test vocabulary, not a theory of information's fundamental nature.

### 2.3 Binding aspects

A binding is a stateful association between one identity aspect and one information aspect. It has one of three statuses:

- ACTIVE
- SUSPENDED
- REVOKED

Only ACTIVE bindings are manifestable in this model. SUSPENDED bindings remain represented but are not manifestable. REVOKED bindings are terminal in this version.

A binding's existence, validity, and accessibility are distinct:
- represented binding: included in the formal state;
- valid binding: its transition/status rules permit it to count as current;
- accessible binding: a caller is permitted to request manifestation.

The distinction prevents access denial from being mistaken for non-existence.

## 3. State constraints

A well-formed state satisfies:

1. Each identity aspect is distinguishable under the declared identity criterion.
2. Each information aspect is distinguishable under the declared content criterion.
3. Every binding references an identity aspect and an information aspect in the state.
4. A binding has exactly one identity endpoint and one information endpoint in this minimal model.
5. Multiple identities may be associated with content-equivalent information aspects.
6. An identity may have zero active bindings.
7. Information may have zero active identity bindings.
8. More than one binding per identity is permitted only if the model's multiplicity policy explicitly allows it; this version allows multiple bindings.
9. Revoked bindings cannot be reinstated or evolved.
10. No state transition silently treats an inaccessible endpoint as a non-existent endpoint.

The one-to-one endpoint rule applies to each binding, not globally: the same identity or information aspect may participate in multiple bindings.

## 4. Transition semantics

A transition is a partial function:

`T : U_t × Operation → U_{t+1} ∪ {REJECT}`

The transition is partial because not every operation is valid in every state.

### 4.1 Create an identity aspect

Add a new identity aspect that is distinct under the declared identity criterion. It has no required information binding.

Expected result: identity exists in the formal state; its active-binding set may be empty.

### 4.2 Create an information aspect

Add a distinguishable information aspect. It need not be associated with an identity.

Expected result: information exists in the formal state; its active-binding set may be empty.

### 4.3 Bind identity and information

Create a new ACTIVE binding between an existing identity aspect and an existing information aspect.

Expected result: both aspects remain distinct; the binding is a new state element. This is an explicit binding operation, not evidence of a non-representational correspondence.

### 4.4 Evolve content while preserving identity

Replace the information aspect associated with a binding, or transition its content according to the domain's content-equivalence rule. Preserve identity continuity only if the identity continuity criterion is satisfied.

Expected result: identity continuity is asserted by a declared rule; content changes; binding continuity is separately specified.

This model distinguishes:
- same binding with a new revision;
- old binding terminated and a new binding created;
- one persistent higher-order structure whose content aspect changes.

These alternatives must not be silently conflated.

### 4.5 Reassociate information

End or suspend the binding between identity I1 and information X, then create a binding between identity I2 and X (or a content-equivalent information aspect).

Expected result: content equivalence can persist while the identity association changes. The first and second binding histories remain distinguishable.

### 4.6 Suspend, reinstate, and revoke

- ACTIVE → SUSPENDED is allowed.
- SUSPENDED → ACTIVE is allowed in this version.
- ACTIVE → REVOKED is allowed.
- SUSPENDED → REVOKED is allowed.
- REVOKED → ACTIVE is rejected.
- REVOKED → SUSPENDED is rejected.

Suspension changes manifestation eligibility, not necessarily the existence of the identity or information aspects. Revocation terminates the binding's active validity; it does not automatically delete either endpoint.

## 5. Continuity is a rule, not a label

The model requires three distinct continuity judgments:

- **Identity continuity:** whether an identity aspect at t2 is the same identity as at t1 under the declared identity criterion.
- **Content continuity:** whether an information aspect at t2 is content-equivalent to one at t1.
- **Binding continuity:** whether the binding at t2 is the same binding as at t1 under a declared relation-continuity criterion.

These judgments can vary independently.

Example:
- Identity I persists.
- Content changes from BLUE to RED.
- The binding may either persist with a new revision or terminate and be replaced.

A system that simply retains the same identifier has demonstrated identifier continuity in its representation, not an explanation of identity continuity in the world.

## 6. Required counterexample states

### Case A — Two distinct identities with identical content

Let I1 and I2 be distinct under the identity criterion. Let X1 and X2 be content-equivalent BLUE aspects.

Bindings:
- B1 = (I1, X1, ACTIVE)
- B2 = (I2, X2, ACTIVE)

The model permits identical content without collapsing the identities. Their distinction depends on the identity criterion, not their content values.

### Case B — Identity without active information binding

Let I3 exist and let no ACTIVE binding reference I3.

This is a valid state. It does not imply that I3 is unobservable, nor that it has never had a binding. Historical bindings may be suspended or revoked.

### Case C — Information without active identity binding

Let X3 exist and let no ACTIVE binding reference X3.

This is a valid state. The information aspect is not deleted merely because no current identity association exists.

### Case D — Stable identity, changed content

At t1, B1 associates I1 with BLUE. At t2, the declared identity criterion relates I1(t1) to I1(t2), while content is RED.

The model can express this. It cannot yet explain why the identity criterion is valid.

### Case E — Same content, changed identity association

At t1, I1 is bound to BLUE. At t2, that binding is revoked or ended and I2 is bound to content-equivalent BLUE.

Content equivalence is preserved; identity and binding continuity are not.

### Case F — Failed identity continuity

If no declared identity-continuity rule relates an identity aspect at t1 to the candidate aspect at t2, the transition must return REJECT or create a new identity. It must not claim persistence by reusing a human-readable label.

## 7. Comparison with entity-first representation

The existing STEP-011 lifecycle engine represents:
- identity records;
- information values inside relationship records;
- relationship records with identity references and statuses;
- transition events.

The proposed unified state U_t contains:
- identity aspects;
- information aspects;
- binding aspects;
- transition/history information.

There is a straightforward representational translation:

- each identity aspect can be represented as an entity record;
- each information aspect can be represented as an entity/value record;
- each binding aspect can be represented as a relationship record;
- transition rules can be represented as lifecycle operations.

Conversely, a conventional entity-and-relation state can be grouped into a tuple called U_t.

Therefore, under the current definitions, C2 is representationally encodable as an entity-first model. The same is true of a C1 model whose primitive relation exposes stable identity and information roles and whose complete state can be represented as those roles plus relation state.

**Important qualification:** representational encodability does not prove metaphysical equivalence. Two ontologies can interpret the same formal structure differently. It does show that the current C1/C2 formalization has not yet demonstrated additional formal expressive power.

## 8. What would make C1 or C2 genuinely different?

At least one of the following would be required:

1. A primitive or invariant that cannot be reduced to the current identity/content/binding decomposition without loss.
2. A transition possible in C1/C2 but impossible in the entity-first baseline under clearly stated baseline axioms.
3. A measurable prediction that differs between C1/C2 and the baseline.
4. A principled account of continuity that is not merely a persistent identifier, stored relation, hidden carrier, or assumed identity criterion.
5. A well-defined causal or observational consequence of the proposed structure.

Merely saying that the whole is “more fundamental” does not satisfy these requirements.

## 9. Formal and empirical limits

The model's predicates and transitions are stipulations. They demonstrate that a conceptual state space can express the listed cases. They do not establish that reality contains such a structure.

No claim is made that:
- a relation persists without any substrate;
- information exists without any information-bearing state;
- an identity can be recovered after all distinguishing information is removed;
- the structure can be queried without a causal channel;
- or an unobservable structure is empirically established.

The conditional information constraint from STEP-010 still applies to resolver experiments: if an independently randomized assignment is independent of every variable accessible to a resolver, the resolver has no assignment-specific predictive advantage from those inputs. A new ontology must state what accessible variable or causal influence changes that condition.

## 10. Provisional result

The minimal C1/C2 state semantics can express the required edge cases:
- identical content across distinct identities;
- identity without active binding;
- information without active identity binding;
- content evolution under a declared identity criterion;
- reassociation;
- suspension and revocation;
- failed continuity when no criterion is satisfied.

However, these capabilities are also expressible in the existing entity-first lifecycle model. No additional expressive power or distinctive prediction has been established.

This is a substantive negative result about the current formalization, not a disproof of UIET's broader hypothesis. It narrows the next task: discover and define a genuinely non-reducible invariant or revise the claim to a philosophical interpretation that is empirically equivalent in the present domain.

## 11. Next step — UIET-STEP-017

Do not build another lifecycle engine that merely renames entities and relations.

The next research task should be a **non-reducibility challenge**:
1. State the strongest reasonable entity-first baseline axioms.
2. State C1 and C2 axioms independently of their implementation vocabulary.
3. Search for a state or transition C1/C2 can represent but the baseline cannot.
4. If no such example is found, document the equivalence for the tested formal fragment.
5. If a difference is found, identify whether it is mathematical, causal, observational, or only semantic.
6. Only then decide whether code, simulation, or a new experiment is justified.

**No empirical evidence in this step establishes independent existence, a non-conventional substrate, or storage-free information.**
