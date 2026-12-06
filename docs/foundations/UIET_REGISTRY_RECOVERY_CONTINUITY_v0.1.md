# UIET STEP-040 — Registry recovery and continuity verification v0.1

**Status:** Implemented on the research branch; full GitHub Actions suite passed (319 tests).

## Research question

Can a registry be recovered from a transferred export after the original local registry is unavailable, while distinguishing a current snapshot from a valid but stale snapshot and from a conflicting or corrupted history?

## Recovery rule

A snapshot is considered current only when:
1. Its export passes schema, event-chain, and digest validation.
2. The anchor provider supplies a non-empty, validly authenticated history.
3. Every retained checkpoint passes signature and monotonic-history checks.
4. The snapshot matches the latest retained checkpoint, including event count, chain head, and exact export digest.

A snapshot matching an earlier retained checkpoint is classified as STALE_SNAPSHOT, not current. A snapshot that is ahead of the latest anchor or forks at an anchored event count is CONFLICTING_HISTORY. A malformed or tampered export is CORRUPT_SNAPSHOT. Missing history, invalid anchor history, provider failure, or ambiguity yields INDETERMINATE.

## Implementation

Added `src/uiet/registry_recovery.py`:
- `RecoveryStatus`: RECOVERED_CURRENT, STALE_SNAPSHOT, CONFLICTING_HISTORY, CORRUPT_SNAPSHOT, INDETERMINATE.
- `RecoveryResult`: status, snapshot/latest event counts, digest identifiers, issues, warnings, and explicit false non-claim flags.
- `recover_registry`: verifies the transferred snapshot against the complete retained checkpoint history and latest checkpoint.

Added `tests/test_registry_recovery.py` for current recovery, loss of the original local copy, stale snapshot detection, malformed and byte-corrupted exports, same-count fork detection, snapshots ahead of the anchor, invalid signatures, latest/history disagreement, missing history, provider unavailability, and explicit non-claims.

## Interpretation

This step models continuity verification through an independently queried checkpoint interface. It does not demonstrate that the provider is organizationally independent: the only provider used in tests is the STEP-039 in-memory test double. HMAC authenticates possession of a shared secret, not unique identity. Declared timestamps are not trusted timestamps.

A recovery failure is not evidence that information ceased to exist. INDETERMINATE deliberately means the available verification path cannot decide. A valid recovered registry demonstrates byte-level and chain consistency with the supplied checkpoint history; it does not establish storage-independent information existence, scientific truth, physical immutability, or exhaustive absence of alternate copies.

## Production requirements not implemented

A production deployment would require a separately administered durable provider, independently controlled signing keys, authenticated transport, append-only or transparency-log semantics, access controls, key rotation and revocation, independent backups, recovery procedures, monitoring, and a retention policy. Provider compromise, key compromise, incomplete history, and coordinated rewriting remain threat cases requiring external governance and audit.

No external service was contacted. No primary UIET-EXP-001 assignments or trials were generated or executed. No merge to main or deployment occurred.


## Automated verification

GitHub Actions run [47640163095](https://github.com/Iamgetty/UIET/actions/runs/47640163095) completed successfully on the research branch. The `unit-tests` job (ID `146052483238`) reported **319 tests run; OK**. The first run exposed a test-fixture error: two independently constructed registries had equal event counts, so the monotonic provider correctly rejected the second checkpoint. The fixture was corrected to make the earlier checkpoint a genuine prefix of the current registry; the rerun passed.

This verifies the implementation and its tests only. The provider remains an in-memory test double, and no independent production custody or storage-independent existence is demonstrated.
