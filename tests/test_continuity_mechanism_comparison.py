import unittest

from uiet.continuity_mechanism_comparison import (
    BinaryConstraint, IdentityCorrespondence, MechanismClass,
    ObserverConstraintSet, RepresentationFragment,
    assess_independent_reconstruction, assess_shared_correspondence,
    assess_shared_representation,
)


class ContinuityMechanismComparisonTests(unittest.TestCase):
    def test_distributed_fragments_reconstruct_collectively(self):
        result = assess_shared_representation(
            payload_length=4,
            fragments=(
                RepresentationFragment("A", "rep-1", 0, b"AB"),
                RepresentationFragment("B", "rep-1", 2, b"CD"),
            ),
        )
        self.assertEqual(result.classification, MechanismClass.SHARED_REPRESENTATION)
        self.assertEqual(result.recovered_payload, b"ABCD")
        self.assertEqual(dict(result.observer_recoveries), {"A": None, "B": None})

    def test_missing_fragment_does_not_recover(self):
        result = assess_shared_representation(
            payload_length=4,
            fragments=(RepresentationFragment("A", "rep-1", 0, b"AB"),),
        )
        self.assertEqual(result.classification, MechanismClass.INSUFFICIENT_EVIDENCE)

    def test_conflicting_overlapping_fragments_rejected(self):
        result = assess_shared_representation(
            payload_length=3,
            fragments=(
                RepresentationFragment("A", "rep-1", 0, b"AB"),
                RepresentationFragment("B", "rep-1", 1, b"XC"),
            ),
        )
        self.assertEqual(result.classification, MechanismClass.CONTRADICTORY_EVIDENCE)

    def test_fragments_from_different_representations_rejected(self):
        result = assess_shared_representation(
            payload_length=2,
            fragments=(
                RepresentationFragment("A", "rep-1", 0, b"A"),
                RepresentationFragment("B", "rep-2", 1, b"B"),
            ),
        )
        self.assertEqual(result.classification, MechanismClass.CONTRADICTORY_EVIDENCE)

    def test_correspondence_requires_resolver(self):
        links = (
            IdentityCorrespondence("A", "identity-1", "target-1"),
            IdentityCorrespondence("B", "identity-1", "target-1"),
        )
        result = assess_shared_correspondence(
            identity_id="identity-1", correspondences=links,
            resolver_records={"target-1": b"payload"},
        )
        self.assertEqual(result.classification, MechanismClass.SHARED_CORRESPONDENCE)
        self.assertEqual(result.recovered_payload, b"payload")
        self.assertIn("resolver:target-1", result.dependencies)

    def test_link_without_resolver_payload_is_not_recovery(self):
        result = assess_shared_correspondence(
            identity_id="identity-1",
            correspondences=(IdentityCorrespondence("A", "identity-1", "target-1"),),
            resolver_records={},
        )
        self.assertEqual(result.classification, MechanismClass.INSUFFICIENT_EVIDENCE)
        self.assertIsNone(result.recovered_payload)

    def test_conflicting_correspondence_targets_rejected(self):
        result = assess_shared_correspondence(
            identity_id="identity-1",
            correspondences=(
                IdentityCorrespondence("A", "identity-1", "target-1"),
                IdentityCorrespondence("B", "identity-1", "target-2"),
            ), resolver_records={"target-1": b"X", "target-2": b"X"},
        )
        self.assertEqual(result.classification, MechanismClass.CONTRADICTORY_EVIDENCE)

    def test_each_observer_can_independently_reconstruct(self):
        equations = tuple(BinaryConstraint(1 << bit, (0b10100101 >> bit) & 1)
                          for bit in range(8))
        result = assess_independent_reconstruction(
            payload_bit_length=8,
            observer_constraints=(
                ObserverConstraintSet("A", equations),
                ObserverConstraintSet("B", tuple(reversed(equations))),
            ),
        )
        self.assertEqual(result.classification, MechanismClass.INDEPENDENT_RECONSTRUCTION)
        self.assertEqual(result.recovered_payload, bytes([0b10100101]))
        self.assertEqual(dict(result.observer_recoveries)["A"], bytes([0b10100101]))
        self.assertEqual(dict(result.observer_recoveries)["B"], bytes([0b10100101]))

    def test_underdetermined_observer_blocks_all_observer_claim(self):
        result = assess_independent_reconstruction(
            payload_bit_length=3,
            observer_constraints=(
                ObserverConstraintSet("A", (BinaryConstraint(1, 1),)),
                ObserverConstraintSet("B", tuple(BinaryConstraint(1 << i, 0) for i in range(3))),
            ),
        )
        self.assertEqual(result.classification, MechanismClass.INSUFFICIENT_EVIDENCE)
        self.assertIsNone(dict(result.observer_recoveries)["A"])

    def test_inconsistent_equations_rejected(self):
        result = assess_independent_reconstruction(
            payload_bit_length=1,
            observer_constraints=(ObserverConstraintSet("A", (
                BinaryConstraint(1, 0), BinaryConstraint(1, 1),
            )),),
        )
        self.assertEqual(result.classification, MechanismClass.INSUFFICIENT_EVIDENCE)

    def test_distinct_equation_sets_can_encode_same_payload(self):
        payload = 0b1101
        direct = tuple(BinaryConstraint(1 << i, (payload >> i) & 1) for i in range(4))
        mixed = (
            BinaryConstraint(0b0011, (payload & 0b0011).bit_count() % 2),
            BinaryConstraint(0b0110, ((payload & 0b0110).bit_count()) % 2),
            BinaryConstraint(0b1100, ((payload & 0b1100).bit_count()) % 2),
            BinaryConstraint(0b0001, ((payload & 0b0001).bit_count()) % 2),
        )
        result = assess_independent_reconstruction(
            payload_bit_length=4,
            observer_constraints=(
                ObserverConstraintSet("A", direct),
                ObserverConstraintSet("B", mixed),
            ),
        )
        self.assertEqual(result.classification, MechanismClass.INDEPENDENT_RECONSTRUCTION)
        self.assertEqual(result.recovered_payload, bytes([payload]))

    def test_observers_reconstructing_different_values_is_contradiction(self):
        a = tuple(BinaryConstraint(1 << i, 0) for i in range(2))
        b = (BinaryConstraint(1, 1), BinaryConstraint(2, 0))
        result = assess_independent_reconstruction(
            payload_bit_length=2,
            observer_constraints=(ObserverConstraintSet("A", a), ObserverConstraintSet("B", b)),
        )
        self.assertEqual(result.classification, MechanismClass.CONTRADICTORY_EVIDENCE)

    def test_duplicate_observer_identity_rejected(self):
        result = assess_independent_reconstruction(
            payload_bit_length=1,
            observer_constraints=(
                ObserverConstraintSet("A", (BinaryConstraint(1, 0),)),
                ObserverConstraintSet("A", (BinaryConstraint(1, 0),)),
            ),
        )
        self.assertEqual(result.classification, MechanismClass.CONTRADICTORY_EVIDENCE)

    def test_dependencies_are_reported_for_reconstruction(self):
        equations = (BinaryConstraint(1, 1), BinaryConstraint(2, 0))
        result = assess_independent_reconstruction(
            payload_bit_length=2,
            observer_constraints=(ObserverConstraintSet("A", equations),),
        )
        self.assertEqual(result.dependencies, ("constraints:A",))


if __name__ == "__main__":
    unittest.main()
