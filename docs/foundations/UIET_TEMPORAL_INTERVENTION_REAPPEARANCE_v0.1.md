# UIET STEP-058 — Temporal Intervention and Reappearance v0.1

**Status:** Implemented as a deterministic synthetic timeline evaluator. No live system, physical channel, or primary blinded trial was observed.

## Research question
When a readout becomes unavailable after an intervention and later becomes available, what occurred during the interval? Can the sequence be explained by delayed replication, cache refill, asynchronous recovery, retries, channel reintroduction, or other declared events?

## Model
`src/uiet/temporal_intervention.py` defines:
- timeline event kinds: channel intervention, observation, and known-mechanism activity;
- intervention kinds: remove, verify absence, isolate, reset, and reintroduce;
- readout outcomes: available, unavailable, and abstain;
- known candidate mechanisms: delayed replication, cache refill, asynchronous recovery, and retry;
- temporal classifications that separate ineligible sequences, no observed reappearance, reappearance with a channel path, reappearance with a known mechanism, and reappearance unexplained within the declared model.

Each event has an elapsed-millisecond timestamp and evidence reference. The evaluator checks nondecreasing event order, event-reference uniqueness, declared time-window bounds, required event fields, and channel references. A known mechanism only explains a reappearance when its recorded activity falls strictly after an unavailable observation and no later than the subsequent available observation. An event after the available readout cannot explain that earlier readout.

## Interpretation
An unexplained reappearance means only that the supplied event sequence contains no declared explanation in the evaluated interval. It is not evidence of storage-independent existence, independent correspondence, or a new substrate. Omitted channels, omitted mechanisms, clock errors, event-provenance problems, measurement error, and stochastic effects remain alternatives.

Temporal ordering and correlation do not establish causation. The evaluator trusts supplied timestamps and evidence references; it does not authenticate clocks, observe real systems, enforce interventions, or verify channel absence. A finite inventory cannot establish universal absence.

## Research consequences
1. A single disappearance/reappearance pair is insufficient to infer a novel continuity mechanism.
2. The observation window and event order must be specified before interpretation.
3. Known recovery mechanisms must be instrumented and challenged during the interval, not merely listed after the fact.
4. Isolation must not be treated as destruction; a route may be blocked while a representation remains.
5. An abstention is not an unavailable result and is not scored as a successful reappearance.
6. Reappearance unexplained within the declared model should trigger inventory expansion and replication, not an ontological conclusion.

## Next step
STEP-059 should introduce repeated-trial temporal signatures and counterfactual controls: compare matched sequences with known replication/cache/retry mechanisms enabled, disabled, delayed, and deliberately reintroduced. Predefine time windows and outcome rules to separate reproducible mechanism signatures from random or measurement-driven effects.

## Reproducibility
Run `python -m unittest discover -s tests -v`. The model uses synthetic records and the Python standard library only.
