# UIET repeated temporal signatures and counterfactuals v0.1

**Milestone:** STEP-059  
**Status:** Synthetic evaluator implemented on the research branch; CI verification pending.  
**Scope:** Repeated temporal outcome signatures under matched, declared counterfactual conditions.

## Research question

When the same target and protocol are examined repeatedly, do temporal availability outcomes vary predictably across baseline, known-mechanism, delayed-recovery, and channel-reintroduction conditions? Or do unexplained outcomes persist within the declared model?

## Model

`src/uiet/temporal_counterfactuals.py` defines five conditions:

- `BASELINE`
- `MECHANISMS_ENABLED`
- `MECHANISMS_DISABLED`
- `RECOVERY_DELAYED`
- `CHANNEL_REINTRODUCED`

Each `TrialRecord` includes a unique trial reference, matched-set reference, condition, replicate index, outcome (AVAILABLE, UNAVAILABLE, ABSTAIN), environment, matching signature, evidence references, declared active mechanisms, channel-state reference, optional elapsed time, and explicit verification flags for random assignment and intervention fidelity.

`assess_matched_trials` checks duplicate trial references and replicate indices, condition coverage, minimum replicate counts, matched environment and protocol signature, evidence references, condition-specific declarations, and nonnegative timing. It reports raw outcome counts and sorted outcome signatures per condition, elapsed-time ranges, and baseline contrasts. It does not calculate p-values or infer statistical significance.

## Interpretation rules

- Identical repeated signatures are descriptive consistency, not proof of a unique mechanism.
- Different signatures between conditions indicate condition-associated variation within the supplied records, not by themselves causation.
- Different outcomes within one condition are surfaced as within-condition variability.
- ABSTAIN remains a separate outcome and is never silently recoded.
- Missing conditions or insufficient replicates prevent a complete comparison.
- The causal gate remains closed unless every record declares independently verified random assignment and intervention fidelity. Even then, independent measurement and protocol review remain necessary; the flag is not itself authentication.
- The evaluator never sets `independent_continuity_established` to true.

## Limitations and safeguards

The evaluator trusts supplied records and verification flags. It does not perform interventions, verify that mechanisms were truly enabled or disabled, authenticate clocks/evidence, establish blinding, inspect hidden channels, or test physical systems. A common environment and matching signature are caller-declared, not proof that all relevant variables were controlled. Two replicates are only a minimum structural check, not a statistically adequate sample-size determination. No p-values, confidence intervals, causal claims, or ontological conclusions are produced.

A result labelled unexplained within a declared model would still leave omitted mechanisms, hidden information-bearing channels, measurement error, common-mode bias, stochastic variation, and provenance failure as alternatives. It would not demonstrate storage-independent existence or a new substrate.

## Synthetic test coverage

The test suite covers consistent signatures, condition contrasts, within-condition variability, missing conditions, under-replication, duplicate identifiers, mismatched environment/protocol, evidence omissions, invalid mechanism declarations, channel reintroduction references, negative indices/timing, abstention accounting, timing ranges, causal-gate requirements, and the invariant that independent continuity is never established.

## Next research decision

Before any real intervention or primary blinded experiment, preregister the exact intervention operations, randomization procedure, independent measurement process, sample-size rationale, clock/provenance controls, channel inventory, and analysis. Obtain independent review. This milestone uses synthetic records only; it does not authorize or execute UIET-EXP-001.
