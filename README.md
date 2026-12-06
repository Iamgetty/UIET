# Unified Information Existence Theory (UIET)

UIET is a research project exploring a question:

> Can information maintain identity, continuity, and accessibility without its continued existence depending on conventional storage?

This repository begins with a deliberately modest computational research prototype. It separates identity, information association, authorization, and manifestation so that these concepts can be examined independently.

## Current status

**Phase 1 — Core computational model (experimental).**

The current engine is an in-memory reference implementation. It demonstrates identity registration, information association, controlled access, information evolution, and manifestation. It does **not** demonstrate storage-independent existence: its state is held in ordinary process memory and disappears when the process ends.

That limitation is intentional and documented. We must not mistake a simulation of UIET concepts for evidence that the central hypothesis is true.

## Core concepts

- **Identity:** an addressable identity within the experiment.
- **Association:** a relationship between an identity and an information value.
- **Continuity:** the association retains its identifier as its information evolves.
- **Recognition:** establishing that an identity is known to the engine.
- **Authorization:** checking whether that identity may perform an operation on an association.
- **Manifestation:** returning an information value after recognition and authorization.

## Run the tests

Python 3.11 or later is recommended. No third-party runtime dependencies are required.

    PYTHONPATH=src python -m unittest discover -s tests -v

## Research boundaries

Read [Research Boundaries](docs/RESEARCH_BOUNDARIES.md) before interpreting experimental results. In particular, passing these tests validates software behavior only; it does not validate a non-conventional informational domain.

## Development approach

We will define hypotheses, implement the smallest experiment that can test each one, document the assumptions, and record results—including negative results. The research engine must never label conventional memory, files, databases, caches, or backups as storage-independent existence.
