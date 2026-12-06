import unittest

from uiet.chained_binary import ChainedBinaryModel, ChainRecoveryError
from uiet.dynamic_binary import LOCATIONS


class ChainedBinaryModelTests(unittest.TestCase):
    def setUp(self):
        self.key = b"0123456789abcdef0123456789abcdef"
        self.seed = b"research-seed-01"
        self.model = ChainedBinaryModel(
            "identity-CHAIN-01", b"BLUE", self.key, nonce_seed=self.seed
        )

    def test_initial_state_recovers_original(self):
        self.assertEqual(self.model.read(), b"BLUE")
        self.assertEqual(self.model.generation, 0)

    def test_successor_is_derived_and_changes_each_tick(self):
        previous = self.model.snapshot().representation
        for expected in range(1, 20):
            current = self.model.tick()
            self.assertEqual(current.generation, expected)
            self.assertNotEqual(current.representation, previous)
            self.assertEqual(self.model.read(), b"BLUE")
            previous = current.representation

    def test_only_one_active_representation_is_retained(self):
        for _ in range(25):
            self.model.tick()
            self.assertEqual(self.model.retained_representation_count, 1)

    def test_identity_is_invariant(self):
        for _ in range(10):
            self.assertEqual(self.model.tick().identity, "identity-CHAIN-01")

    def test_location_rotates(self):
        initial = self.model.snapshot().location
        following = self.model.tick().location
        self.assertNotEqual(initial, following)
        for _ in range(len(LOCATIONS) - 1):
            state = self.model.tick()
        self.assertEqual(state.location, initial)

    def test_snapshot_is_detached(self):
        old = self.model.snapshot()
        self.model.tick()
        self.assertEqual(old.generation, 0)
        self.assertNotEqual(old.representation, self.model.snapshot().representation)

    def test_seed_changes_the_representation_sequence(self):
        alternative = ChainedBinaryModel(
            "identity-CHAIN-01", b"BLUE", self.key, nonce_seed=b"other-seed-000"
        )
        for _ in range(4):
            self.model.tick()
            alternative.tick()
        self.assertNotEqual(
            alternative.snapshot().representation, self.model.snapshot().representation
        )
        self.assertEqual(self.model.read(), b"BLUE")
        self.assertEqual(alternative.read(), b"BLUE")

    def test_rejects_short_key(self):
        with self.assertRaises(ValueError):
            ChainedBinaryModel("i", b"x", b"short", nonce_seed=b"12345678")

    def test_rejects_empty_information(self):
        with self.assertRaises(ValueError):
            ChainedBinaryModel("i", b"", self.key, nonce_seed=self.seed)


if __name__ == "__main__":
    unittest.main()
