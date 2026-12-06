# UIET-STEP-012 — Candidate Correspondence Mechanisms and Discriminating Predictions

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Hypothesis taxonomy and experimental design; no mechanism validated

## Abstract

STEP-010 separated identity, relationship, and correspondence. STEP-011 implemented their lifecycle using an ordinary in-memory lookup. This document asks a narrower question: what could make a later identity query resolve to one particular information value?

Four candidate mechanism classes are defined: explicit representation, implicit causal carrier, context-conditioned correspondence, and independently persistent correspondence. A fifth case—no surviving correspondence—is retained as the null model.

The categories are explanatory possibilities, not claims that any non-conventional mechanism exists. Each candidate must specify its causal basis, identity-specific selection rule, lifecycle behaviour, failure conditions, and a prediction that could distinguish it from the conventional baseline.

## 1. Research question

Given identity (i), information value (x), and a later query (q(i)), what mechanism, if any, explains why the response is (x) rather than another possible value?

A candidate is not complete merely because it says that a relationship is “implicit”, “non-local”, “independent”, “intrinsic”, or “contextual”. Those words must be translated into observable conditions.

## 2. Operational vocabulary

- **Address:** the input or event by which a particular identity is selected.
- **Assignment:** the act of associating a value with an identity under a defined procedure.
- **Carrier:** any state, signal, or causal variable that can preserve distinctions relevant to the assignment.
- **Resolver:** the process or condition by which an address leads to a value.
- **Context:** declared conditions that may affect resolution, excluding undisclosed assignment information.
- **Intervention:** a controlled change to a candidate cause while other specified variables are held constant.
- **Correspondence success:** correct resolution under a predeclared scoring rule.
- **Null outcome:** no identity-specific information is available to distinguish the assigned value from alternatives.

These are experimental terms. They do not assume that a carrier must be a physical storage device.

## 3. Candidate mechanism classes

### M1 — Explicit represented correspondence

**Claim:** A representation encodes a mapping or sufficient information to derive it.

Examples include records, identifiers, pointers, indexes, keys, hashes combined with a source, replicas, and remote lookup services.

**Causal account:** Query address selects the representation; the representation determines or helps calculate the value.

**Predictions:**
- Removing or corrupting the relevant representation should impair resolution.
- Copying the complete representation and its dependencies should preserve resolution.
- A mapping change should be observable as a change to the represented state or its derivation inputs.

**Falsification pressure:** If the proposed representation is absent but resolution continues, either the inventory missed a dependency or M1 is insufficient for that observation. This alone does not establish M4.

### M2 — Implicit causal carrier

**Claim:** No conventional mapping record is required, but a surviving state or causal signal carries assignment-relevant distinctions.

Possible examples to investigate include environmental state, physical configuration, timing, operator knowledge, learned parameters, or a distributed process whose state is not labelled as a mapping.

**Causal account:** The carrier is correlated with the assignment and influences the resolver, whether or not it is recognized as a database or record.

**Predictions:**
- Identifying and intervening on the carrier should alter correspondence in a predictable way.
- Scrambling or replacing the carrier while preserving the query should reduce or systematically change resolution.
- Reintroducing the carrier should restore the predicted behaviour, subject to the model's stated rules.

**Interpretation:** M2 may be unconventional as an implementation, but it remains information-bearing continuity. It does not demonstrate that the assignment survives without any carrier.

### M3 — Context-conditioned correspondence

**Claim:** Resolution depends on a set of contextual conditions, not solely on an explicit identity-to-value mapping.

**Causal account:** A defined context (K), together with an identity address and a specified resolver, yields a value. The context may be necessary, sufficient, or jointly necessary with other variables.

**Required specification:**
- Which context variables are included?
- How are they measured and controlled?
- Does context carry assignment-specific information?
- Can the same identity resolve differently in two contexts?
- What happens when context is absent, altered, or contradictory?

**Predictions:**
- Changing a specified context variable should change resolution in the predeclared way.
- Restoring the context should restore the predicted result.
- If context is statistically independent of the randomized assignment, context alone cannot identify that assignment above chance.

**Interpretation:** Contextual dependence is testable only if context is operationally defined. If context secretly contains the assignment or a correlated signal, it is a carrier under M2 rather than evidence of carrier-free correspondence.

### M4 — Independently persistent correspondence

**Claim:** A specific identity–value correspondence persists even when all identified assignment-bearing representations and causal carriers within a declared boundary are unavailable.

**Current status:** This is the central non-conventional hypothesis, but it is not yet a mechanism.

To become an operational model, M4 must specify:
1. how a correspondence is established;
2. what makes it specific to one identity;
3. what preserves it over time;
4. how value evolution affects it;
5. how suspension, revocation, and restoration work;
6. what conditions cause it to fail;
7. what observation would count against it;
8. how it predicts results different from M1–M3.

**Required prediction:** Under a preregistered blinded assignment, an independently specified M4 resolver must make a prediction that differs from the M1–M3 baselines, without receiving assignment information or a correlated signal through an unrecognized channel.

A correct output alone is not enough. The causal and leakage alternatives must be challenged, and independent replication is required.

### M0 — No surviving correspondence (null model)

**Claim:** No assignment-specific distinction remains available to the resolver.

If assignments are independently randomized and equally likely, and the system has no information correlated with the assignment, forced binary prediction has expected accuracy 0.5. Abstention can avoid some wrong claims but does not reveal the hidden value.

M0 is not a metaphysical claim that information never existed. It is a statement about the resolver's available information under the specified experimental conditions.

## 4. Mechanism comparison

| Dimension | M1 Explicit | M2 Implicit carrier | M3 Context-conditioned | M4 Independent correspondence | M0 Null |
|---|---|---|---|---|---|
| Assignment distinction carried by | Explicit representation | Non-obvious state or signal | Defined context, possibly a carrier | Not identified as a conventional carrier | No accessible carrier |
| Identity-specific resolver | Lookup or derivation | Carrier-dependent process | Identity plus context | Must be specified | None |
| Effect of carrier removal | Loss if required state removed | Loss or change if carrier removed | Depends on context variables | Must remain under declared conditions | No recovery above null expectation |
| Main test | Remove/copy representation | Intervene on candidate carrier | Manipulate context | Blind challenge plus exhaustive boundary audit and replication | Calibrate chance/null behaviour |
| Main weakness | Hidden dependencies | Carrier may be missed | Context may leak assignment | Mechanism currently unspecified | Depends on justified independence assumptions |

## 5. Critical distinction: hidden carrier versus independent correspondence

A system that retrieves correctly after a database is deleted may still rely on:
- a replica;
- a backup;
- a key or seed;
- a cached process;
- a network service;
- an operator's memory;
- a model trained on the assignment;
- metadata or timing;
- an environmental variable correlated with the assignment.

These are not trivial objections. They are candidate explanations that must be tested.

A finite audit cannot prove that no carrier exists anywhere. The strongest defensible statement from an audit is bounded: no identified carrier was found within the declared system boundary and audit procedure.

M4 therefore requires more than deleting known files. It requires a mechanism-specific prediction, a boundary description, adversarial leakage challenges, and independent replication.

## 6. Intervention matrix

Before any experiment, specify expected outcomes for each intervention.

| Intervention | M1 | M2 | M3 | M4 | M0 |
|---|---|---|---|---|---|
| Remove explicit mapping, retain other state | Depends on dependencies | May continue | May continue if context sufficient | Predicts persistence if its conditions hold | Null if no assignment signal remains |
| Scramble candidate implicit carrier | No effect unless dependency | Predicted disruption | Depends on whether context is carrier | No effect unless M4 depends on it | No systematic effect |
| Change declared context | No effect unless used | Depends on carrier | Predicted context-specific change | Must state whether context matters | No systematic assignment-specific effect |
| Restart resolver process | Depends on persistent representation | Depends on carrier survival | Depends on context and resolver | Must specify restart invariance | Null absent accessible information |
| Independently randomize new assignments after system freeze | Resolver needs new representation/update | Carrier must acquire new correlated signal | Context must acquire assignment-specific content | Must explain how new correspondence is established without leakage | Chance-level expectation |
| Revoke then query | Representation must encode revocation | Carrier must encode/reflect revocation | Context/rule must express revocation | Must state independent revocation semantics | No correspondence |

This matrix is a design aid, not a result. Each experiment must define exactly what “remove”, “scramble”, “context”, and “restart” mean for its environment.

## 7. Minimum specification required before an M4 prototype

No M4 code should be written until the following questions have concrete answers:

1. **Origin:** What event establishes a new correspondence?
2. **Addressing:** What makes the identity address unique and repeatable?
3. **Binding:** What makes this value correspond to this identity rather than another?
4. **Persistence:** What condition maintains the correspondence across time and inactivity?
5. **Evolution:** How can the value change without changing the identity?
6. **Revocation:** What operation breaks the correspondence, and is it reversible?
7. **Manifestation:** What event makes the value observable?
8. **Authorization:** How is access permission kept separate from correspondence?
9. **Failure:** What observable condition indicates that correspondence is absent or broken?
10. **Discrimination:** What result would M4 predict that M1, M2, M3, and M0 do not?
11. **Leakage:** What channels could mimic the prediction, and how will they be challenged?
12. **Replication:** Can an independent team reproduce the prediction without access to assignment data?

If these questions cannot be answered, M4 remains a philosophical possibility, not an executable scientific model.

## 8. Proposed next work

The next research task should be a **mechanism-neutral correspondence challenge** using synthetic identities and independently randomized assignments. Its purpose is to validate the intervention matrix and expose hidden carriers in the conventional baseline—not to claim M4.

After that, select one fully specified candidate mechanism, state its prediction before implementation, and build a prototype that can fail.

The primary UIET-EXP-001 trial remains blocked until independent evaluator/SUT trust domains, leakage review, and preregistration readiness conditions are satisfied.

## 9. Current conclusion

The term “correspondence” now has five explicit explanatory possibilities: represented mapping, implicit carrier, context-conditioned resolution, independently persistent correspondence, and no surviving correspondence.

The key unresolved issue is not whether a system can return a value after a database is removed. It is whether a specific identity–value correspondence can be established, persist, evolve, and be independently tested without assignment-bearing information being carried through an unrecognized channel.

No evidence in this step establishes M4. The purpose is to make the hypothesis precise enough to challenge.
