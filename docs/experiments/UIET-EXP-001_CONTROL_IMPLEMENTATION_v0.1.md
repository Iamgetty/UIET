# UIET-EXP-001 — Conventional Control Implementation Notes

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Implemented in code; automated verification pending  
**Related protocol:** [UIET-EXP-001 — Continuity Under Representation Removal](UIET-EXP-001_CONTINUITY_PROTOCOL_v0.1.md)

## Purpose

Implement ordinary persistence controls needed to calibrate the continuity experiment. These controls show how expected recovery changes when conventional state is retained, restarted, or removed.

This implementation is not a proposed UIET substrate and does not demonstrate storage-independent information existence.

## Implemented controls

| Control | State location | Expected after new instance | Expected after removal |
|---|---|---|---|
| In-memory | Python object memory | Lost | Lost |
| JSON file | Local JSON file | Retained | Lost after file deletion |
| SQLite | Local SQLite database | Retained | Lost after database deletion |
| No-state negative control | None | Unavailable | Unavailable |

The implementation is in `src/uiet/continuity_controls.py`. Automated checks are in `tests/test_continuity_controls.py`.

## What these controls can establish

- The test harness can distinguish process-local state from file-backed and database-backed state.
- Restart survival can be attributed to an identified conventional representation.
- Removal of the tested file or database removes the corresponding recovery path under the test conditions.
- A no-state control does not recover arbitrary identity-value assignments when no mapping or reconstruction input is supplied.

## What these controls cannot establish

- They do not exhaust every possible state-bearing channel.
- They do not prove that all representations have been removed from a real system.
- They do not test an independent informational substrate.
- They do not show that arbitrary information can be recovered after every representation has been removed.
- They do not establish or disprove UIET as an ontological proposition.

## Next validation

Run the full unit suite in CI. If it passes, record the exact workflow result. Then add blinded random assignment and evaluator separation before attempting any representation-removal trial. The assignment key must remain outside the system under test and must not leak through test data, identifiers, environment variables, logs, seeds, or operator knowledge.
