# UIET-STEP-019 — Continuity Logic and the Branching Challenge

**Date:** 6 December 2026  
**Type:** Formal-conceptual analysis; candidate axioms and countermodels  
**Status:** Documented; no continuity ontology empirically established

## Abstract

This step distinguishes numerical identity from temporal continuity and examines whether continuity should obey the same logical properties as equality. It defines a directed, time-indexed continuity relation between subject-stages, then tests reflexivity, symmetry, transitivity, uniqueness, branching, and convergence.

The central result is that a single undifferentiated relation called “continuity” is too ambiguous. Numerical identity, direct transition, historical lineage, and evidential similarity have different logical properties. A relation can be directed and branching without implying that one numerically identical entity has become two. Conversely, if continuity is asserted to mean numerical identity, classical identity logic imposes strict constraints that rule out two distinct successors both being numerically identical to one predecessor.

This analysis gives UIET a sharper vocabulary and a set of countermodels. It does not establish a new ontology or storage-independent identity mechanism.

## 1. Research question

What logical properties should govern the claim that an identity at one time continues into an identity at a later time?

The previous step identified causal-chain, primitive-continuity, and structural-invariant accounts. Before implementing any of them, this step asks whether their proposed continuity relation is:

- numerical identity across time;
- a direct identity-preserving transition;
- membership in one historical lineage;
- a similarity or correspondence relation;
- or a primitive relation with its own axioms.

These meanings cannot safely share one symbol without qualification.

## 2. Distinguish four relations

Let a subject-stage be a subject considered at a particular time. Let (a@t_0) and (b@t_1) denote stages, with (t_0 < t_1).

### 2.1 Numerical identity — (=)

(a@t_0 = b@t_1) says that both presentations are one and the same entity, not merely connected or similar.

Under classical identity logic, equality is:
- reflexive: (a=a);
- symmetric: if (a=b), then (b=a);
- transitive: if (a=b) and (b=c), then (a=c);
- substitutive: identical entities can be substituted in contexts that respect identity.

If two later entities are distinct, they cannot both be numerically identical to one earlier entity. Otherwise transitivity and symmetry would imply that the two later entities are identical to each other.

### 2.2 Direct continuity — (D)

(D(a@t_0,b@t_1)) says there is a direct identity-preserving transition from one stage to another.

This relation is temporally directed:
- it ordinarily applies only when (t_0 < t_1);
- it need not be reflexive;
- it need not be symmetric;
- it may be non-transitive if the relation means one immediate transition rather than any multi-step path.

A direct transition relation should not be mistaken for equality.

### 2.3 Lineage or historical reachability — (L)

(L(a@t_0,b@t_n)) says there is a chain of permitted continuity transitions connecting the stages.

If lineage is defined as the transitive closure of direct continuity, then:
[
D(a,b) land D(b,c) Rightarrow L(a,c)
]

Lineage may branch and converge. It therefore need not be one-to-one. But a branching lineage is not, by itself, proof that one numerical entity has split into two numerically identical entities.

### 2.4 Similarity or evidential correspondence — (S)

(S(a@t_0,b@t_1)) says the stages share selected features or evidence.

Similarity may be reflexive and symmetric, but it is not generally transitive. Two subjects can each resemble a third in different respects without resembling one another. Similarity is evidence that may support a continuity judgment; it is not numerical identity.

## 3. Axioms and their proper domains

| Property | Numerical identity (=) | Direct continuity (D) | Lineage (L) | Similarity (S) |
|---|---|---|---|---|
| Reflexive | Yes | Usually no across distinct times | Depends on whether zero-length paths count | Often, if defined that way |
| Symmetric | Yes | No; time-directed | No; time-directed | Often, but not always |
| Transitive | Yes | Not necessarily | Yes, if defined as path reachability | Not generally |
| One-to-one | Yes, for identity matching | Not necessarily | Not necessarily | Not necessarily |
| Branching | No, for numerical identity | Possible as multiple transitions | Possible | Possible |
| Convergence | No, if it identifies distinct entities | Possible as multiple incoming transitions | Possible | Possible |

This table is not a claim that all theories must adopt one convention. It identifies the consequences of choosing each relation's meaning.

## 4. Countermodel A — A simple temporal chain

Let stages (a_0, a_1, a_2) occur at successive times, with direct transitions:
[
D(a_0,a_1), quad D(a_1,a_2)
]

If D means immediate transition, (D(a_0,a_2)) need not hold. But the lineage relation holds:
[
L(a_0,a_2)
]

This countermodel shows why transitivity should not be demanded of a direct-transition relation. Transitivity belongs to its path closure if that is how lineage is defined.

## 5. Countermodel B — Branching

Let one earlier stage (a_0) have two distinct later successors (b_1) and (b_2):
[
D(a_0,b_1), quad D(a_0,b_2), quad b_1 
e b_2
]

This is logically coherent if D denotes causal or historical continuity. Both successors can belong to the lineage of (a_0).

It is not coherent to add both:
[
a_0=b_1 quad 	ext{and} quad a_0=b_2
]
while retaining (b_1 
e b_2) and classical identity logic. By symmetry and transitivity, those claims entail (b_1=b_2).

**Finding:** Branching is compatible with lineage continuity, but not with a claim that one classical numerical identity is simultaneously identical to two distinct successors.

A theory may reject classical identity, propose a different logic, or say that only one successor retains numerical identity. Each option is a substantive commitment and must be stated explicitly.

## 6. Countermodel C — Convergence

Let two earlier stages (a_0) and (c_0) connect to one later stage (b_1):
[
D(a_0,b_1), quad D(c_0,b_1), quad a_0 
e c_0
]

This is coherent for causal influence, information inheritance, or lineage. It does not mean that the two earlier entities were numerically identical.

If D is intended to mean strict identity-preserving continuation, convergence raises a different problem: which predecessor, if either, is the same entity as the successor? The answer cannot be inferred from the graph alone.

## 7. Countermodel D — Similarity without continuity

Let two distinct subjects (p) and (q) share every measured characteristic in an experiment:
[
S(p,q)
]

The subjects may still be distinct. If the model identifies them solely because their measured characteristics match, it confuses observational indistinguishability with numerical identity.

This is especially important for UIET: two identities with identical information values must remain distinguishable in the theory if the theory claims they are distinct. Any distinguishing criterion must be specified, and its information-bearing role must be audited in an experiment.

## 8. Primitive continuity and alternative logics

A UIET proposal might claim that continuity is more fundamental than classical equality. This is a possible philosophical direction, but it cannot simply discard equality's properties without consequences.

It must specify:

1. Which inference rules of classical identity are retained?
2. Which rules are rejected or replaced?
3. What does “same identity” mean under the revised logic?
4. How are contradictions, duplication, and substitution handled?
5. What observable or mathematical consequence differs from the classical baseline?

A non-classical logic is not automatically a new account of identity. It becomes useful when its semantics are explicit and it yields consistent, discriminating consequences.

A paraconsistent or many-valued formalism, for example, might represent conflicting continuity claims without trivializing the whole theory. But that would model uncertainty or inconsistency in judgments unless UIET separately explains why the underlying identity itself behaves non-classically.

## 9. Candidate UIET axiom families

These are alternative research options, not axioms adopted by the project.

### Family Q1 — Classical identity with directed lineage

- Numerical identity remains classical.
- Direct continuity is temporally directed.
- Lineage is the transitive closure of direct continuity.
- Branching and convergence are permitted for lineage.
- Lineage does not entail numerical identity.

This is internally conservative and likely representable by conventional graph/state models. It provides a clear baseline but does not yet add UIET-specific explanatory power.

### Family Q2 — Unique identity continuation

- Each identity-stage has at most one numerical-identity successor.
- Direct transitions preserve identity only when a uniqueness condition is satisfied.
- Branching creates successor entities or competing candidates, not multiple numerical continuations of one entity.
- A selection rule must identify the continuing successor or declare identity indeterminate.

This is stronger than Q1 but requires a principled selection criterion. It may fit some ordinary persistence accounts.

### Family Q3 — Primitive identity continuity

- Continuity is a primitive relation, not reducible to labels, observed properties, or the specified causal graph.
- The relation has explicitly declared temporal and logical axioms.
- Its semantics must resolve branching and convergence.
- It must produce at least one consequence not already implied by Q1/Q2, or be acknowledged as an alternative interpretation without a distinct empirical prediction.

Q3 is the most UIET-distinctive proposal, but it carries the greatest explanatory burden. “Primitive” cannot serve as a substitute for semantics.

## 10. What this step establishes

The analysis yields several logical conclusions:

1. Numerical identity and temporal continuity are not interchangeable.
2. Reflexivity, symmetry, and transitivity apply straightforwardly to equality, but not automatically to a directed transition relation.
3. Transitive lineage can be defined as reachability even when direct transitions are not transitive.
4. Branching and convergence are coherent for causal or historical lineage.
5. Branching cannot make two distinct successors both numerically identical to one predecessor under classical identity.
6. Similarity and shared content do not establish identity.
7. A primitive continuity relation is possible as a formal postulate, but its semantics and discriminating consequences remain unspecified.

These are results of logical analysis, not empirical discoveries about the nature of existence.

## 11. Non-reducibility test

For UIET to advance beyond the conventional baseline, Q3 or another candidate must produce at least one of:

- a consistent axiom set with a non-classical but interpretable identity consequence;
- a continuity case that cannot be represented by the baseline's entities, directed transitions, and lineage graph;
- a theorem that changes what can be inferred about identity persistence;
- a measurable prediction that differs under a controlled intervention;
- a principled resolution of branching that does not merely introduce a hidden identifier or arbitrary selection rule.

If every candidate can be translated into a directed graph with ordinary identity and lineage semantics, the current formal proposal is representationally reducible in that domain.

## 12. Decision and next step

UIET-STEP-020 should construct a small formal model of Q1, Q2, and Q3 and test:
- consistency of the declared axioms;
- branching and convergence countermodels;
- whether transitivity is attached to direct continuity or lineage;
- whether a unique successor rule can be applied without hidden identity evidence;
- whether Q3 proves anything not already derivable in Q1/Q2.

Only after those tests should an executable prototype be written. The prototype would test formal consequences, not establish a metaphysical substrate.

## 13. Limitations and non-claims

This is a conceptual and formal analysis. No proof assistant, software implementation, or empirical experiment was used. The relation symbols are abstract. The conclusions depend on classical identity logic unless an alternative is explicitly defined. No evidence is provided for identity continuity without information-bearing state, and no primary UIET-EXP-001 trial has been run or authorized.
