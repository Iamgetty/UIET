# UIET STEP-038 — Portable Registry Transfer and External Continuity Anchoring v0.1

**Date:** 2026-12-06  
**Status:** Implemented on research branch; full CI verification passed (291 tests).

## Research question

Can a registry be exported, transferred, reconstructed and checked against a separately retained checkpoint, so that alteration or truncation of the transferred history is detectable?

## Canonical export

`export_registry` emits deterministic UTF-8 JSON with schema identifier `uiet.registry.export.v1`, event count, chain head, and ordered events. JSON keys are sorted, separators compacted, ASCII escaping enabled, and one final newline included. The export contains event metadata and digests, not raw evidence payload bytes.

`import_registry` validates the schema and exact structural fields, reconstructs immutable event payload mappings, checks event count and head digest, and runs the full STEP-037 chain verifier before returning a registry. Invalid exports raise `ExportError`.

## Checkpoint record

`create_head_checkpoint` creates a record containing schema, anchor identifier, event count, chain head digest, declared checkpoint time, and SHA-256 of the exact export bytes. The record is intended to be retained independently by a custodian or anchoring service.

`verify_transferred_registry` checks the transferred bytes against both the checkpoint's export digest and the reconstructed registry's event count/head. A truncated export, changed byte, altered event, reordered event, or inconsistent checkpoint is rejected.

## Critical trust boundary

This module creates checkpoint records; it does not publish them, sign them, or obtain a trusted timestamp. A checkpoint stored beside the export is not an independent anchor. Its security value depends on separate retention and control of the checkpoint. The result explicitly reports `external_anchor_authenticated=False` and `trusted_timestamp_established=False`.

## Tests

Sixteen tests cover deterministic export, round-trip transfer, invalid JSON/schema, event tampering/reordering, count/head mismatch, valid independent-checkpoint comparison, tail truncation, byte changes, checkpoint-head alteration, empty registries, required checkpoint metadata, and non-claims.

## Interpretation

Successful verification establishes that the transferred registry matches the supplied checkpoint under the implemented digest rules. It does not prove the evidence is scientifically true, that a real external custodian retained the checkpoint, that the checkpoint time is trustworthy, or that the underlying storage is immutable.

## Next step

STEP-039 should define a pluggable anchor-provider contract and a test-only local provider, then specify what production anchoring requires: independent operator, authenticated checkpoint publication, retention policy, key management, trusted timestamp source if needed, and recovery procedures. No external service should be treated as configured until a real integration is explicitly selected and tested.
