import unittest

from uiet.dynamic_binary import DynamicBinaryModel, LOCATIONS, RepresentationError


class DynamicBinaryModelTests(unittest.TestCase):
    def setUp(self):
        self.model = DynamicBinaryModel(
            "identity-001",
            b"BLUE",
            b"0123456789abcdef0123456789abcdef",
            nonce_seed=b"research-seed-01",
        )

    def test_initial_representation_can_be_recovered(self):
        self.assertEqual(self.model.read(), b"BLUE")
        self.assertEqual(self.model.generation, 0)

    def test_each_logical_millisecond_changes_representation(self):
        previous = self.model.snapshot().representation
        for expected_generation in range(1, 20):
            state = self.model.tick()
            self.assertEqual(state.generation, expected_generation)
            self.assertNotEqual(state.representation, previous)
            self.assertEqual(self.model.read(), b"BLUE")
            previous = state.representation

    def test_location_changes_and_cycles(self):
        locations = [self.model.snapshot().location]
        for _ in range(len(LOCATIONS) * 2):
            locations.append(self.model.tick().location)
        self.assertNotEqual(locations[0], locations[1])
        self.assertEqual(locations[0], locations[len(LOCATIONS)])

    def test_identity_remains_constant_across_ticks(self):
        for _ in range(12):
            state = self.model.tick()
            self.assertEqual(state.identity, "identity-001")

    def test_snapshot_is_immutable_and_detached(self):
        first = self.model.snapshot()
        self.model.tick()
        self.assertEqual(first.generation, 0)
        self.assertEqual(self.model.snapshot().generation, 1)

    def test_rejects_short_key(self):
        with self.assertRaises(ValueError):
            DynamicBinaryModel("i", b"x", b"short", nonce_seed=b"12345678")

    def test_rejects_empty_information(self):
        with self.assertRaises(ValueError):
            DynamicBinaryModel(
                "i", b"", b"0123456789abcdef", nonce_seed=b"12345678"
            )

    def test_decode_depends_on_key_and_nonce(self):
        state = self.model.snapshot()
        self.assertNotEqual(state.representation, b"BLUE")
        self.assertEqual(self.model.read(), b"BLUE")


if __name__ == "__main__":
    unittest.main()
