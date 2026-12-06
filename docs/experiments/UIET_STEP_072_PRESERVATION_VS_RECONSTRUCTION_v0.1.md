# UIET STEP-072 — Distinguishing preservation from reconstruction v0.1

## Research question

When the same exact target can be recovered through different routes, can the evaluator distinguish direct availability of a representation from reconstruction using constraints, and can it detect an undeclared direct channel?

## Implementation

Added `src/uiet/recovery_route_comparison.py`. The evaluator compares a common target payload against:
1. directly supplied declared artifacts;
2. directly supplied undeclared artifacts;
3. independently solvable GF(2) constraint sets from the existing STEP-067 mechanism.

The output records exact recovery routes, the STEP-069 inventory audit, the constraint solver's classification and recovered bytes, evidence references, and explicit dependencies/limitations. A reconstruction is counted only when the recovered bytes exactly equal the target. A full-rank solution yielding different bytes is not target recovery. Underdetermined or inconsistent constraints do not count as recovery.

## Tests

Added `tests/test_recovery_route_comparison.py` with 12 deterministic tests covering:
- declared direct representation;
- undeclared direct channel;
- nonmatching candidate;
- unobservable exact candidate;
- exact reconstruction from constraints;
- independent same-target reconstruction by two observers;
- constraints reconstructing a different payload;
- underdetermined constraints;
- simultaneous direct and reconstruction routes;
- empty target rejection;
- no-candidate/no-constraint result; and
- explicit finite-inventory limitation.

## Interpretation

The evaluator makes a crucial distinction observable in the model:
- **Preservation:** supplied artifact bytes already equal the target.
- **Reconstruction:** supplied equations uniquely determine the target, even though no direct target artifact is supplied.
- **Undeclared-channel recovery:** an artifact outside the declared inventory directly contains the target.

These routes may coexist. Constraint reconstruction is not information-free: the equations encode enough information to determine the payload. An undeclared channel demonstrates that the declared inventory was incomplete for the supplied candidate universe.

## Limitations

- The candidate universe is finite and caller-supplied.
- The equations are a deliberately explicit synthetic encoding, not a proposed physical mechanism.
- No automatic discovery of unknown channels, keys, transforms, or constraints occurs.
- Exact equality is byte-level; semantic equivalence is not assessed.
- No physical erasure, independent forensic collection, or primary blinded trial is performed.
- The results do not establish a carrier-free substrate or storage-independent existence.

## Files

- `src/uiet/recovery_route_comparison.py`
- `tests/test_recovery_route_comparison.py`
- `docs/experiments/UIET_STEP_072_PRESERVATION_VS_RECONSTRUCTION_v0.1.md`

No external system was contacted. No merge to `main` or deployment occurred.
