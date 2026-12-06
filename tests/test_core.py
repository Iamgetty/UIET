import unittest

from uiet import AccessDenied, IdentityNotFound, UIETEngine


class UIETCoreTests(unittest.TestCase):
    def setUp(self):
        self.engine = UIETEngine()
        self.daniel = self.engine.create_identity("Daniel")
        self.david = self.engine.create_identity("David")

    def test_identity_can_exist_without_association(self):
        recognized = self.engine.recognize(self.daniel.identity_id)
        self.assertEqual(recognized, self.daniel)

    def test_associations_are_independent(self):
        blue = self.engine.establish_association(self.daniel.identity_id, "BLUE")
        red = self.engine.establish_association(self.david.identity_id, "RED")
        self.assertEqual(self.engine.manifest(self.daniel.identity_id, blue.association_id), "BLUE")
        self.assertEqual(self.engine.manifest(self.david.identity_id, red.association_id), "RED")

    def test_evolution_preserves_association_identity(self):
        association = self.engine.establish_association(self.daniel.identity_id, "BLUE")
        evolved = self.engine.evolve_information(
            self.daniel.identity_id, association.association_id, "GREEN"
        )
        self.assertEqual(evolved.association_id, association.association_id)
        self.assertEqual(evolved.revision, 2)
        self.assertEqual(
            self.engine.manifest(self.daniel.identity_id, association.association_id),
            "GREEN",
        )

    def test_recognition_does_not_imply_access(self):
        association = self.engine.establish_association(self.daniel.identity_id, "BLUE")
        self.engine.recognize(self.david.identity_id)
        with self.assertRaises(AccessDenied):
            self.engine.manifest(self.david.identity_id, association.association_id)

    def test_explicit_read_grant_allows_manifestation(self):
        association = self.engine.establish_association(self.daniel.identity_id, "BLUE")
        self.engine.grant_access(
            self.daniel.identity_id,
            self.david.identity_id,
            association.association_id,
            "read",
        )
        self.assertEqual(
            self.engine.manifest(self.david.identity_id, association.association_id),
            "BLUE",
        )

    def test_read_grant_does_not_allow_evolution(self):
        association = self.engine.establish_association(self.daniel.identity_id, "BLUE")
        self.engine.grant_access(
            self.daniel.identity_id,
            self.david.identity_id,
            association.association_id,
            "read",
        )
        with self.assertRaises(AccessDenied):
            self.engine.evolve_information(
                self.david.identity_id, association.association_id, "RED"
            )

    def test_manifestation_returns_a_defensive_copy(self):
        original = {"colour": "BLUE", "tags": ["initial"]}
        association = self.engine.establish_association(self.daniel.identity_id, original)
        result = self.engine.manifest(self.daniel.identity_id, association.association_id)
        result["tags"].append("changed")
        self.assertEqual(
            self.engine.manifest(self.daniel.identity_id, association.association_id),
            original,
        )

    def test_unknown_identity_is_rejected(self):
        with self.assertRaises(IdentityNotFound):
            self.engine.recognize("not-a-real-identity")


if __name__ == "__main__":
    unittest.main()
