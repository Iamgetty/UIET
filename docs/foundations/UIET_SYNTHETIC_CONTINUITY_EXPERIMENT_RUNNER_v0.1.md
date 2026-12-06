# UIET STEP-033 — Synthetic Continuity Experiment Runner v0.1

**Date:** 2026-12-06  
**Status:** Implemented as a local synthetic runner; CI verification pending.

## Objective

Integrate a deterministic evaluator fixture, separate-process resolver, three control conditions, and machine-readable output. The runner is explicitly synthetic and is not the preregistered UIET-EXP-001 primary experiment.

## Components

1. **Evaluator:** creates opaque tokens and a seeded private assignment map in the parent process.
2. **Resolver:** a child Python process receives JSON Lines requests containing only `identity_token`. It returns BLUE, RED, or ABSTAIN.
3. **Positive control:** a conventional identity-to-value mapping is deliberately supplied as resolver-side state. It should recover all assignments.
4. **Negative control:** resolver-side mapping is empty. It should abstain for every query.
5. **Leakage control:** a declared canary is supplied through an isolated environment channel. The harness checks that the canary is observed and that ordinary queries do not receive unexpected answers.
6. **Auditor:** compares outputs to the private evaluator assignments and produces aggregate control summaries and a canonical public response artifact.

## Reproducibility and data separation

The seed and trial count are explicit. The same seed and count reproduce the same tokens, assignments, responses, public artifact and digest. The public artifact contains trial IDs and resolver responses only. The evaluator assignment map and opaque tokens are not serialized into the public artifact or report.

The child process is launched with `shell=False`, a timeout, a restricted environment containing only the process path, encoding, resolver state and explicit canary state. This is process/API separation for a synthetic demonstration, not a security boundary.

## Expected controls

- Positive: 100% exact recovery using the intentionally supplied conventional mapping.
- Negative: 100% abstention with no mapping.
- Leakage: the explicit canary must be detected, while ordinary queries in the leakage run must abstain.

Control success verifies only that the synthetic harness behaves as programmed. It does not validate a novel continuity mechanism.

## Limitations

The resolver runs on the same host under the same user authority. The parent process constructs resolver state and launches the child. This does not provide independent custody, hostile-host isolation, network/side-channel coverage, verified erasure, or blinded independent evaluation. The canary covers one explicit environment channel only. No physical intervention occurs.

No primary assignments were generated for UIET-EXP-001, no blinded primary trial was run, and this runner does not authorize one. No merge to main or deployment occurred.

## Next step

STEP-034 should add intervention scenarios to this runner: preserve/remove representation, decoder, identity index, process state, and history, while reporting recoverability, addressability and lineage separately. The scenarios must remain synthetic and avoid presenting simulated removal as physical erasure.