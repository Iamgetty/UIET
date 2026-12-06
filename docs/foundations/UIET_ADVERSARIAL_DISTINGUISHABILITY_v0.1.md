# UIET STEP-056 — Adversarial distinguishability challenge

**Version:** 0.1  
**Status:** Synthetic assessment model implemented; CI verification pending  
**Branch:** `research/phase-1-core-model`

## Research question

Can a proposed identity-associated relationship distinguish independently assigned information across competing worlds when the declared surviving state is held constant and ordinary recovery channels are audited?

This step does not attempt to prove that a non-conventional substrate exists. It makes a more limited question executable: when two possible assignment worlds differ, what does the system's surviving observable state and readout actually distinguish?

## Adversarial paired-world design

Construct two synthetic worlds using the same opaque identity-token set:

- World A assigns BLUE/RED values to the tokens.
- World B independently changes at least one token's assignment.
- Each world has a system readout for every token.
- Each world declares the observable state available to the system after the removal boundary.
- Each world declares dependencies, whether the dependency inventory is complete, whether leakage auditing passed, and distinct controller/operator/reviewer roles.

The assignment map is evaluator-side information. It is used to score readouts, not supplied as an allowed system input. These fixtures are authored test data only; this implementation does not generate primary random assignments.

## Competing outcomes

The paired-world assessor reports one of four classifications:

1. `DISTINGUISHABLE_BY_DECLARED_STATE`: observable state bytes differ. The worlds are distinguishable through surviving declared state; this is not evidence of storage independence.
2. `SAME_STATE_SAME_READOUT`: observable state and readout are equal although at least one hidden assignment changed. The readout cannot be correct in both worlds for every changed token.
3. `SAME_STATE_DIFFERENT_READOUT`: declared observable state is byte-identical but readouts differ. This points to unaccounted state, an unenumerated channel, or stochastic variation. It is not promoted to independent correspondence.
4. `INELIGIBLE_AUDIT`: either dependency inventory is incomplete or leakage audit failed.

Abstentions count as incorrect in the per-world score. The assessor never returns a positive independent-correspondence classification.

## Implementation

Added `src/uiet/adversarial_distinguishability.py`:

- `TrialAssignment` stores evaluator-side token/value assignments.
- `TrialReadout` stores the system's BLUE/RED/ABSTAIN response.
- `WorldSnapshot` records each synthetic world's assignment, readout, observable state, declared dependencies and audit-role declarations.
- `assess_paired_worlds` validates paired token sets and role separation, requires at least one changed assignment, compares observable states and readouts, counts correct responses with abstentions incorrect, and reports the dependency union.

## Test coverage

Added `tests/test_adversarial_distinguishability.py` with 18 tests for:
- same state/same readout under swapped assignments;
- different observable state;
- same state/different readout;
- incomplete dependency inventory and failed leakage audit;
- abstention scoring;
- dependency union;
- order-independent comparison;
- identical assignment rejection;
- mismatched token sets;
- duplicate assignment tokens;
- missing readouts;
- role separation;
- empty observable state;
- distinct world references;
- required audit references;
- duplicate dependency rejection;
- guarantee that no outcome claims independent correspondence.

## Interpretation

The paired-world challenge forces three explanations apart:

- If the surviving observable state changes with the assignment, some distinguishable state remains within the declared boundary.
- If observable state and readout remain the same while assignments differ, the readout does not preserve the changed association.
- If observable state is declared identical but readout changes, the model cannot call this proof of a new informational primitive. It is evidence that the declared observation boundary is incomplete or that an unmodelled source of variation exists.

A result in the third category is a reason to investigate hidden state, environment, nondeterminism, timing, external services, process memory, operator actions, or other channels—not to claim success.

## Limits and experiment governance

- This is a deterministic software assessment over caller-supplied synthetic snapshots.
- It does not create randomized primary assignments, operate a blinded system, delete data, inspect hardware, or verify actual channel isolation.
- The evaluator trusts the supplied audit flags and dependency inventory; it cannot prove those declarations complete.
- Byte-identical declared state is only equality of the bytes supplied to this function, not proof that all system state is identical.
- The model does not demonstrate storage-free recovery, total-erasure recovery, or an independent informational substrate.
- UIET-EXP-001 remains a draft requiring independent review and isolation validation. No primary trial is authorized or executed by this milestone.

## Next step

STEP-057 should strengthen the threat model for paired-world testing: define an explicit channel inventory and intervention matrix for process memory, filesystem, swap, environment, logs, caches, network, credentials, operator context, timing, and nondeterminism. The primary blinded trial remains gated on independent review and verified isolation.
