# UIET STEP-070 — Transformed and fragmented channel recovery v0.1

## Research question

Can an information-bearing channel remain recoverable after the original byte sequence is encoded, compressed, reversibly transformed, or divided across multiple fragments?

## Implementation

Added `src/uiet/transformed_channel_audit.py`. It decodes a caller-declared sequence of reversible transformations and then feeds the resulting candidate artifacts into the STEP-069 bounded inventory audit.

Supported transforms:
- Base64 decoding.
- Zlib decompression with a maximum decoded-size limit.
- Repeating-key XOR decoding, where the key is supplied explicitly.

Fragmented representations:
- Fragments share a channel ID and representation ID.
- Each fragment carries an offset and common total length.
- Reconstruction requires complete byte coverage.
- Identical overlaps are accepted; conflicting overlaps, gaps, inconsistent total lengths, and out-of-range fragments are rejected.

The implementation records per-representation decode/reconstruction findings and invalid representation counts. The decoded artifact is then classified as declared, undeclared, or unobservable by the STEP-069 evaluator.

## Tests

Added `tests/test_transformed_channel_audit.py` with 19 deterministic tests covering:
- Base64, zlib and XOR hidden payloads.
- Chained transforms.
- Missing XOR key.
- Fragment reconstruction.
- Fragment gaps and conflicting overlaps.
- Identical overlaps.
- Unobservable transformed channels.
- Invalid Base64 and unknown transforms.
- Decoded-size enforcement and truncated-stream rejection.
- Inconsistent fragment lengths and invalid offsets.
- Ambiguous duplicate fragment records.
- Ambiguous multiple representations for one channel ID and empty candidate sets.

## Interpretation

A channel does not need to preserve the original byte sequence to remain information-bearing. If a reversible decoder and its necessary parameters are available, transformed bytes can reconstruct the target. Likewise, fragments can collectively carry the target even when no individual fragment contains it.

This is not evidence of storage-independent existence. The transform sequence, XOR key, fragment offsets, total length, and fragment bytes are all dependencies. The experiment demonstrates persistence through encoded or distributed representations, not the disappearance of representation.

## Limitations

- Only explicitly supported transforms are decoded; unknown encodings are not inferred.
- The evaluator receives transform metadata and keys from the caller.
- Fragment metadata and bytes are themselves information-bearing.
- Zlib size is bounded, but this is not a general-purpose sandbox for arbitrary untrusted codecs.
- No cryptographic authenticity, provenance, or trusted custody is established.
- The supplied candidate inventory may omit real channels.
- No primary blinded assignments or trials were generated or executed.

## Files

- `src/uiet/transformed_channel_audit.py`
- `tests/test_transformed_channel_audit.py`
- `docs/experiments/UIET_STEP_070_TRANSFORMED_FRAGMENTED_CHANNELS_v0.1.md`

No external system was contacted. No merge to `main` or deployment occurred.
