# UIET STEP-071 — Ablation of transformation keys and reconstruction dependencies v0.1

## Research question

When a transformed or fragmented channel remains recoverable, which decoding parameters and fragment records are actually necessary for that recovery?

## Implementation

Added `src/uiet/transform_dependency_ablation.py`. It runs the STEP-070 evaluator on a baseline representation and then after one controlled intervention:
- remove an XOR key from a selected fragment;
- remove one declared transform stage; or
- remove one fragment from a fragmented representation.

The result preserves both complete audits, records the dependency removed, and marks whether observed exact recovery was lost. The necessity label is deliberately scoped to the supplied representation and evaluator.

## Tests

Added `tests/test_transform_dependency_ablation.py` with 10 deterministic tests covering:
- removal of a required XOR key;
- removal of an unused key;
- removal of a Base64 transform stage;
- removal of a stage from a chained Base64/zlib pipeline;
- removal of a unique fragment;
- removal of a redundant overlapping fragment;
- out-of-range fragment index;
- wrong channel/index binding;
- out-of-range transform index; and
- boolean indices rejected as integers.

## Interpretation

The tests make the dependencies explicit. An encrypted/transformed payload is not independently recoverable merely because its bytes remain: a required key and transform description may be needed. Fragmented payload recovery similarly depends on sufficient fragments and reconstruction metadata. Redundant fragments can be removed without loss where the remaining fragments preserve full coverage.

This does not establish that these are the only possible decoding routes or that the candidate inventory is complete. A dependency is "necessary" only relative to the declared mechanism and tested input.

## Limitations

- Only one declared dependency is ablated per evaluation.
- Alternate decoders, keys, side channels, and unlisted fragments are not discovered.
- This is deterministic in-process simulation, not physical erasure or independent forensic validation.
- The experiment does not test the primary blinded protocol or prove storage-independent existence.

## Files

- `src/uiet/transform_dependency_ablation.py`
- `tests/test_transform_dependency_ablation.py`
- `docs/experiments/UIET_STEP_071_TRANSFORM_DEPENDENCY_ABLATION_v0.1.md`

No primary blinded assignments or trials were generated or executed. No external system was contacted. No merge to `main` or deployment occurred.
