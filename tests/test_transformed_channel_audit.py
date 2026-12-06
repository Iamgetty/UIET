import base64
import unittest
import zlib

from uiet.transformed_channel_audit import (
    EncodedChannelFragment, Transform, audit_transformed_channels,
)


class TransformedChannelAuditTests(unittest.TestCase):
    def test_base64_hidden_channel_is_discovered(self):
        result = audit_transformed_channels(
            target_payload=b"BLUE",
            declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "cache", "r1", base64.b64encode(b"BLUE"), (Transform.BASE64,),
            ),),
        )
        self.assertEqual(result.inventory_audit.undeclared_match_count, 1)
        self.assertTrue(result.transform_findings[0].decoded)

    def test_zlib_compressed_payload_is_discovered(self):
        result = audit_transformed_channels(
            target_payload=b"BLUE" * 50,
            declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "compressed-cache", "r1", zlib.compress(b"BLUE" * 50),
                (Transform.ZLIB,),
            ),),
        )
        self.assertEqual(result.inventory_audit.undeclared_match_count, 1)

    def test_xor_requires_key_and_decodes(self):
        payload = b"RED"
        key = b"key"
        encrypted = bytes(byte ^ key[i % len(key)] for i, byte in enumerate(payload))
        result = audit_transformed_channels(
            target_payload=payload, declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "xor-cache", "r1", encrypted, (Transform.XOR,), xor_key=key,
            ),),
        )
        self.assertEqual(result.inventory_audit.undeclared_match_count, 1)

    def test_missing_xor_key_is_invalid(self):
        result = audit_transformed_channels(
            target_payload=b"X", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "xor-cache", "r1", b"Y", (Transform.XOR,),
            ),),
        )
        self.assertEqual(result.invalid_representation_count, 1)
        self.assertFalse(result.inventory_audit.exact_recovery_possible_from_observed)

    def test_transform_chain_decodes_in_declared_order(self):
        encoded = base64.b64encode(zlib.compress(b"payload"))
        result = audit_transformed_channels(
            target_payload=b"payload", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "chain", "r1", encoded, (Transform.BASE64, Transform.ZLIB),
            ),),
        )
        self.assertEqual(result.inventory_audit.undeclared_match_count, 1)

    def test_fragmented_payload_reassembles(self):
        result = audit_transformed_channels(
            target_payload=b"ABCDEFGH", declared_channel_ids=("primary",),
            representations=(
                EncodedChannelFragment("fragment-store", "r1", b"ABCD", offset=0, total_length=8),
                EncodedChannelFragment("fragment-store", "r1", b"EFGH", offset=4, total_length=8),
            ),
        )
        self.assertEqual(result.inventory_audit.undeclared_match_count, 1)
        self.assertEqual(result.transform_findings[0].payload, b"ABCDEFGH")

    def test_fragment_gap_is_invalid(self):
        result = audit_transformed_channels(
            target_payload=b"ABCDEFGH", declared_channel_ids=("primary",),
            representations=(
                EncodedChannelFragment("fragment-store", "r1", b"ABCD", offset=0, total_length=8),
                EncodedChannelFragment("fragment-store", "r1", b"GH", offset=6, total_length=8),
            ),
        )
        self.assertEqual(result.invalid_representation_count, 1)
        self.assertFalse(result.inventory_audit.exact_recovery_possible_from_observed)

    def test_conflicting_overlap_is_invalid(self):
        result = audit_transformed_channels(
            target_payload=b"ABCD", declared_channel_ids=("primary",),
            representations=(
                EncodedChannelFragment("fragment-store", "r1", b"ABC", offset=0, total_length=4),
                EncodedChannelFragment("fragment-store", "r1", b"XD", offset=2, total_length=4),
            ),
        )
        self.assertEqual(result.invalid_representation_count, 1)

    def test_identical_overlap_is_accepted(self):
        result = audit_transformed_channels(
            target_payload=b"ABCD", declared_channel_ids=("primary",),
            representations=(
                EncodedChannelFragment("fragment-store", "r1", b"ABC", offset=0, total_length=4),
                EncodedChannelFragment("fragment-store", "r1", b"CD", offset=2, total_length=4),
            ),
        )
        self.assertEqual(result.inventory_audit.undeclared_match_count, 1)

    def test_unobservable_transformed_channel_is_not_observed_recovery(self):
        result = audit_transformed_channels(
            target_payload=b"BLUE", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "hidden", "r1", base64.b64encode(b"BLUE"), (Transform.BASE64,),
                evaluator_can_observe=False,
            ),),
        )
        self.assertEqual(result.inventory_audit.unobserved_undeclared_count, 1)
        self.assertFalse(result.inventory_audit.exact_recovery_possible_from_observed)

    def test_invalid_base64_is_rejected(self):
        result = audit_transformed_channels(
            target_payload=b"X", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "bad", "r1", b"not-base64!", (Transform.BASE64,),
            ),),
        )
        self.assertEqual(result.invalid_representation_count, 1)

    def test_decoded_size_limit_is_enforced(self):
        result = audit_transformed_channels(
            target_payload=b"A" * 1000, declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "large", "r1", zlib.compress(b"A" * 1000), (Transform.ZLIB,),
            ),),
            max_decoded_bytes=100,
        )
        self.assertEqual(result.invalid_representation_count, 1)

    def test_mixed_fragment_total_lengths_are_rejected(self):
        result = audit_transformed_channels(
            target_payload=b"ABCD", declared_channel_ids=("primary",),
            representations=(
                EncodedChannelFragment("f", "r1", b"AB", offset=0, total_length=4),
                EncodedChannelFragment("f", "r1", b"CD", offset=2, total_length=5),
            ),
        )
        self.assertEqual(result.invalid_representation_count, 1)

    def test_unknown_transform_is_rejected(self):
        result = audit_transformed_channels(
            target_payload=b"X", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "unknown", "r1", b"X", ("custom",),
            ),),
        )
        self.assertEqual(result.invalid_representation_count, 1)

    def test_invalid_fragment_offset_is_rejected(self):
        result = audit_transformed_channels(
            target_payload=b"AB", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "f", "r1", b"AB", offset=-1, total_length=2,
            ),),
        )
        self.assertEqual(result.invalid_representation_count, 1)

    def test_duplicate_representation_fragments_can_not_be_ambiguous(self):
        result = audit_transformed_channels(
            target_payload=b"AB", declared_channel_ids=("primary",),
            representations=(
                EncodedChannelFragment("f", "r1", b"AB"),
                EncodedChannelFragment("f", "r1", b"AB"),
            ),
        )
        self.assertEqual(result.invalid_representation_count, 1)

    def test_no_candidate_channels_produces_no_recovery(self):
        result = audit_transformed_channels(
            target_payload=b"AB", declared_channel_ids=("primary",),
            representations=(),
        )
        self.assertFalse(result.inventory_audit.exact_recovery_possible_from_observed)


    def test_truncated_zlib_stream_is_rejected(self):
        compressed = zlib.compress(b"BLUE")
        result = audit_transformed_channels(
            target_payload=b"BLUE", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "truncated", "r1", compressed[:-2], (Transform.ZLIB,),
            ),),
        )
        self.assertEqual(result.invalid_representation_count, 1)

    def test_multiple_representations_for_same_channel_id_are_rejected(self):
        with self.assertRaises(ValueError):
            audit_transformed_channels(
                target_payload=b"BLUE", declared_channel_ids=("primary",),
                representations=(
                    EncodedChannelFragment("cache", "r1", b"BLUE"),
                    EncodedChannelFragment("cache", "r2", base64.b64encode(b"BLUE"), (Transform.BASE64,)),
                ),
            )


if __name__ == "__main__":
    unittest.main()
