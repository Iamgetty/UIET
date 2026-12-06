# UIET STEP-027 — Independent Correspondence Hypotheses v0.1

**Date:** 2026-12-06  
**Status:** Formalized and implemented as a prediction matrix; no empirical validation.

## 1. Research question

Could correspondence between an identity and information be more than a record of association? This step separates three hypotheses and states what each commits us to when ordinary representation and causal continuity are independently disrupted.

## 2. Three hypotheses

### H1 — Representational correspondence

A correspondence exists because some representation encodes the identity-to-information relation. The representation need not be a single database row: it may be distributed, encoded, encrypted, fragmented, or dynamically transformed. If every representation that carries the association is genuinely removed, the correspondence does not survive in this model.

**Discriminating commitment:** representation removal destroys the correspondence, not merely its ordinary address.

### H2 — Causal correspondence

A correspondence persists through an uninterrupted causal process. The explicit record may disappear while the process continues. However, the process is a candidate carrier and may itself be information-bearing. Calling it “causal” does not make it non-representational or storage-independent.

**Discriminating commitment:** correspondence survives removal of explicit records only while the specified causal process remains intact; interruption of that process ends continuity.

### H3 — Fundamental correspondence

Correspondence exists independently of both the currently audited representation and the specified causal process. This is the strongest ontological claim.

**Discriminating commitment:** correspondence existence is predicted to survive both interventions. But H3, as currently specified, does not predict that an evaluator can recover the associated value or observe a manifestation. A readout mechanism, non-circular individuation criterion, and testable manifestation rule are still missing. Those gaps must not be silently filled with a hidden key, label, memory, model parameter, environmental signal, observer knowledge, or evaluator leakage.

H3 is therefore a coherent research postulate but not yet a complete empirical mechanism. If it is allowed to accommodate every possible observation, it has no discriminating empirical content.

## 3. Formal dimensions

For identity (i), information (x), correspondence (c), and time (t), distinguish:

- **Existence:** whether (c) obtains at (t).
- **Continuity:** whether the later correspondence is appropriately connected to the earlier one.
- **Recoverability:** whether a system can obtain (x) for query (i).
- **Manifestation:** whether the correspondence or value becomes observable.
- **Addressability:** whether the system can select the intended correspondence.
- **Authorization:** whether the operation is permitted.

None of these properties automatically entails all the others. In particular, existence does not entail recoverability; recoverability does not prove independent existence.

## 4. Intervention matrix

| Intervention | H1 representational | H2 causal | H3 fundamental |
|---|---|---|---|
| Intact system | Survives | Survives | Survives |
| Explicit representation removed; causal process intact | Does not survive | Survives | Survives |
| Causal process interrupted; representation removed | Does not survive | Does not survive | Survives |
| Both ordinary channels removed | Does not survive | Does not survive | Survives |

The executable matrix in `src/uiet/hypothesis_models.py` additionally records recoverability and manifestation separately. For H2 and H3, those latter outcomes may remain underdetermined even when existence is predicted to survive.

## 5. What counts as removal?

“Representation removed” must be scoped to a declared and independently audited boundary. The inventory must include, as applicable, primary memory, indexes, logs, caches, backups, replicas, snapshots, swap, crash dumps, keys, seeds, process state, model parameters, network paths, external services, operator knowledge, and evaluator channels.

“Causal process interrupted” must specify which process is being interrupted and how interruption is verified. If an alleged causal process can carry assignment-correlated information, it is an information-bearing channel for experimental purposes.

Removing an application record is not equivalent to removing all information-bearing distinctions in the universe. Claims must state the audited boundary and residual uncertainty.

## 6. Randomized assignment constraint

Suppose an independent evaluator assigns one of (k) equally likely labels, and the assignment (A) is independent of every variable (Z) accessible to the system under test (SUT). Then:

[
P(A mid Z) = P(A) = 1/k
]

A forced guess therefore has chance accuracy (1/k): 0.5 for two labels and 0.25 for four. Abstention scoring must be preregistered. A result above chance does not establish H3 until hidden channels, leakage, implementation defects, evaluator contamination, and analysis errors are excluded.

## 7. Falsification and interpretation

- H1 is challenged if correspondence demonstrably persists after all correspondence-bearing representations inside the declared boundary are removed.
- H2 is challenged if correspondence is shown to persist after its specified causal process is genuinely interrupted, or if the alleged process cannot be identified and audited.
- H3 is not yet experimentally testable as a retrieval claim. It needs a predeclared criterion that identifies the correspondence without reintroducing the very association channel claimed to be absent. It must specify what observation would count against it.

A correct response after both ordinary channels are removed would trigger a full leakage audit, not an immediate claim of storage-independent existence. A failure to recover would not by itself disprove ontological existence if H3 explicitly separates existence from manifestation; that separation, however, makes a readout rule essential to empirical progress.

## 8. Executable implementation

`src/uiet/hypothesis_models.py` defines the three hypotheses, four interventions, and three-valued predictions: SURVIVES, DOES_NOT_SURVIVE, and UNDERDETERMINED. It emits all twelve hypothesis/intervention combinations. It also includes a small chance-baseline helper for equally likely independent labels.

`tests/test_hypothesis_models.py` checks matrix completeness, each model's declared commitments, H3's separation of existence from retrieval, and the chance baseline.

This code formalizes declared predictions. It does not instantiate a fundamental correspondence mechanism, perform physical erasure, establish an independent trust boundary, or run UIET-EXP-001.

## 9. Current conclusion

H1 and H2 make different predictions when explicit representation is removed but a causal process remains. H3 makes a stronger ontological commitment but currently leaves recovery and manifestation underdetermined. The next research task is not to claim H3 has succeeded; it is to design a non-circular readout criterion and an auditable causal-channel inventory, then determine whether a test can distinguish H3 from an undiscovered carrier.

**No primary blinded trial was run. UIET-EXP-001 remains blocked pending independent review, evaluator separation, leakage checks, and analysis validation. No merge to `main` or deployment is authorized.**
