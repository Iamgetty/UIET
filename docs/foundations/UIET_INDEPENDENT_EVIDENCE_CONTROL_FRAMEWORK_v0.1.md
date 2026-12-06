# UIET STEP-032 — Independent Evidence and Control Framework v0.1

**Date:** 2026-12-06  
**Status:** Executable declaration-level gate implemented; CI verification pending.

## Purpose

STEP-031 showed that recoverability, addressability, and lineage must be evaluated separately. STEP-032 asks whether evidence for those outcomes is independently credible and whether the measurement system can detect hidden information channels.

## Control families

### Positive control
A conventional persistence pathway is deliberately retained. Before observing results, the protocol expects all three dimensions to be established. Failure indicates that the measurement procedure, resolver, or evidence pipeline cannot reliably detect a known working pathway.

### Negative control
The assignment-bearing state is deliberately withheld from the resolver. Before observing results, the protocol expects abstention for all three dimensions. A confident answer is a warning of leakage, evaluator contamination, or an invalid negative-control construction. The negative control must use assignments independently generated and kept outside resolver-accessible channels.

### Leakage control
Inject known canaries into each declared channel family and independently monitor whether the canaries are detected. The canary inventory must cover the declared channel inventory. Failure to detect an injected canary is a control failure. Passing only shows sensitivity to the tested canaries and monitored channels; it cannot establish the absence of unknown channels.

## Independent evidence requirements

Each of the three dimensions requires a preregistered expectation, an observation, and an evidence reference. Evidence records identify a collector and custody reference and declare whether independent verification occurred. A reviewer must be distinct from both operator and evaluator. These are necessary governance checks, not cryptographic authentication of people, custody, or evidence.

## Gate outcomes

- **BLOCKED:** required control missing, duplicate identifiers/evidence references, or empty channel inventory.
- **INCOMPLETE:** missing observations, evidence, preregistration, reviewer independence, or incomplete channel canary coverage.
- **CONTROL_FAILURE:** an observed outcome contradicts its preregistered expectation or a canary was not detected.
- **ELIGIBLE_FOR_INDEPENDENT_REVIEW:** submitted control declarations are internally complete and match expectations. This is not authorization to run a primary trial.

## Key scientific safeguards

1. Positive-control success proves the instrument can detect the conventional pathway, not a novel one.
2. Negative-control success supports the validity of the tested null condition, not universal absence of information.
3. Leakage-control success is bounded by the channels and canaries actually tested.
4. Evidence references and independence flags are declarations until independently inspected.
5. A finite channel inventory cannot prove that all information-bearing channels have been discovered.
6. No control result establishes storage-independent existence or fundamental correspondence (H3).

## Limitations and authorization

This code audits a submitted plan; it does not run experiments, independently verify evidence, inspect physical systems, or authenticate chain of custody. It never authorizes the primary UIET-EXP-001 trial. Primary assignments remain ungenerated and the blinded experiment remains unauthorized pending actual isolation, independent review, leakage assessment, and approval.

## Next step

STEP-033 should create a reproducible synthetic control runner with separate evaluator and resolver processes, explicit canary injection, blinded test fixtures, and machine-readable audit outputs. It must remain a synthetic validation environment and not be represented as a primary experiment.