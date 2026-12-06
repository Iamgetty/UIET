"""STEP-070: detect transformed and fragmented information-bearing channels.

The decoder supports explicitly declared reversible transforms only. Transform
keys and fragment metadata are dependencies and are not treated as free
information. No general-purpose inference of unknown encodings is attempted.
"""
from __future__ import annotations

import base64
import binascii
import zlib
from dataclasses import dataclass
from enum import Enum
from typing import Sequence

from .channel_inventory_audit import ChannelArtifact, InventoryAudit, audit_channel_inventory


class Transform(str, Enum):
    BASE64 = "base64"
    ZLIB = "zlib"
    XOR = "xor"


@dataclass(frozen=True, slots=True)
class EncodedChannelFragment:
    channel_id: str
    representation_id: str
    payload: bytes
    transforms: tuple[Transform, ...] = ()
    xor_key: bytes | None = None
    offset: int = 0
    total_length: int | None = None
    evaluator_can_observe: bool = True


@dataclass(frozen=True, slots=True)
class TransformFinding:
    channel_id: str
    representation_id: str
    decoded: bool
    reconstructed: bool
    payload: bytes | None
    reason: str


@dataclass(frozen=True, slots=True)
class TransformAudit:
    inventory_audit: InventoryAudit
    transform_findings: tuple[TransformFinding, ...]
    invalid_representation_count: int
    limitations: tuple[str, ...]


def audit_transformed_channels(
    *,
    target_payload: bytes,
    declared_channel_ids: Sequence[str],
    representations: Sequence[EncodedChannelFragment],
    max_decoded_bytes: int = 1_048_576,
) -> TransformAudit:
    """Decode declared transform chains, reassemble fragments, then audit channels."""
    if not isinstance(target_payload, bytes) or not target_payload:
        raise ValueError("Target payload must be non-empty bytes.")
    if not isinstance(max_decoded_bytes, int) or isinstance(max_decoded_bytes, bool) or max_decoded_bytes < 1:
        raise ValueError("max_decoded_bytes must be a positive integer.")
    if any(not isinstance(item, EncodedChannelFragment) for item in representations):
        raise ValueError("Representations must be EncodedChannelFragment instances.")

    groups: dict[tuple[str, str], list[EncodedChannelFragment]] = {}
    for item in representations:
        if not item.channel_id.strip() or not item.representation_id.strip():
            raise ValueError("Channel and representation IDs must be non-empty.")
        groups.setdefault((item.channel_id, item.representation_id), []).append(item)

    channel_ids = [channel_id for channel_id, _ in groups]
    if len(channel_ids) != len(set(channel_ids)):
        raise ValueError("Each channel ID must identify exactly one encoded representation.")

    decoded_artifacts = []
    findings = []
    invalid = 0
    for (channel_id, representation_id), fragments in sorted(groups.items()):
        try:
            decoded_parts = []
            for fragment in fragments:
                decoded = _decode(fragment, max_decoded_bytes)
                decoded_parts.append((fragment, decoded))
            if len(fragments) == 1 and fragments[0].total_length is None:
                payload = decoded_parts[0][1]
            else:
                payload = _assemble(decoded_parts, max_decoded_bytes)
            observable = all(item.evaluator_can_observe for item in fragments)
            decoded_artifacts.append(ChannelArtifact(
                channel_id, payload, evaluator_can_observe=observable
            ))
            findings.append(TransformFinding(
                channel_id, representation_id, True, True, payload, "decoded"
            ))
        except (ValueError, binascii.Error, zlib.error) as exc:
            invalid += 1
            findings.append(TransformFinding(
                channel_id, representation_id, False, False, None, str(exc)
            ))

    inventory = audit_channel_inventory(
        target_payload=target_payload,
        declared_channel_ids=declared_channel_ids,
        candidate_artifacts=tuple(decoded_artifacts),
    )
    return TransformAudit(
        inventory,
        tuple(findings),
        invalid,
        (
            "Only the explicitly supported and declared transform chain is decoded.",
            "XOR keys, transform descriptions, offsets, and total lengths are information-bearing dependencies.",
            "Unknown transforms and undiscovered representations are outside this audit.",
            "Successful decoding demonstrates recoverability from supplied representations, not storage-independent existence.",
        ),
    )


def _decode(fragment: EncodedChannelFragment, limit: int) -> bytes:
    if not isinstance(fragment.payload, bytes) or not fragment.payload:
        raise ValueError("Encoded fragment payload must be non-empty bytes.")
    if not isinstance(fragment.offset, int) or isinstance(fragment.offset, bool) or fragment.offset < 0:
        raise ValueError("Fragment offset must be a non-negative integer.")
    value = fragment.payload
    for transform in fragment.transforms:
        if not isinstance(transform, Transform):
            raise ValueError("Unknown transform.")
        if transform is Transform.BASE64:
            value = base64.b64decode(value, validate=True)
        elif transform is Transform.ZLIB:
            decoder = zlib.decompressobj()
            value = decoder.decompress(value, limit + 1)
            if len(value) > limit or decoder.unconsumed_tail:
                raise ValueError("Decoded payload exceeds size limit.")
            value += decoder.flush()
            if len(value) > limit:
                raise ValueError("Decoded payload exceeds size limit.")
            if not decoder.eof:
                raise ValueError("Compressed payload is incomplete.")
        elif transform is Transform.XOR:
            if not isinstance(fragment.xor_key, bytes) or not fragment.xor_key:
                raise ValueError("XOR transform requires a non-empty key.")
            value = bytes(byte ^ fragment.xor_key[i % len(fragment.xor_key)]
                          for i, byte in enumerate(value))
        if len(value) > limit:
            raise ValueError("Decoded payload exceeds size limit.")
    return value


def _assemble(parts: Sequence[tuple[EncodedChannelFragment, bytes]], limit: int) -> bytes:
    lengths = {item.total_length for item, _ in parts}
    if len(lengths) != 1 or None in lengths:
        raise ValueError("All fragments must declare the same total length.")
    total = next(iter(lengths))
    if not isinstance(total, int) or isinstance(total, bool) or total < 1 or total > limit:
        raise ValueError("Invalid fragment total length.")
    output = bytearray(total)
    covered = bytearray(total)
    for fragment, payload in parts:
        end = fragment.offset + len(payload)
        if end > total:
            raise ValueError("Fragment extends beyond declared total length.")
        for index, byte in enumerate(payload, fragment.offset):
            if covered[index] and output[index] != byte:
                raise ValueError("Overlapping fragments contain conflicting bytes.")
            output[index] = byte
            covered[index] = 1
    if not all(covered):
        raise ValueError("Fragment set does not cover the complete representation.")
    return bytes(output)
