# UIET — Research Boundaries and Claims

## What this prototype demonstrates

The Phase 1 engine provides a conventional software model in which:

1. An identity can be registered without creating an information association.
2. An information association has an identifier distinct from the identity identifier.
3. Information can evolve while the association identifier remains stable.
4. Recognition and authorization are separate checks.
5. A successful manifestation returns the currently associated information.
6. Read and write permissions can be granted independently.

These are software properties of this implementation.

## What this prototype does not demonstrate

The engine stores all state in ordinary process memory:

- identities are held in a Python dictionary;
- associations and their information values are held in a Python dictionary;
- permissions are held in a Python dictionary;
- the process ending destroys all of this state.

It therefore does not demonstrate persistence without storage, an independent informational domain, or recovery after all representations have been removed.

## The continuity problem

Suppose an identity is associated with BLUE, then every representation that distinguishes BLUE from RED is removed. If no distinguishing state or relationship remains anywhere in the complete system under investigation, what would determine which value manifests later?

UIET must eventually specify a mechanism that preserves the relevant distinction. Renaming storage as a relationship, field, identity, or domain does not solve this problem by itself.

## Experimental discipline

Every experiment should state:

- the hypothesis being tested;
- what counts as a successful observation;
- what counts as failure or falsification;
- which conventional representations remain;
- what information is available to the system during the test;
- whether the result is repeatable.

A test passing in this repository validates only the behavior of the software under test. It must not be described as proof of the wider UIET hypothesis.

## Next research questions

1. What is the minimum condition required for an identity to remain distinguishable?
2. Can association continuity be defined without silently retaining a conventional representation?
3. What does it mean for information to exist when no observer or computing process is interacting with it?
4. Can manifestation be specified without assuming that the manifested value was encoded somewhere?
5. What observation could distinguish UIET from an ordinary storage-backed system?
