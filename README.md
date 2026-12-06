# Unified Information Existence Theory (UIET)

UIET is a research project exploring whether information could maintain existence, identity association, and continuity independently of conventional storage arrangements.

## Start here

- **Foundational Research Paper — Version 1.0:** docs/papers/UIET_Research_Paper_v1.0.md
- **Research Log:** docs/RESEARCH_LOG.md — chronological record of every meaningful step
- **Research Protocol:** docs/RESEARCH_PROTOCOL.md — mandatory workflow for experiments and claims
- **Continuity Experiment Protocol:** docs/experiments/UIET-EXP-001_CONTINUITY_PROTOCOL_v0.1.md
- **Step Research Record Template:** docs/templates/STEP_RESEARCH_RECORD_TEMPLATE.md
- **Phase 1 Computational Model:** docs/PHASE_1_MODEL.md
- **Research Boundaries:** docs/RESEARCH_BOUNDARIES.md

## Current status

**Phase 1 — Core computational model (experimental).**

The current Python engine models identity registration, information association, controlled access, information evolution, and manifestation. Its state is held in ordinary process memory. It does not demonstrate storage-independent existence.

## Run the tests

Python 3.11 or later is recommended. No third-party runtime dependencies are required.

    PYTHONPATH=src python -m unittest discover -s tests -v

**Verification:** The eight Phase 1 unit tests passed in GitHub Actions on 6 December 2026. See [workflow run 47628495480](https://github.com/Iamgetty/UIET/actions/runs/47628495480) and `docs/RESEARCH_LOG.md` (UIET-STEP-005). This verifies the tested software behaviours only; it is not evidence of storage-independent existence.

## Repository principles

1. Every meaningful step must be documented in the research log.
2. Every experiment must specify a hypothesis, method, controls, null model, result, and limitations.
3. Conceptual proposals, code behavior, experimental observations, and replicated results must remain distinct.
4. Negative and inconclusive results must be preserved.
5. No change is merged into main without review and approval.

UIET is currently a conceptual hypothesis and research programme, not an established scientific theory.
