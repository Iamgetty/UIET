# UIET-STEP-018 — Identity Continuity Without Identity Labels

**Date:** 6 December 2026  
**Type:** Conceptual and formal analysis; continuity-criterion design  
**Status:** Documented; no continuity ontology or storage-independent identity mechanism established

## Abstract

This step examines whether an identity can remain the same when its conventional labels, identifiers, names, and observable characteristics change. It separates the referent, the label used to address it, the evidence used to recognize it, and the criterion used to judge continuity across time.

Three candidate accounts are compared: causal-chain continuity, primitive continuity, and structural-invariant continuity. The analysis uses label exchange, duplication, reassignment, descriptor change, branching, and interruption cases. It finds that removing labels does not by itself remove all identity-bearing information. It also finds that a primitive-continuity account can state that identity persists, but without a criterion for distinguishing persistence from replacement it does not yet explain how the claim is to be evaluated.

No empirical result is reported. The purpose is to define what a future model must specify before implementation.

## 1. Research question

Can an identity remain numerically the same across time when every conventional identifier associated with it changes, disappears, or is reassigned?

The question is not whether a name can change. It plainly can. The question is what warrants the claim that the referent at a later stage is the same referent as the one at an earlier stage.

The investigation must distinguish:

- **Referent:** the subject or entity whose continuity is under discussion.
- **Label:** a name, token, account number, or symbol used to refer to a subject.
- **Recognition evidence:** observations or signals used to decide which subject is being encountered.
- **Continuity criterion:** the rule, relation, or primitive fact under which two temporally separated presentations count as one identity.
- **Addressability:** the ability to direct a query to the subject.
- **Authorization:** permission to access information associated with the subject.

A label can change while the referent remains the same. Conversely, a label can remain unchanged while the referent changes. Therefore label stability is neither necessary nor sufficient for identity continuity.

## 2. Minimal formal vocabulary

Let:

- (s_t) denote a subject at stage (t);
- (ell_t) denote a label assigned at stage (t);
- (o_t) denote an observation or presentation at stage (t);
- (C(o_t,o_{t+1})) denote a proposed continuity judgment;
- (E_t) denote the evidence available to an evaluator at stage (t).

The expression (C(o_t,o_{t+1})=1) means that the proposed criterion judges the two presentations to concern the same identity. It does not itself explain why that judgment is correct.

A useful theory must state whether (C) is:
1. derived from causal relations between stages;
2. grounded in an invariant structure;
3. a primitive identity fact not reducible to other properties;
4. merely an evaluator's convention or classification.

These possibilities must not be silently conflated.

## 3. Label independence: what it does and does not establish

Consider an identity called Daniel at stage 0 and David at stage 1.

The label changes:
[
ell_0 = 	ext{Daniel}, quad ell_1 = 	ext{David}
]

This is compatible with identity continuity, but it does not prove continuity. A different subject could have received the new label.

Now consider a second subject receiving the label Daniel. The same label is now used for two different subjects at different stages. This shows that label equality does not entail identity equality.

Consequently:

- Name change does not imply identity change.
- Name preservation does not imply identity preservation.
- Identifier deletion does not imply that all identity-related information has been removed.
- Successful recognition after label deletion does not prove that recognition occurred without another carrier or cue.

The phrase “identity without labels” must therefore mean more than removing a database field. It requires a stated account of what, if anything, distinguishes the continuing subject.

## 4. Three candidate continuity accounts

### 4.1 K1 — Causal-chain continuity

An identity continues when later stages stand in an appropriate causal or historical relation to earlier stages.

A simple form is:
[
s_0 ightarrow s_1 ightarrow cdots ightarrow s_n
]

The arrows represent a continuity-bearing causal transition, not merely chronological succession.

**Strengths**
- Can explain gradual change without requiring unchanged names or properties.
- Can distinguish a genuine successor from an unrelated subject with similar characteristics, if the causal criterion is independently specified.
- Can be tested against interruption, duplication, and branching cases.

**Unresolved requirements**
- Define what counts as the relevant causal connection.
- Distinguish identity-preserving change from replacement.
- Explain whether causal continuity is necessary, sufficient, or only evidence.
- Address branching: if one stage produces two equally connected successors, can both be numerically identical to the predecessor?

A causal chain may itself depend on physical or informational traces. Calling it causal does not make it carrier-free.

### 4.2 K2 — Primitive continuity

Identity continuity is treated as a basic fact: a subject remains itself even when its labels and observable properties change.

**Strengths**
- Does not define identity as a name, account, content value, or list of characteristics.
- Leaves open the possibility that identity is more fundamental than its descriptions.

**Unresolved requirements**
- What makes a later presentation belong to the same primitive identity?
- How can two primitive identities be distinguished if every available distinction is absent?
- What observation could count against a continuity claim?
- How are duplication, branching, and reassignment handled?

A primitive may be ontologically meaningful without being operationally recognizable. If no criterion or consequence is supplied, K2 risks restating the proposition rather than explaining it. It should be identified as a metaphysical postulate, not presented as an experimentally demonstrated mechanism.

### 4.3 K3 — Structural-invariant continuity

An identity persists when a specified invariant of a changing structure remains preserved.

Let (S_t) be a structure associated with the subject and (J(S_t)) a proposed invariant. A continuity rule might require:
[
J(S_t)=J(S_{t+1})
]

This notation is only a formal placeholder. The invariant must be defined, measurable or otherwise interpretable, and shown not to be an ordinary hidden identifier under another name.

**Strengths**
- Allows many observable features to change.
- Can provide explicit rules for permitted transformations.
- Can generate counterexamples when the invariant is broken.

**Unresolved requirements**
- Specify the structure and invariant without circularly defining them as “whatever preserves identity.”
- Explain why the invariant is identity-bearing rather than merely correlated with identity.
- Determine whether two distinct subjects can share the same invariant.
- Address whether the invariant itself is carried by a representation or physical state.

A structural invariant is not automatically storage-independent. If it contains enough information to distinguish subjects, its role in the causal boundary must be examined.

## 5. Discriminating cases

| Case | Setup | Question each account must answer |
|---|---|---|
| Label mutation | Daniel is renamed David | What preserves continuity? |
| Label duplication | Another subject receives Daniel | Why does the label not merge the identities? |
| Label reassignment | Daniel's old identifier is assigned to a new subject | Which subject does a later query address? |
| Descriptor replacement | All visible characteristics change gradually | Which changes preserve identity? |
| Two indistinguishable subjects | Two subjects share all measured characteristics | What individuates them? |
| Branching | One subject produces two equally continuous successors | Can both be the original? |
| Interruption | No observations are made for an interval | What, if anything, persists during the gap? |
| Reappearance | A later presentation resembles the earlier subject | What distinguishes continuity from an exact duplicate? |

These cases are conceptual probes. They are not yet an empirical protocol because the relevant continuity criteria and observations have not been operationalized.

## 6. The duplication and branching problem

The strongest challenge is not simple renaming. It is duplication.

Suppose a subject at stage (t_0) is followed by two subjects at stage (t_1), each with an equally strong causal history or structural similarity to the original.

If the theory says both successors are numerically the same identity as the original, it must explain how one identity can become two without contradiction or revise what “same identity” means.

If it says only one successor is the original, it must specify a non-arbitrary selection criterion.

If it says neither is the original, it must explain why the continuity relation fails despite the preserved causal or structural properties.

This case forces each model to state whether identity continuity is:
- one-to-one;
- one-to-many;
- many-to-one;
- context-dependent;
- or not governed by a simple persistence relation.

A theory that avoids this case has not yet specified its identity criterion.

## 7. Recognition failure is not non-existence

A subject may persist while no observer can recognize it. A system may fail to resolve a query because it lacks an address, permission, usable evidence, or a working interface.

Therefore the following claims are distinct:

1. The subject exists.
2. The subject remains numerically identical across stages.
3. The subject is distinguishable from other subjects.
4. The subject is addressable by a query.
5. The subject is recognized by an evaluator.
6. Information associated with the subject can be manifested.

Failure at stages 3–6 does not logically establish failure at stages 1–2. Equally, an observer's assertion that the subject persisted does not establish the assertion's truth.

UIET should preserve this separation rather than defining existence through recognition or successful retrieval.

## 8. The information-theoretic boundary

Suppose an evaluator randomly assigns one of (N) identity-specific labels to each subject after the resolver has been fixed. Let (A) be the random assignment and (Z) all information accessible to the resolver at query time.

If:
[
A perp Z
]
then:
[
P(Amid Z)=P(A)
]

Under this condition, a resolver cannot infer the independently randomized assignment better than its prior probability using (Z) alone.

This does not prove that identity cannot exist without labels. It establishes a narrower point: **if a later system correctly identifies an independently randomized identity-specific assignment, some premise of the independence condition must be examined.** Possible explanations include an unrecognized channel, a flaw in randomization, evaluator leakage, a surviving correlation, or a genuinely new mechanism that must be specified and tested.

Removing a name or identifier does not establish that (A) is independent of all resolver-accessible information.

## 9. What would distinguish UIET from ordinary continuity accounts?

A useful UIET identity model must provide at least one of the following:

- A precise continuity criterion not reducible to label persistence or ordinary causal/structural traces.
- A new, internally consistent answer to duplication and branching.
- A state or transition that the stated conventional baseline cannot represent.
- A measurable prediction that differs from causal-chain and structural-invariant models.
- A clear explanation of how identity-specific correspondence is maintained, altered, and revoked.

Simply declaring identity primitive is a possible philosophical position, but it does not by itself provide a new computational capability or empirical prediction.

A model may remain ontologically interesting even if empirically equivalent to another model. The research must label that outcome accurately.

## 10. Provisional conclusions

1. Labels and identities are conceptually distinct.
2. Label change is compatible with identity continuity but does not prove it.
3. Label equality is compatible with identity replacement and does not prove continuity.
4. Recognition, addressability, existence, and continuity are separate claims.
5. Causal-chain and structural-invariant accounts require explicit criteria.
6. Primitive continuity remains a possible postulate but currently lacks a discriminating operational criterion.
7. Duplication and branching are necessary stress tests for any identity-continuity theory.
8. Removing labels is not equivalent to removing every information-bearing distinction.
9. No evidence in this step demonstrates identity persistence without any carrier, representation, or continuity-bearing relation.

## 11. Decision and next step

Do not implement a new identity engine yet.

UIET-STEP-019 should develop a **continuity logic and branching test**. It should:
1. Define identity continuity as a formal relation and state its axioms.
2. Test reflexivity, symmetry, transitivity, and whether continuity is necessarily one-to-one.
3. Compare causal, structural, and primitive accounts under duplication and branching.
4. Identify contradictions or countermodels for each account.
5. Determine whether a UIET-specific account adds a new axiom with consequences not already present in the baseline.
6. Only then consider a small executable model and tests.

## 12. Status and non-claims

This document is conceptual and formal analysis only. It is not a proof of numerical identity, a physical theory, an empirical experiment, or evidence for storage-independent existence. The symbols are bookkeeping notation for candidate definitions, not physical equations. No primary UIET-EXP-001 trial has been run or authorized.
