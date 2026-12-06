import unittest

from uiet.relational_persistence import (
    RelationEvidence, RelationState, RelationalClass,
    assess_relational_persistence,
)


class RelationalPersistenceTests(unittest.TestCase):
    def setUp(self):
        self.relation = RelationState("rel-1", "identity-Daniel", ("payload-blue",))
        self.candidates = ("payload-blue", "payload-red")

    def evidence(self, **overrides):
        values = dict(
            evidence_ref="ev-1", relation_ref="rel-1",
            dependency_refs=("resolver-index",),
            dependency_inventory_complete=True,
            recovery_mechanism_id="resolve-v1",
            exact_recovery_claimed=True,
            exact_recovery_verified=True,
            external_resolver_ref="resolver-index",
            key_ref=None,
            contradiction=False,
        )
        values.update(overrides)
        return RelationEvidence(**values)

    def test_link_only_can_address_but_not_recover_payload(self):
        result = assess_relational_persistence(self.relation, self.candidates, None)
        self.assertEqual(result.classification, RelationalClass.LINK_ONLY)
        self.assertTrue(result.addressable)
        self.assertFalse(result.exact_payload_recoverable)

    def test_unresolved_link_does_not_select_unknown_target(self):
        relation = RelationState("rel-1", "identity-Daniel", ("unknown-target",))
        result = assess_relational_persistence(relation, self.candidates, None)
        self.assertEqual(result.classification, RelationalClass.LINK_ONLY_UNRESOLVED)
        self.assertFalse(result.addressable)

    def test_payload_on_relation_is_itself_information_bearing(self):
        result = assess_relational_persistence(
            RelationState("rel-1", "identity-Daniel", ("payload-blue",), b"BLUE"),
            self.candidates, None)
        self.assertEqual(result.classification, RelationalClass.RELATION_PAYLOAD_BEARING)
        self.assertTrue(result.relation_is_payload_bearing)
        self.assertTrue(result.exact_payload_recoverable)

    def test_external_resolver_dependency_is_explicit(self):
        result = assess_relational_persistence(
            self.relation, self.candidates, self.evidence(),
            available_dependency_refs=("resolver-index",))
        self.assertEqual(result.classification, RelationalClass.EXTERNAL_RESOLVER_DEPENDENT)
        self.assertTrue(result.exact_payload_recoverable)
        self.assertEqual(result.dependencies, ("resolver-index",))

    def test_key_dependency_is_not_independent_relation(self):
        ev = self.evidence(external_resolver_ref=None, key_ref="decode-key",
                           dependency_refs=("decode-key",))
        result = assess_relational_persistence(
            self.relation, self.candidates, ev,
            available_dependency_refs=("decode-key",))
        self.assertEqual(result.classification, RelationalClass.KEY_DEPENDENT)

    def test_other_dependency_is_not_hidden_as_independence(self):
        ev = self.evidence(external_resolver_ref=None, key_ref=None,
                           dependency_refs=("generation-state",))
        result = assess_relational_persistence(
            self.relation, self.candidates, ev,
            available_dependency_refs=("generation-state",))
        self.assertEqual(result.classification, RelationalClass.OTHER_DEPENDENCY)

    def test_missing_dependency_blocks_recovery(self):
        result = assess_relational_persistence(
            self.relation, self.candidates, self.evidence(),
            available_dependency_refs=())
        self.assertEqual(result.classification, RelationalClass.RECOVERY_DEPENDENCIES_MISSING)
        self.assertFalse(result.exact_payload_recoverable)

    def test_dependency_removal_is_not_recovery(self):
        ev = self.evidence(dependency_refs=("resolver-index", "key-state"),
                           external_resolver_ref="resolver-index", key_ref="key-state")
        result = assess_relational_persistence(
            self.relation, self.candidates, ev,
            available_dependency_refs=("resolver-index",))
        self.assertEqual(result.classification, RelationalClass.RECOVERY_DEPENDENCIES_MISSING)

    def test_claim_without_mechanism_is_unverified(self):
        ev = self.evidence(recovery_mechanism_id=None)
        result = assess_relational_persistence(
            self.relation, self.candidates, ev,
            available_dependency_refs=("resolver-index",))
        self.assertEqual(result.classification, RelationalClass.CLAIMED_RECOVERY_UNVERIFIED)

    def test_claim_without_complete_inventory_is_unverified(self):
        ev = self.evidence(dependency_inventory_complete=False)
        result = assess_relational_persistence(
            self.relation, self.candidates, ev,
            available_dependency_refs=("resolver-index",))
        self.assertEqual(result.classification, RelationalClass.CLAIMED_RECOVERY_UNVERIFIED)

    def test_claim_without_verified_recovery_is_unverified(self):
        ev = self.evidence(exact_recovery_verified=False)
        result = assess_relational_persistence(
            self.relation, self.candidates, ev,
            available_dependency_refs=("resolver-index",))
        self.assertEqual(result.classification, RelationalClass.CLAIMED_RECOVERY_UNVERIFIED)

    def test_multiple_targets_are_ambiguous(self):
        relation = RelationState("rel-1", "identity-Daniel",
                                 ("payload-blue", "payload-red"))
        result = assess_relational_persistence(relation, self.candidates, None)
        self.assertEqual(result.classification, RelationalClass.AMBIGUOUS_TARGET)
        self.assertFalse(result.addressable)

    def test_contradiction_overrides_payload(self):
        ev = self.evidence(contradiction=True)
        relation = RelationState("rel-1", "identity-Daniel", ("payload-blue",), b"BLUE")
        result = assess_relational_persistence(relation, self.candidates, ev)
        self.assertEqual(result.classification, RelationalClass.CONTRADICTED)
        self.assertFalse(result.exact_payload_recoverable)

    def test_evidence_must_bind_relation(self):
        with self.assertRaises(ValueError):
            assess_relational_persistence(
                self.relation, self.candidates, self.evidence(relation_ref="other"))

    def test_duplicate_target_references_rejected(self):
        with self.assertRaises(ValueError):
            assess_relational_persistence(
                RelationState("rel-1", "identity-Daniel",
                              ("payload-blue", "payload-blue")),
                self.candidates, None)

    def test_empty_relation_payload_rejected(self):
        with self.assertRaises(ValueError):
            assess_relational_persistence(
                RelationState("rel-1", "identity-Daniel", ("payload-blue",), b""),
                self.candidates, None)

    def test_link_with_unverified_claim_stays_addressable_not_recoverable(self):
        ev = self.evidence(exact_recovery_claimed=False)
        result = assess_relational_persistence(self.relation, self.candidates, ev)
        self.assertEqual(result.classification, RelationalClass.EXTERNAL_RESOLVER_DEPENDENT)
        self.assertTrue(result.addressable)
        self.assertFalse(result.exact_payload_recoverable)


if __name__ == "__main__":
    unittest.main()
