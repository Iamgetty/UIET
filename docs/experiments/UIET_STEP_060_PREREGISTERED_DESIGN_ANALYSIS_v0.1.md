# UIET-STEP-060 — Preregistered experimental design and exact analysis v0.1

**Date:** 6 December 2026  
**Status:** Design and analysis utilities implemented on research branch; independent review pending; no experiment authorized.

## Research question

What minimum design and statistical safeguards are needed to distinguish a reproducible information-identity discrimination effect from chance, dependence, leakage, measurement drift, and post-hoc analysis?

## Key finding: the existing 400-trial proposal

The earlier UIET-EXP-001 draft specified 400 independent Bernoulli assignments, a one-sided exact binomial test, null accuracy 0.50, alpha 0.001, and a 99.9% two-sided exact confidence interval. It did not justify the sample size against a prespecified scientifically meaningful alternative.

For an explicitly illustrative target alternative accuracy of 0.60, exact calculation gives:

- With n=400 and alpha=0.001, the smallest rejection count is 232 correct responses.
- Power at true accuracy 0.60 is approximately **0.8073947 (80.74%)**, below a 90% target.
- The smallest n reaching at least 90% power under those assumptions is **479**.
- This is not a recommendation to change the experiment to 479 automatically. The alternative effect size (0.60) is a design assumption that requires independent scientific justification. If the meaningful effect is smaller, substantially more observations may be needed.

This is a prospective power calculation, not an observed result. It assumes independent Bernoulli trials, fixed hypotheses, no adaptive querying, no leakage, and a valid one-sided exact binomial model.

## Implemented code

`src/uiet/experimental_design.py` provides:
- exact binomial upper/lower tail probabilities;
- one-sided critical success count;
- exact power for a specified alternative;
- minimum sample size for target power;
- two-sided Clopper-Pearson exact confidence intervals;
- result analysis with observed accuracy, exact p-value, confidence interval, and rejection decision;
- a design gate checking declared randomization, one query per identity, blinding, independent evaluator, fixed stopping/exclusion rules, and references to the analysis, randomization, leakage audit, and independent reviewer.

The gate can return only INELIGIBLE, INSUFFICIENT_POWER, or READY_FOR_INDEPENDENT_REVIEW. It never authorizes an experiment. Its checks are based on supplied declarations and do not authenticate them.

## Design safeguards to preregister

1. **Estimand and smallest effect of interest:** state the accuracy difference worth detecting before choosing n. Do not select an effect size after seeing results.
2. **Assignment and query independence:** one independent assignment per identity and one query per identity in the primary analysis. Repeated/adaptive queries require a different dependence-aware design.
3. **Randomization and custody:** generate assignments with a cryptographically secure source; keep the answer key with an independent controller; test for metadata, ordering, timing, and operator leakage.
4. **Blinding:** separate system operator, assignment controller, and independent scorer/reviewer. A process boundary alone is not sufficient.
5. **Frozen analysis:** predeclare the null, alternative, one-sided/two-sided direction, alpha, target power, n, exclusion rules, handling of abstentions, and exact analysis version.
6. **No optional stopping:** no interim significance peeking or early termination unless a sequential design and alpha-spending plan are preregistered.
7. **No post-hoc exclusions:** preserve every trial; report protocol deviations and invalid responses. Any rerun is separately reported.
8. **Controls:** positive persistence, memory-loss, no-state, reconstruction, leakage, blinding, and measurement controls.
9. **Measurement integrity:** independent clocks where timing matters, monotonic sequence IDs, immutable raw output, digest before key reveal, calibrated instruments, and documented missingness.
10. **Replication:** independent replication with fresh assignments and a separate operator/environment before treating an anomaly as robust.

## Interpretation boundaries

A statistically significant result only rejects the specified statistical null under the assumptions of the design. It does not show that every information-bearing channel was removed, prove a non-physical substrate, or establish UIET's ontology. A hidden channel, common-mode error, dependence, assignment leak, or flawed randomization can invalidate the result.

The 479 figure is conditional on p0=0.50, p1=0.60, one-sided alpha=0.001, and target power=0.90. It is not a universally sufficient sample size. The target alternative must be justified and frozen before outcome data exist.

## Readiness

No assignments, primary trials, or real interventions were generated or executed. The evaluator is a calculator and declaration checker, not an experiment controller. Independent review of the design, system boundary, leakage controls, statistical assumptions, and sample-size rationale is still required. No merge to main or deployment is authorized by this milestone.
