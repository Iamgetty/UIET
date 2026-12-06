import unittest

from uiet.lifecycle import (
    IdentityRelationshipLifecycle,
    InvalidTransition,
    RelationshipStatus,
    UnknownIdentity,
    UnknownRelationship,
)


class IdentityRelationshipLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.lifecycle = IdentityRelationshipLifecycle()
        self.identity = self.lifecycle.create_identity()

    def test_identity_can_be_created_without_relationship(self):
        self.assertEqual(self.lifecycle.recognize_identity(self.identity.identity_id), self.identity)
        self.assertEqual(self.lifecycle.relationships_for(self.identity.identity_id), ())

    def test_unknown_identity_is_not_recognized(self):
        with self.assertRaises(UnknownIdentity):
            self.lifecycle.recognize_identity("unknown")

    def test_relationship_creation_is_separate_from_identity_creation(self):
        relationship = self.lifecycle.create_relationship(self.identity.identity_id, "BLUE")
        self.assertEqual(relationship.status, RelationshipStatus.ACTIVE)
        self.assertGreater(relationship.created_sequence, self.identity.created_sequence)
        self.assertEqual(self.lifecycle.manifest(self.identity.identity_id, relationship.relationship_id), "BLUE")

    def test_information_evolution_preserves_relationship_identity(self):
        relationship = self.lifecycle.create_relationship(self.identity.identity_id, "BLUE")
        updated = self.lifecycle.evolve_information(relationship.relationship_id, "GREEN")
        self.assertEqual(updated.relationship_id, relationship.relationship_id)
        self.assertEqual(updated.identity_id, self.identity.identity_id)
        self.assertEqual(updated.revision, 2)
        self.assertEqual(self.lifecycle.manifest(self.identity.identity_id, relationship.relationship_id), "GREEN")

    def test_suspension_preserves_identity_but_blocks_manifestation(self):
        relationship = self.lifecycle.create_relationship(self.identity.identity_id, "BLUE")
        suspended = self.lifecycle.suspend_relationship(relationship.relationship_id)
        self.assertEqual(self.lifecycle.recognize_identity(self.identity.identity_id), self.identity)
        self.assertEqual(suspended.status, RelationshipStatus.SUSPENDED)
        with self.assertRaises(InvalidTransition):
            self.lifecycle.manifest(self.identity.identity_id, relationship.relationship_id)

    def test_reinstatement_restores_manifestation(self):
        relationship = self.lifecycle.create_relationship(self.identity.identity_id, "BLUE")
        self.lifecycle.suspend_relationship(relationship.relationship_id)
        active = self.lifecycle.reinstate_relationship(relationship.relationship_id)
        self.assertEqual(active.status, RelationshipStatus.ACTIVE)
        self.assertEqual(self.lifecycle.manifest(self.identity.identity_id, relationship.relationship_id), "BLUE")

    def test_revocation_is_terminal(self):
        relationship = self.lifecycle.create_relationship(self.identity.identity_id, "BLUE")
        revoked = self.lifecycle.revoke_relationship(relationship.relationship_id)
        self.assertEqual(revoked.status, RelationshipStatus.REVOKED)
        with self.assertRaises(InvalidTransition):
            self.lifecycle.manifest(self.identity.identity_id, relationship.relationship_id)
        with self.assertRaises(InvalidTransition):
            self.lifecycle.reinstate_relationship(relationship.relationship_id)

    def test_revoked_relationship_cannot_be_evolved(self):
        relationship = self.lifecycle.create_relationship(self.identity.identity_id, "BLUE")
        self.lifecycle.revoke_relationship(relationship.relationship_id)
        with self.assertRaises(InvalidTransition):
            self.lifecycle.evolve_information(relationship.relationship_id, "RED")

    def test_only_owner_identity_can_manifest_relationship(self):
        other = self.lifecycle.create_identity()
        relationship = self.lifecycle.create_relationship(self.identity.identity_id, "BLUE")
        with self.assertRaises(InvalidTransition):
            self.lifecycle.manifest(other.identity_id, relationship.relationship_id)

    def test_relationships_are_scoped_to_identity(self):
        other = self.lifecycle.create_identity()
        first = self.lifecycle.create_relationship(self.identity.identity_id, "BLUE")
        second = self.lifecycle.create_relationship(other.identity_id, "RED")
        self.assertEqual(self.lifecycle.relationships_for(self.identity.identity_id), (first,))
        self.assertEqual(self.lifecycle.relationships_for(other.identity_id), (second,))

    def test_event_sequence_is_monotonic_and_records_transitions(self):
        relationship = self.lifecycle.create_relationship(self.identity.identity_id, "BLUE")
        self.lifecycle.evolve_information(relationship.relationship_id, "GREEN")
        self.lifecycle.suspend_relationship(relationship.relationship_id)
        events = self.lifecycle.events()
        self.assertEqual([event.sequence for event in events], list(range(1, len(events) + 1)))
        self.assertEqual(
            [event.event_type for event in events],
            ["identity_created", "relationship_created", "information_evolved", "relationship_suspended"],
        )

    def test_manifestation_returns_a_defensive_copy(self):
        original = {"items": ["BLUE"]}
        relationship = self.lifecycle.create_relationship(self.identity.identity_id, original)
        manifested = self.lifecycle.manifest(self.identity.identity_id, relationship.relationship_id)
        manifested["items"].append("MUTATED")
        self.assertEqual(
            self.lifecycle.manifest(self.identity.identity_id, relationship.relationship_id),
            original,
        )

    def test_unknown_relationship_is_rejected(self):
        with self.assertRaises(UnknownRelationship):
            self.lifecycle.get_relationship("unknown")


if __name__ == "__main__":
    unittest.main()
