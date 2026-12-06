# UIET-STEP-011 — Identity and relationship state-transition specification

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Software reference model; conceptual and empirical limitations apply

## 1. Purpose

This specification turns the distinctions in the UIET foundational model into an explicit lifecycle. It tests whether identity recognition and information-relationship status can be manipulated independently in a conventional software model.

It does not claim that the model's state exists independently of its dictionaries, process memory, or event list. It does not establish that an identity or relationship persists after the process terminates.

## 2. State objects

### Identity

An identity record contains:
- an opaque generated identifier;
- a creation sequence number.

Identity has no information value field and may exist without any relationship.

### Relationship

A relationship record contains:
- relationship identifier;
- owning identity identifier;
- current information value;
- status;
- revision;
- creation and most-recent-change sequence numbers.

Relationship status is one of:
- `ACTIVE`
- `SUSPENDED`
- `REVOKED`

The relationship identifier remains stable when its information value evolves. A revision number changes when the information value changes.

### Event

The event log records the software operations performed by this model. It is conventional state and is not an independent witness of the events. A production experiment would need an independently controlled append-only evidence mechanism and separate custody.

## 3. State-transition rules

| Current state | Operation | Next state | Expected effect |
|---|---|---|---|
| No identity | Create identity | Identity recognized | Identity exists in this model without a relationship |
| Identity only | Create relationship | Active relationship | Information becomes associated |
| Active | Evolve information | Active, next revision | Identity and relationship ID remain; value changes |
| Active | Suspend | Suspended | Identity remains recognizable; manifestation is blocked |
| Suspended | Reinstate | Active | Existing relationship can manifest again |
| Active | Revoke | Revoked | Relationship cannot manifest |
| Suspended | Revoke | Revoked | Relationship cannot manifest |
| Revoked | Reinstate | Invalid | Revocation is terminal in this version |
| Revoked | Evolve | Invalid | Revoked relationship cannot be modified |

Identity deletion is intentionally omitted. It requires a separate policy decision: whether deletion means loss of recognition, tombstoning, pseudonymization, or revocation of all relationships. Those are different operations and should not be conflated.

## 4. Invariants

The implementation is intended to enforce these software invariants:

1. An identity can be created and recognized without an associated information value.
2. Creating a relationship requires a recognized identity.
3. Every relationship belongs to exactly one identity.
4. Relationship evolution preserves the relationship ID and increments its revision.
5. Suspension and revocation do not delete the identity.
6. Only an active relationship can be manifested.
7. A relationship cannot be manifested through a different identity.
8. A suspended relationship can be reinstated.
9. A revoked relationship is terminal in v0.1.
10. Event sequence numbers increase monotonically within one engine instance.

These are invariants of the implementation, not universal laws about information.

## 5. Correspondence: what the implementation actually represents

In this prototype, correspondence is implemented by an ordinary dictionary lookup:
- identity ID selects a relationship;
- relationship ID selects a record;
- record contains the information value.

That is Model A (representation-dependent relationship) from the foundational model. It is deliberately explicit so that the conventional baseline is testable.

The implementation does **not** model Model B or Model C as if their existence were established. Those remain hypotheses. A future candidate mechanism must describe:
- what establishes identity-specific correspondence;
- what maintains it over time;
- how it changes when information evolves;
- how it behaves under suspension and revocation;
- what can destroy or interrupt it;
- what observation would distinguish it from ordinary state or hidden channels.

## 6. Test plan and result criteria

The automated suite checks:
- identity without relationship;
- unknown identity and relationship rejection;
- relationship creation;
- information evolution with stable relationship identity;
- suspension and manifestation denial;
- reinstatement;
- terminal revocation;
- ownership enforcement;
- relationship scoping;
- monotonic event sequence.

A passing test suite means the code follows its declared transition rules. It does not establish independent existence, non-conventional persistence, or complete erasure of representations.

## 7. Open research questions

1. Is an identity fundamentally a referent, a distinguishing relation, or a process of recognition?
2. Is a relationship an entity in its own right, a property of two endpoints, or an operation that can be invoked?
3. Can correspondence exist without an explicit mapping? If so, what makes it identity-specific?
4. Does a relationship persist while suspended, or does suspension terminate one relationship and create a dormant successor?
5. Is revocation a change in the relationship, a loss of correspondence, or an access-control decision?
6. Can information change while the same relationship persists, and what criterion determines that it is still the same relationship?
7. What observation would distinguish an independently persistent relationship from an undiscovered conventional representation?

## 8. Next experiment design

The next experiment should not attempt a storage-removal claim. It should validate the separation of identity and relationship lifecycle under controlled interventions:
- create identity without relationship;
- establish relationship;
- evolve the value;
- suspend and reinstate;
- revoke;
- query identity and relationship separately at each stage.

A later correspondence experiment must compare a declared conventional baseline with a precisely specified alternative mechanism. The alternative cannot be tested until its mechanism and distinguishing prediction are stated.

## 9. Limitations

- All state is held in ordinary Python dictionaries and a process-local list.
- No persistence across process restart is provided.
- No authorization model beyond identity ownership is implemented here.
- Event sequence is local and not tamper-evident.
- No concurrency, distributed consistency, or crash recovery is addressed.
- The model does not establish metaphysical identity or a physical substrate for information.

## 10. Files

- Implementation: `src/uiet/lifecycle.py`
- Tests: `tests/test_lifecycle.py`
- Conceptual foundation: `docs/foundations/UIET_IDENTITY_RELATIONSHIP_CORRESPONDENCE_v0.1.md`
