"""Tests for the explicit correspondence control (UIET STEP-025)."""
import unittest

from uiet.correspondence import CorrespondenceLedger


class CorrespondenceLedgerTests(unittest.TestCase):
    def setUp(self):
        self.ledger = CorrespondenceLedger()

    def test_equal_payloads_keep_distinct_correspondence(self):
        left = self.ledger.associate("identity-A", b"BLUE")
        right = self.ledger.associate("identity-B", b"BLUE")
        self.assertEqual(left.information, right.information)
        self.assertNotEqual(left.correspondence_id, right.correspondence_id)
        self.assertEqual(self.ledger.resolve("identity-A").correspondence_id,
                         left.correspondence_id)
        self.assertEqual(self.ledger.resolve("identity-B").correspondence_id,
                         right.correspondence_id)

    def test_evolving_one_identity_does_not_change_other(self):
        self.ledger.associate("A", b"BLUE")
        self.ledger.associate("B", b"BLUE")
        self.ledger.evolve("A", b"GREEN")
        self.assertEqual(self.ledger.resolve("A").information, b"GREEN")
        self.assertEqual(self.ledger.resolve("B").information, b"BLUE")

    def test_duplicate_identity_rejected(self):
        self.ledger.associate("A", b"BLUE")
        with self.assertRaises(ValueError):
            self.ledger.associate("A", b"RED")

    def test_unbind_removes_addressability_not_record(self):
        item = self.ledger.associate("A", b"BLUE")
        detached = self.ledger.unbind("A")
        self.assertEqual(detached.correspondence_id, item.correspondence_id)
        self.assertIsNone(self.ledger.resolve("A"))
        self.assertIsNotNone(self.ledger.correspondence_record(item.correspondence_id))
        self.assertEqual(self.ledger.retained_correspondence_count, 1)

    def test_rebinding_requires_explicit_correspondence_id(self):
        item = self.ledger.associate("A", b"BLUE")
        self.ledger.unbind("A")
        rebound = self.ledger.bind_existing("A2", item.correspondence_id)
        self.assertEqual(rebound.information, b"BLUE")
        self.assertEqual(rebound.identity, "A2")
        self.assertEqual(self.ledger.resolve("A2").identity, "A2")
        self.assertEqual(self.ledger.resolve("A2").correspondence_id,
                         item.correspondence_id)

    def test_unknown_correspondence_cannot_be_bound(self):
        with self.assertRaises(KeyError):
            self.ledger.bind_existing("A", "corr-missing")

    def test_branch_creates_distinct_correspondence_with_parent(self):
        parent = self.ledger.associate("A", b"BLUE")
        child = self.ledger.branch("A", "B")
        self.assertNotEqual(parent.correspondence_id, child.correspondence_id)
        self.assertEqual(child.parent_correspondence_id, parent.correspondence_id)
        self.assertEqual(self.ledger.resolve("A").correspondence_id,
                         parent.correspondence_id)
        self.assertEqual(self.ledger.resolve("B").correspondence_id,
                         child.correspondence_id)

    def test_branch_evolution_is_independent(self):
        self.ledger.associate("A", b"BLUE")
        self.ledger.branch("A", "B")
        self.ledger.evolve("B", b"RED")
        self.assertEqual(self.ledger.resolve("A").information, b"BLUE")
        self.assertEqual(self.ledger.resolve("B").information, b"RED")

    def test_revision_increments_on_evolution(self):
        original = self.ledger.associate("A", b"BLUE")
        updated = self.ledger.evolve("A", b"RED")
        self.assertEqual(updated.revision, original.revision + 1)
        self.assertEqual(updated.correspondence_id, original.correspondence_id)

    def test_snapshot_is_detached_and_read_only(self):
        item = self.ledger.associate("A", b"BLUE")
        snapshot = self.ledger.snapshot()
        self.ledger.evolve("A", b"RED")
        self.assertEqual(snapshot[item.correspondence_id].information, b"BLUE")
        with self.assertRaises(TypeError):
            snapshot["x"] = item

    def test_declares_conventional_dependencies(self):
        self.assertIn("process_memory", self.ledger.declared_dependencies)
        self.assertIn("identity_to_correspondence_index",
                      self.ledger.declared_dependencies)

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.ledger.associate("", b"BLUE")
        with self.assertRaises(ValueError):
            self.ledger.associate("A", b"")


if __name__ == "__main__":
    unittest.main()
