# UIET STEP-069 — Incomplete dependency inventories and hidden-channel injection v0.1

## Research question

Can a continuity evaluator incorrectly conclude that a declared dependency was eliminated when an undeclared information-bearing channel still contains the exact target payload?

## Model

Added `src/uiet/channel_inventory_audit.py`. It accepts a finite candidate artifact set, a declared channel-ID inventory, a target payload, and an explicit evaluator-observability flag for each candidate.

For every candidate it records whether the channel is declared, whether it can be observed, and whether its bytes exactly match the target. Exact byte equality is used deliberately: partial payloads and unrelated bytes do not count as exact recovery.

The audit distinguishes:
- declared exact matches;
- undeclared exact matches discovered by the evaluator;
- undeclared channels that are present in the supplied candidate set but unobservable;
- undeclared nonmatching artifacts; and
- malformed artifacts.

The result includes a SHA-256 digest of the target, counts of declared and discovered undeclared matches, a bounded-inventory coverage indicator, and whether exact recovery is possible from the observed candidates.

## Adversarial scenarios tested

1. A declared channel carries the target.
2. An undeclared hidden-cache artifact carries the exact target and is discovered.
3. An undeclared channel carries the target but is explicitly unobservable.
4. An undeclared artifact contains unrelated bytes and is not mislabelled as a contradiction.
5. Multiple undeclared replicas carry the same target.
6. No observed candidate contains the exact target.
7. A partial byte sequence is not accepted as exact recovery.
8. Empty targets, empty/duplicate IDs, duplicate candidate IDs, malformed artifacts, empty identifiers, and empty artifact payloads are handled.
9. An unobservable declared channel does not count as observed recovery.
10. The target digest is checked against SHA-256.

## Interpretation

The model demonstrates a key failure mode in dependency-ablation research: removal from a declared inventory is not equivalent to removal from the system. If an undeclared candidate carries the exact payload and remains observable, reconstruction can continue. If a candidate is unobservable, this evaluator cannot use it and cannot infer that it is absent.

The `bounded_inventory_complete` field means only that every artifact in the supplied finite candidate set is listed in the declared inventory. It does **not** mean the real-world inventory is complete. No finite list supplied by the experimenter can prove, by itself, that no additional channel exists.

## Limitations

- This is a deterministic simulation, not a live-system forensic scanner or physical erasure test.
- The candidate artifact universe is supplied by the caller.
- The observability flag is an explicit input, not a measurement of actual observability.
- Exact byte matching does not cover transformed, encrypted, compressed, encoded, or partial channels unless they are decoded into candidate payload bytes before the audit.
- The model does not prove or disprove an independent informational substrate.
- No primary blinded assignments or trials were generated or executed.

## Files

- `src/uiet/channel_inventory_audit.py`
- `tests/test_channel_inventory_audit.py`
- `docs/experiments/UIET_STEP_069_INCOMPLETE_INVENTORY_HIDDEN_CHANNELS_v0.1.md`

No merge to `main`, deployment, or external system action occurred.
