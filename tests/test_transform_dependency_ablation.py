import base64
import unittest
import zlib

from uiet.transformed_channel_audit import EncodedChannelFragment, Transform
from uiet.transform_dependency_ablation import (
    ablate_fragment, ablate_transform_stage, ablate_xor_key,
)


class TransformDependencyAblationTests(unittest.TestCase):
    def test_removing_required_xor_key_loses_recovery(self):
        key = b"k"
        encoded = bytes(byte ^ key[0] for byte in b"BLUE")
        result = ablate_xor_key(
            target_payload=b"BLUE", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "cache", "r1", encoded, (Transform.XOR,), xor_key=key,
            ),),
            channel_id="cache", fragment_index=0,
        )
        self.assertTrue(result.recovery_lost)
        self.assertTrue(result.necessary_in_this_case)
        self.assertEqual(result.ablated.invalid_representation_count, 1)

    def test_removing_unused_xor_key_does_not_change_recovery(self):
        result = ablate_xor_key(
            target_payload=b"BLUE", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment("cache", "r1", b"BLUE"),),
            channel_id="cache", fragment_index=0,
        )
        self.assertFalse(result.recovery_lost)
        self.assertTrue(result.ablated.inventory_audit.exact_recovery_possible_from_observed)

    def test_removing_base64_stage_leaves_encoded_bytes_not_target(self):
        result = ablate_transform_stage(
            target_payload=b"BLUE", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "cache", "r1", base64.b64encode(b"BLUE"), (Transform.BASE64,),
            ),),
            channel_id="cache", fragment_index=0, transform_index=0,
        )
        self.assertTrue(result.recovery_lost)
        self.assertEqual(result.ablated.invalid_representation_count, 0)

    def test_removing_one_of_two_stages_can_make_chain_invalid(self):
        result = ablate_transform_stage(
            target_payload=b"payload", declared_channel_ids=("primary",),
            representations=(EncodedChannelFragment(
                "cache", "r1", base64.b64encode(zlib.compress(b"payload")),
                (Transform.BASE64, Transform.ZLIB),
            ),),
            channel_id="cache", fragment_index=0, transform_index=0,
        )
        self.assertTrue(result.recovery_lost)

    def test_removing_unique_fragment_loses_recovery(self):
        result = ablate_fragment(
            target_payload=b"ABCDEFGH", declared_channel_ids=("primary",),
            representations=(
                EncodedChannelFragment("store", "r1", b"ABCD", offset=0, total_length=8),
                EncodedChannelFragment("store", "r1", b"EFGH", offset=4, total_length=8),
            ),
            channel_id="store", fragment_index=1,
        )
        self.assertTrue(result.recovery_lost)

    def test_removing_redundant_overlapping_fragment_preserves_recovery(self):
        result = ablate_fragment(
            target_payload=b"ABCD", declared_channel_ids=("primary",),
            representations=(
                EncodedChannelFragment("store", "r1", b"ABCD", offset=0, total_length=4),
                EncodedChannelFragment("store", "r1", b"ABC", offset=0, total_length=4),
            ),
            channel_id="store", fragment_index=1,
        )
        self.assertFalse(result.recovery_lost)
        self.assertEqual(result.ablated.inventory_audit.findings[0].matches_target, True)

    def test_fragment_index_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            ablate_fragment(
                target_payload=b"X", declared_channel_ids=("primary",),
                representations=(EncodedChannelFragment("c", "r", b"X"),),
                channel_id="c", fragment_index=2,
            )

    def test_wrong_channel_for_fragment_index_is_rejected(self):
        with self.assertRaises(ValueError):
            ablate_xor_key(
                target_payload=b"X", declared_channel_ids=("primary",),
                representations=(EncodedChannelFragment("c", "r", b"X"),),
                channel_id="other", fragment_index=0,
            )

    def test_transform_index_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            ablate_transform_stage(
                target_payload=b"X", declared_channel_ids=("primary",),
                representations=(EncodedChannelFragment("c", "r", b"X"),),
                channel_id="c", fragment_index=0, transform_index=0,
            )

    def test_boolean_index_is_rejected(self):
        with self.assertRaises(ValueError):
            ablate_fragment(
                target_payload=b"X", declared_channel_ids=("primary",),
                representations=(EncodedChannelFragment("c", "r", b"X"),),
                channel_id="c", fragment_index=True,
            )


if __name__ == "__main__":
    unittest.main()
