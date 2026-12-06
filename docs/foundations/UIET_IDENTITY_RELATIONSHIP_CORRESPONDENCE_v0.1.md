# UIET Foundational Model v0.1 — Identity, Relationship, and Correspondence

**Date:** 6 December 2026  
**Research step:** UIET-STEP-010  
**Status:** Formalization proposal; not an empirical finding

## Abstract

This document separates three candidate elements in the Unified Information Existence Theory (UIET) research programme: identity, identity–information relationship, and correspondence. The purpose is to prevent the terms from being treated as interchangeable and to identify what each would need to explain for information to remain addressable across a period in which ordinary representations are unavailable.

The document does not assume that a relationship is a storage object, nor does it assume that a non-conventional relationship has been demonstrated. It defines competing models, temporal conditions, observable consequences, and experiments that could distinguish them.

## 1. Research question

Can an identity remain distinguishable, an identity–information relationship remain valid, and a correspondence between identity and information remain usable under different conditions of continuity?

The narrower question is:

> If an identity is presented after an interval and after declared information representations have been removed, what, if anything, makes the correct associated information distinguishable from alternative values?

This question must be answered without treating a label, identifier, relation, field, key, seed, or external reference as harmless merely because it is not called storage.

## 2. Vocabulary

Let:

- (i) denote an identity.
- (x) denote an information value.
- (r) denote a proposed relationship between an identity and an information value.
- (c) denote a correspondence rule or condition by which an identity can be associated with a value.
- (t) denote time or an ordered experimental stage.
- (q) denote a query or manifestation request.
- (y) denote the response produced by a system.

These are abstract variables, not claims that the entities are physical objects or that the symbols describe a known physical substrate.

### 2.1 Identity

An identity is a distinguishable referent. It answers: **which subject is being addressed?**

Identity is not the same thing as a name string, account row, public identifier, or authentication credential. Those may be representations or methods of identifying a referent, but the conceptual identity and the representation used to refer to it should not be conflated.

Operationally, an experiment must specify how an identity is presented and how two presentations are judged to refer to the same identity.

### 2.2 Information value

An information value is the particular distinction being associated with an identity. In the initial experiments, values such as BLUE and RED are symbolic labels. They are intentionally arbitrary and independently randomized so that identity labels cannot predict the value.

### 2.3 Identity–information relationship

A relationship is the proposed association between an identity and a value. It answers: **which value is associated with this identity?**

The relationship is conceptually distinct from both endpoints. If the value changes while the identity remains the same, the relationship may persist while its target changes. If the identity remains while the relationship is removed, the identity may still be recognized but no longer have an associated value.

Calling this relationship independent does not establish that it can persist without a representation. That is a hypothesis to investigate.

### 2.4 Correspondence

Correspondence is the condition or mechanism by which a later query for identity (i) is correctly matched to its associated value (x).

It answers: **why does this query resolve to this value rather than another?**

Correspondence may be:
- explicitly represented;
- reconstructed from surviving information;
- maintained by an external service or environment;
- established by a proposed non-conventional relation;
- absent, in which case the system should not be expected to return the correct value above chance.

A correspondence rule is not automatically independent of storage. Its dependencies must be identified.

### 2.5 Manifestation

Manifestation is the production of an observable response (y) under a query (q). It is not synonymous with existence, association, retrieval, or authorization.

A system can fail to manifest a value even if a relationship exists, for example because the query is invalid or access is denied. Conversely, a system can output the correct value through a conventional surviving channel without demonstrating independent existence.

## 3. Three continuity questions

The framework separates three propositions.

### P-I — Identity continuity

The same identity remains distinguishable across two stages:

[
I(i,t_0) sim I(i,t_1)
]

Here (sim) means that the experimental identity criterion judges the two presentations to refer to the same identity. This is an operational equivalence, not a claim of metaphysical identity.

### P-R — Relationship continuity

The relationship between identity (i) and value (x) remains valid across two stages:

[
R(i,x,t_0) Rightarrow R(i,x,t_1)
]

This proposition must specify whether the relationship is unchanged, revised, suspended, revoked, or replaced. A changed value is not evidence that the original relationship persisted unchanged.

### P-C — Correspondence continuity

A later query for identity (i) continues to resolve to the correct value (x):

[
C(i,t_1)=x
]

This is the most directly observable proposition. It does not, by itself, tell us whether identity, relationship, or correspondence persisted, or which mechanism caused the output.

**Important:** P-I does not logically entail P-R. P-R does not automatically entail P-C. P-C does not prove P-I or P-R because a separate lookup channel could produce the same response.

## 4. Competing models

These models are alternatives for investigation, not established descriptions of reality.

### Model A — Representation-dependent relationship

The identity, relationship, and value are maintained by one or more representations within a declared system boundary.

- Identity recognition depends on an identifier or representation.
- The association is encoded in a record, structure, key, or other state.
- A query resolves by reading or computing from that state.
- Removing every relevant representation removes the tested correspondence.

This is the conventional baseline. It includes databases, distributed stores, caches, cryptographic structures, and other mechanisms even if they are not presented as a traditional database.

### Model B — Independently persistent relationship

The identity and information value are conceptually distinct, while their relationship is proposed to persist independently of the conventional representations inventoried by the experiment.

- The relationship is not defined as a database row or equivalent record.
- A query can, under specified conditions, recover the associated value.
- The model must state what preserves the relationship and what could break it.
- It must predict observations that differ from Model A.

The term “independently persistent” remains incomplete until the model identifies an operational mechanism or a set of discriminating predictions. Merely asserting that the relationship remains is not an explanation.

### Model C — Independent correspondence

The identity and value need not contain one another, and the relationship need not be represented as a conventional mapping. A correspondence condition is proposed to permit the correct value to be manifested when the identity is queried.

This model places the explanatory burden on correspondence:
- What establishes it?
- What preserves it?
- What makes it specific to one identity rather than another?
- How can it be changed, revoked, or destroyed?
- What observation would show that it is absent?

If correspondence is carried by any surviving variable, service, physical state, environmental condition, observer memory, or hidden input, that carrier is part of the causal explanation and must be disclosed. The model may still be non-conventional, but it would not demonstrate absence of all information-bearing state.

### Model D — No surviving correspondence

After assignment and all causally relevant information about the assignment have been removed from the system and its accessible environment, a later query has no basis for selecting the originally assigned value.

For two independently randomized values with equal probability, a system forced to choose BLUE or RED has a 50% chance expectation. An abstention policy can reduce incorrect confident answers but cannot create information about the hidden assignment.

This is the null model for a two-value randomized experiment.

## 5. The distinction between existence and recoverability

The project must not define existence as successful retrieval. These are separate claims:

1. **Existence claim:** a value or informational entity exists.
2. **Association claim:** a value is related to an identity.
3. **Continuity claim:** the entity or relationship persists over an interval.
4. **Correspondence claim:** a later query can correctly address the associated value.
5. **Manifestation claim:** a value becomes observable in response to a query.
6. **Access claim:** the requester is permitted to observe or use it.

A failure to retrieve does not logically prove non-existence. It may indicate failed recognition, unavailable correspondence, denied authorization, a broken interface, or absence of the proposed entity. Likewise, successful retrieval does not prove independent existence; conventional persistence may explain it.

## 6. A conditional information constraint

Consider an experiment in which an evaluator independently assigns one of two values to each opaque identity token. The assignment is generated after the system-under-test (SUT) has been fixed, and the SUT receives no assignment key.

Let (A) be the random assignment and (Z) represent all information available to the SUT at query time, including its internal state, inputs, environment, external services, operator knowledge, and any causal descendants of the assignment.

If (A) is independent of (Z), then the SUT has no statistical information about the assignment:

[
P(Amid Z)=P(A)
]

For balanced binary assignments, no strategy using only (Z) can achieve expected accuracy above 0.5 on a forced binary choice. This is a conditional statement about independence and the defined experiment, not a declaration that all possible forms of existence are impossible.

The decisive empirical question is therefore whether the claimed system can demonstrate a reproducible correspondence that cannot be explained by information about the assignment entering (Z) through an unrecognized channel.

If a proposed UIET mechanism predicts above-chance performance despite the evaluator's randomized assignment, it must explain how the identity-specific correspondence is established without the SUT receiving the assignment or a correlated signal through the declared boundary. If it cannot specify this, the claim is not yet operationally testable.

## 7. What counts as a surviving representation?

For this research, “representation” is a neutral term for any state or signal that can carry a distinction relevant to the assignment. It is not limited to a file, database, memory cell, or conventional storage device.

A boundary inventory should consider:
- direct records and replicas;
- keys, hashes, indexes, seeds, and token-generation state;
- process memory, swap, snapshots, core dumps, and caches;
- logs, telemetry, traces, backups, and build artifacts;
- network services, external APIs, DNS, and remote storage;
- operator knowledge, notes, and accidental human signaling;
- timing, ordering, metadata, and output side channels;
- physical and environmental variables within the experiment's causal boundary;
- learned model parameters, training examples, and pre-existing correlations.

The inventory is always relative to a declared boundary. A finite audit can support “no known channel was found within the audited boundary,” not the absolute statement “no information-bearing state exists anywhere.”

## 8. Discriminating experimental programme

The next experiments should be staged and should not be conflated with the primary 400-trial UIET-EXP-001 test.

### EXP-010-A — Identity without association

Create a test identity but do not assign an information value. Verify whether the identity can be recognized without any value being manifested. This tests the software-level distinction between identity and association.

### EXP-010-B — Association lifecycle

Create an identity and associate a randomized value. Independently intervene on the value and on the relationship:
- change the value while retaining the identity;
- revoke the relationship while retaining the identity;
- create a new relationship for the same identity;
- create a second identity with a different independently randomized value.

Record which properties remain invariant and which change.

### EXP-010-C — Correspondence challenge

Present opaque identity tokens and ask for the associated value after controlled process restarts and conventional-state removals. Include:
- positive persistence controls;
- memory-only controls;
- no-state controls;
- reconstruction controls;
- leakage challenges;
- blinded evaluation.

This remains a conventional-channel experiment unless and until the boundary and custody conditions are independently reviewed.

### EXP-010-D — Independent replication

A second team receives the protocol and software without access to the evaluator's assignment key. It independently builds the SUT environment, performs the boundary audit, and attempts replication.

## 9. Predictions and falsification

A useful model must risk being wrong.

| Model | Predicted observation | Evidence against the model |
|---|---|---|
| A — Representation-dependent | Recovery tracks the presence of relevant conventional state | Reproducible recovery after a complete, independently audited removal of every proposed carrier, with leakage alternatives excluded |
| B — Persistent relationship | Relationship-specific correspondence survives declared conventional representation removal | Results are fully explained by an undisclosed surviving representation, or no mechanism/prediction distinguishes it from A |
| C — Independent correspondence | Identity query continues to select its assigned value under specified conditions without assignment leakage | Performance falls to the null expectation, or a conventional correlated channel explains the result |
| D — No surviving correspondence | No above-chance discrimination when assignment is independent of all SUT-accessible information | Independently replicated above-chance performance after a credible boundary audit and leakage challenge |

A result against one implementation does not automatically falsify every possible version of UIET. Conversely, an unfalsifiable version is not an experimentally useful model.

## 10. Current conclusions

1. Identity, relationship, and correspondence are distinct conceptual roles.
2. Their continuity conditions must be tested separately.
3. Successful manifestation is not sufficient evidence for independent existence.
4. A relationship cannot be called storage-independent merely by renaming its representation.
5. A claim of correct recovery after random assignment requires a causal explanation for the identity-specific distinction.
6. The current repository code tests conventional software behaviours and protocol controls only.
7. No experiment has yet demonstrated an independent informational substrate or storage-independent correspondence.

## 11. Next research decisions

Before implementation of a new mechanism, the research team should:
- approve or revise these definitions;
- define a formal state-transition model for identity and relationship lifecycle;
- specify whether correspondence is an entity, relation, operation, or condition;
- state how correspondence is established and how it can fail;
- define a mechanism-specific prediction that differs from the conventional baseline;
- only then implement a prototype and its falsification tests.

## 12. Status

This document is a formalization proposal for UIET-STEP-010. It is not a proof, a physical theory, an experimental report, or evidence that information can exist without storage. It is intended to make the central hypothesis more precise and experimentally discriminable.
