# UIET Phase 1 — Core Model

## Purpose

Define a small, testable computational vocabulary for the initial UIET concepts without claiming that the implementation realizes storage-independent existence.

## Entities

### Identity

An identity is an addressable subject in the experiment. It is created independently of any information association.

### Information association

An association links one identity to an information value. Its identifier remains stable when the value evolves. This is a conventional representation in the Phase 1 engine.

### Permission

A permission is an explicit grant for an identity to read or write an association. Recognition alone does not imply permission.

## Operations

| Operation | Input | Result |
|---|---|---|
| Create identity | Optional label | New identity |
| Recognize | Identity identifier | Recognized identity or error |
| Establish association | Identity, information | Association metadata |
| Describe association | Association identifier | Metadata without information |
| Grant access | Owner, recipient, association, permission | Updated permission state |
| Authorize | Identity, association, permission | Boolean decision |
| Evolve information | Identity, association, new value | Updated association metadata |
| Manifest | Identity, association | Defensive copy of information |

## Invariants

1. Identity identifiers and association identifiers are distinct.
2. An association cannot be established for an unknown identity.
3. An association owner has read and write access.
4. Only an owner can grant access to their association.
5. Read permission does not imply write permission.
6. Recognition does not imply authorization.
7. Evolving information increments the revision but preserves the association identifier.
8. Manifestation does not expose the engine's mutable internal object.

## Deliberate limitation

The current engine uses in-memory dictionaries. It is a behavioral reference model, not a novel persistence mechanism. A later experiment must explicitly account for every remaining representation and must not infer storage independence merely because an application-level database is absent.
