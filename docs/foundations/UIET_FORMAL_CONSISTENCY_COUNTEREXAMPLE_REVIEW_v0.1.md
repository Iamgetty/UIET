# UIET-STEP-015 — Formal Consistency and Counterexample Review of Relation-First Models

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Analytical review; no ontology empirically established

## Abstract

STEP-014 introduced Model C as two related proposals: C1, relation-first ontology, and C2, unified-structure ontology. This review tests their conceptual consistency using minimal definitions, counterexamples, and boundary cases. The aim is not to prove a metaphysical model but to expose hidden assumptions before implementation.

The principal finding is that “relation-first” and “unified structure” are not yet complete theories. They can be made more precise, but they face different obligations. A relation-first model must define how a relation individuates its relata without circularity. A unified-structure model must define stable identity and information aspects, and explain their continuity through structural change. Both must distinguish an inactive or unbound aspect from a non-existent aspect.

## 1. Review questions

1. Can C1 define identity and information without presupposing fully formed independent entities?
2. Can C2 represent identity-like and information-like aspects without treating them as ordinary fields in disguise?
3. Can either model represent an identity with no current information binding?
4. Can either represent information with no current identity binding?
5. Can a relationship persist without observation, and what makes it the same relationship over time?
6. Can information change while identity remains invariant?
7. Can two identities remain distinct if their observable content is identical?
8. Does either model generate a prediction unavailable to a sufficiently general entity-first model?

## 2. Minimal formal sketches

These are conceptual structures, not physical equations.

### 2.1 C1 — Relation-first

Let a primitive relation be `r`. The relation has two distinguished roles:

- `role_I(r)`: the identity-like pole;
- `role_X(r)`: the information-like pole.

The model treats the relation as primitive; the roles are individuated through the structure of `r`, rather than being fully specified entities that are connected afterward.

**Necessary constraints:**
- The two roles must be distinguishable.
- A role must have criteria for persistence across changes.
- The relation must support more than one possible identity and information configuration if the theory permits multiple identities and values.
- The definition cannot be “identity is whatever role_I identifies” with no independent structural criteria. That would be circular.

**Open problem:** If the relation is the only primitive, what distinguishes two relations that have identical observable consequences? If nothing does, they may be the same relation for the theory's purposes. If a hidden identifier distinguishes them, that identifier requires explanation.

### 2.2 C2 — Unified structure

Let `u_t` denote an underlying structure at stage `t`. Define two projections:

- `π_I(u_t)`: the identity-like aspect;
- `π_X(u_t)`: the information-like aspect.

A unified structure can change while one projection remains invariant:

`π_I(u_t) = π_I(u_{t+1})`

while:

`π_X(u_t) ≠ π_X(u_{t+1})`

This expresses the desired possibility that identity remains stable while associated information changes. It does not explain what makes the identity projection stable; that requires an invariant or transition rule.

**Necessary constraints:**
- Define the space of possible structures.
- Define what counts as the same structure across stages.
- Define the projections without reducing them to an ordinary stored record.
- Define allowed transitions and invariants.
- Define whether the projections can be absent, undefined, inactive, or unbound.

**Open problem:** If `u_t` contains all assignment-specific distinctions, it may be an information-bearing carrier. C2 is not automatically storage-independent merely because it calls the carrier a unified structure.

## 3. Counterexample review

### Counterexample 1 — Circular individuation

Suppose C1 says:
- identity is the first pole of a relation;
- information is the second pole;
- the relation is the connection between those poles.

If no structural rule distinguishes the poles, swapping their labels changes nothing. The theory has not explained why one pole is identity-like and the other information-like.

**Required repair:** define asymmetry, role constraints, or an invariant that distinguishes the poles. If the distinction is arbitrary, acknowledge that the labels are interpretive rather than ontologically privileged.

### Counterexample 2 — Two indistinguishable identities

Suppose two identities have exactly the same currently observable information and the same observable history.

Can the model still say they are distinct?

- C1 needs distinct relational individuation conditions.
- C2 needs distinct identity projections or some invariant that differentiates the structures.

If the only difference is an unobserved token, label, or hidden marker, the model has reintroduced a carrier. That may be acceptable, but it is not an explanation of carrier-independent identity.

**Required repair:** state whether identity is primitive, structurally individuated, or only distinguishable through observable consequences. Do not claim distinctness without a criterion.

### Counterexample 3 — Identity persists, information changes

At stage t1, identity I is associated with BLUE. At t2, the same identity is associated with RED.

C1 must explain what persists in the relation and what changes in its information-like pole. C2 must define an invariant identity projection while the information projection changes.

If the entire structure is replaced at t2 with no continuity criterion, “same identity” is merely asserted. If the structure is wholly unchanged, the information change has not been represented.

**Required repair:** specify a transition rule and a continuity invariant that is neither an unexamined label nor a hidden conventional mapping.

### Counterexample 4 — Information persists, identity association changes

At t1, information BLUE is associated with I1. At t2, BLUE is associated with I2.

A model must distinguish:
- the persistence of content BLUE;
- the end or change of the first binding;
- the establishment of the second binding.

If the content is defined only as a role within one relation, it may be unclear what it means for the same content to participate in a different relation.

**Required repair:** define content identity across relations, or explicitly deny that content has cross-relational identity.

### Counterexample 5 — An identity without an active information binding

Suppose an identity remains, but no information is currently associated with it.

- Entity-first Model A permits this directly.
- C1 can permit an identity-role with no active content binding only if it specifies whether that role is a degenerate relation, an unbound relational capacity, or an independently persisting identity.
- C2 can permit an identity projection with no active content projection, but must explain whether the structure remains complete and what makes the identity projection distinguishable.

**Required repair:** distinguish “no information currently bound” from “no information aspect can exist” and from “identity does not exist”.

### Counterexample 6 — Information without an active identity binding

Suppose content X exists but is not associated with any identity.

- Model A permits this.
- C1 must explain whether X can exist outside a relation or only as an unbound content-role.
- C2 must explain whether the information projection can be instantiated without an identity projection.

**Required repair:** define unbound content and avoid treating lack of an identity association as lack of information existence.

### Counterexample 7 — Relation without relata

The phrase “a relationship exists without either endpoint” is ambiguous.

If the endpoints are absent, the relation may instead be:
- a possible relation that has not been instantiated;
- a rule or capacity for a future binding;
- a relation whose endpoints are inaccessible but still defined;
- a primitive structure that internally contains two roles.

These are not equivalent.

**Provisional result:** B1 (a binding persists while endpoints are unobserved or inaccessible) is conceptually different from B2 (a relation exists without its relata). C1 should not claim B2 merely because it treats relations as primitive.

### Counterexample 8 — Total loss of every known distinction

Suppose identity and information assignments are independently randomized. Every identified assignment-bearing representation and candidate carrier is removed within a declared boundary. A resolver receives only an identity token.

If the assignment remains independent of everything accessible to the resolver, no model can obtain assignment-specific predictive advantage from those inputs alone. A claim that C1 or C2 can do so must identify what differs in its causal or ontological commitments.

**Required repair:** state whether the proposed structure is assumed to be accessible to the resolver, whether it influences the resolver, and what measurable consequence follows. If it has no causal or observable consequence, this experiment cannot test its existence.

## 4. Consistency matrix

| Requirement | C1 relation-first | C2 unified structure |
|---|---|---|
| Distinguish identity from information | Must define two structurally distinct poles | Must define two distinct projections/aspects |
| Two identities with same content | Needs relation individuation criteria | Needs distinct identity invariants |
| Identity survives content change | Relation transition/invariant required | Identity projection invariant required |
| Content survives reassociation | Cross-relation content identity required | Content projection identity across structures required |
| Unbound identity | Needs unbound role or degenerate relation | Needs identity-only/inactive projection state |
| Unbound information | Needs unbound content role | Needs content-only/inactive projection state |
| Relation without endpoints | Must distinguish potential from instantiated relation | Must specify whether aspects are internal roles |
| No hidden carrier | Must define causal influence without smuggling in a carrier | Must show why the unified structure is not merely a renamed carrier |
| Distinctive empirical prediction | Not yet specified | Not yet specified |

## 5. A possible minimal structural grammar

The following is a candidate vocabulary for later formal work:

- **Structure:** a proposed whole within which distinctions are defined.
- **Aspect:** a distinguishable role or projection of a structure.
- **Identity criterion:** the rule for deciding whether an identity-aspect at t2 is continuous with one at t1.
- **Content criterion:** the rule for deciding whether information at t2 is the same content as information at t1.
- **Binding condition:** the rule that determines which identity-aspect and content-aspect are associated.
- **Transition:** a permitted change from one structural state to another.
- **Invariant:** a property preserved under a specified class of transitions.
- **Manifestation condition:** the condition under which an aspect becomes observable.
- **Access condition:** the permission governing who may inspect or use a manifestation.

This grammar is deliberately neutral. It can describe C1 or C2 without assuming either is true.

## 6. Empirical equivalence and underdetermination

An ontology may be conceptually different yet produce exactly the same observable predictions as another ontology.

If C1 or C2 can be translated into an entity-first model without loss of any prediction, the models may be formally equivalent for the domain under study. That does not prove their metaphysical meanings are identical. It means the available experiment cannot choose between them.

To claim an empirical advantage, C1 or C2 must provide at least one:
- distinct observable prediction;
- different response to a controlled intervention;
- different constraint on possible state transitions;
- or independently testable invariant.

A statement that the structure “exists beyond observation” is not by itself a discriminating prediction.

## 7. Provisional assessment

1. C1 can be formulated coherently as a relation-primitive framework, but it must define how its two roles are distinguished and how relations are individuated.
2. C2 can be formulated coherently as a unified state with identity-like and information-like projections, but it must specify invariants and transition rules.
3. Both can represent identity persistence and information change in principle, but neither has yet supplied a non-circular continuity rule.
4. Neither currently has a distinctive empirical prediction.
5. Neither has demonstrated independence from information-bearing state or storage.
6. The relation-without-relata question should be split into inaccessible endpoints, uninstantiated potential, and genuinely endpoint-independent existence.

## 8. Next step — UIET-STEP-016

Before implementing C1 or C2, develop a small formal state-transition model that explicitly represents:
- two distinct identities with identical content;
- one identity with no active content binding;
- one content value with no active identity binding;
- content evolution under a stable identity criterion;
- content reassociation across identities;
- relation suspension and revocation;
- a transition that fails because identity continuity cannot be established.

The model should be executable only after its state semantics are specified. It must be compared against the existing entity-first lifecycle implementation to identify whether it adds expressive power or merely renames existing state.

Do not claim that a successful formal model establishes a non-conventional substrate. It would demonstrate only that the proposed ontology is internally representable under its definitions.

## 9. Conclusion

C1 and C2 survive as possible conceptual frameworks, but neither is complete. Their central challenge is individuation: how identity, information, and relationship are distinguished, and what remains invariant when one aspect changes.

The most important safeguard is to avoid converting “underlying structure” into a label for an unexplained hidden record. A genuine theoretical advance must provide a clearer account, a non-circular formalization, and eventually a prediction that can fail.

**No empirical evidence in this step establishes relation-first ontology, unified informational structure, independent existence, or storage-free information.**
