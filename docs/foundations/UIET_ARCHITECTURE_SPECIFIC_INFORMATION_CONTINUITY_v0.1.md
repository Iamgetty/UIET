# UIET STEP-030 — Architecture-Specific Information Continuity Model v0.1

**Date:** 2026-12-06  
**Status:** Executable graph model and tests implemented; CI verification pending.

## Question

Can continuity be modelled as a property of transitions and relationships between successive states, rather than as a property of one unchanged representation?

## Architecture

The model is a directed graph:

- **State node:** sequence number, identity reference, information reference, optional representation reference, and description.
- **Transition edge:** source and target state, declared continuity basis, transformation account, dependencies, and evidence reference.
- **Dependency:** a declared information-bearing or operational requirement, classified as representation, key/decoder, process state, history, identity index, external channel, environment, or none declared.

The graph permits branching. Branches are treated as distinct lineage paths; the model does not infer that one numerical identity has split into multiple identical successors.

## Continuity bases

1. **Representational:** the transition depends on a representation or its transformation.
2. **Causal:** continuity is attributed to an ongoing causal/process chain.
3. **Relational:** continuity is attributed to a relationship between states. This remains a hypothesis label, not a demonstrated independent mechanism.
4. **Unspecified:** the declared basis is incomplete.

The audit classifies these as REPRESENTATION_DEPENDENT, PROCESS_DEPENDENT, RELATIONAL_HYPOTHESIS_ONLY, or INCOMPLETE. Structural defects produce BLOCKED.

## What the executable audit checks

- Unique, non-empty state, transition, and dependency identifiers.
- Declared source and target states.
- Strictly advancing sequence numbers.
- Explicit identity and information references.
- Transformation descriptions and dependency references.
- Evidence references for transitions and dependencies.
- Identity or information reference changes.
- Representation changes across edges.
- Directed cycle detection.

A changing representation is counted, but it does not by itself establish that continuity is independent of representation. A graph with no declared dependencies is explicitly not treated as dependency-free.

## Key distinction

A chain such as:

`(identity, information, representation_0) → (identity, information, representation_1) → (identity, information, representation_2)`

can demonstrate a model in which representation changes while declared identity and information references remain constant. It does not show that the references themselves are independent of storage, keys, process memory, history, or an external resolver.

The next challenge is to remove or intervene on each declared dependency and determine whether the same correspondence remains addressable under a preregistered, non-circular criterion. If a dependency is needed to select the correct successor or decode the information, it remains a carrier or constraint, even if it changes form.

## Limitations

This is a declared graph, not a runtime observer. It does not inspect physical or distributed systems, verify evidence, establish semantic equivalence of information references, or prove causal continuity. The boolean result fields for representation-independent support and fundamental correspondence are permanently false in this version: neither conclusion follows from graph validity.

No primary assignments were generated, no blinded UIET-EXP-001 experiment was run, no merge to main, and no deployment occurred.

## Next step

STEP-031 should introduce dependency interventions over this graph: remove or perturb representation, decoder/key, process state, history, identity index, external channel, and environmental dependencies one at a time and in combinations. It should report recoverability, addressability, and lineage separately, and abstain when the evidence cannot distinguish them.
