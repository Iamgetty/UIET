import unittest

from uiet.continuity_mechanism_comparison import (
    BinaryConstraint, IdentityCorrespondence, MechanismClass,
    ObserverConstraintSet, RepresentationFragment,
)
from uiet.mechanism_dependency_ablation import (
    ablate_correspondence, ablate_independent_constraints,
    ablate_representation_fragments,
)


class MechanismDependencyAblationTests(unittest.TestCase):
    def test_removing_unique_fragment_breaks_coverage(self):
        fragments = (
            RepresentationFragment("A", "R", 0, b"AB"),
            RepresentationFragment("B", "R", 2, b"CD"),
        )
        result = ablate_representation_fragments(
            payload_length=4, fragments=fragments, remove_indices=(1,),
        )
        self.assertEqual(result.baseline.classification, MechanismClass.SHARED_REPRESENTATION)
        self.assertEqual(result.ablated.classification, MechanismClass.INSUFFICIENT_EVIDENCE)
        self.assertTrue(result.recovery_lost)
        self.assertTrue(result.necessary_in_this_case)

    def test_duplicate_fragment_is_redundant(self):
        fragments = (
            RepresentationFragment("A", "R", 0, b"AB"),
            RepresentationFragment("B", "R", 0, b"AB"),
            RepresentationFragment("C", "R", 2, b"CD"),
        )
        result = ablate_representation_fragments(
            payload_length=4, fragments=fragments, remove_indices=(0,),
        )
        self.assertEqual(result.ablated.recovered_payload, b"ABCD")
        self.assertFalse(result.recovery_lost)
        self.assertFalse(result.necessary_in_this_case)

    def test_removing_only_fragment_abstains(self):
        result = ablate_representation_fragments(
            payload_length=2,
            fragments=(RepresentationFragment("A", "R", 0, b"XY"),),
            remove_indices=(0,),
        )
        self.assertIsNone(result.ablated.recovered_payload)
        self.assertTrue(result.recovery_lost)

    def test_fragment_ablation_rejects_out_of_range_index(self):
        with self.assertRaises(ValueError):
            ablate_representation_fragments(
                payload_length=1,
                fragments=(RepresentationFragment("A", "R", 0, b"X"),),
                remove_indices=(1,),
            )

    def test_one_of_two_identity_links_is_redundant(self):
        links = (
            IdentityCorrespondence("A", "I", "T"),
            IdentityCorrespondence("B", "I", "T"),
        )
        result = ablate_correspondence(
            identity_id="I", correspondences=links,
            resolver_records={"T": b"payload"}, remove_observer_ids=("A",),
        )
        self.assertEqual(result.ablated.recovered_payload, b"payload")
        self.assertFalse(result.necessary_in_this_case)

    def test_removing_last_identity_link_prevents_recovery(self):
        links = (IdentityCorrespondence("A", "I", "T"),)
        result = ablate_correspondence(
            identity_id="I", correspondences=links,
            resolver_records={"T": b"payload"}, remove_observer_ids=("A",),
        )
        self.assertEqual(result.ablated.classification, MechanismClass.INSUFFICIENT_EVIDENCE)
        self.assertTrue(result.recovery_lost)

    def test_resolver_payload_is_necessary_even_with_multiple_links(self):
        links = (
            IdentityCorrespondence("A", "I", "T"),
            IdentityCorrespondence("B", "I", "T"),
        )
        result = ablate_correspondence(
            identity_id="I", correspondences=links,
            resolver_records={"T": b"payload"}, remove_resolver=True,
        )
        self.assertEqual(result.ablated.classification, MechanismClass.INSUFFICIENT_EVIDENCE)
        self.assertTrue(result.necessary_in_this_case)

    def test_correspondence_ablation_requires_intervention(self):
        with self.assertRaises(ValueError):
            ablate_correspondence(
                identity_id="I",
                correspondences=(IdentityCorrespondence("A", "I", "T"),),
                resolver_records={"T": b"payload"},
            )

    def test_removing_independent_equation_loses_full_rank(self):
        equations = (
            BinaryConstraint(1, 1),
            BinaryConstraint(2, 0),
            BinaryConstraint(4, 1),
        )
        result = ablate_independent_constraints(
            payload_bit_length=3,
            observer_constraints=(ObserverConstraintSet("A", equations),),
            remove_equation_indices={"A": (2,)},
        )
        self.assertEqual(result.baseline.classification, MechanismClass.INDEPENDENT_RECONSTRUCTION)
        self.assertEqual(result.ablated.classification, MechanismClass.INSUFFICIENT_EVIDENCE)
        self.assertTrue(result.recovery_lost)

    def test_redundant_equation_can_be_removed(self):
        equations = (
            BinaryConstraint(1, 1),
            BinaryConstraint(2, 0),
            BinaryConstraint(3, 1),
        )
        result = ablate_independent_constraints(
            payload_bit_length=2,
            observer_constraints=(ObserverConstraintSet("A", equations),),
            remove_equation_indices={"A": (2,)},
        )
        self.assertEqual(result.ablated.recovered_payload, b"\x01")
        self.assertFalse(result.recovery_lost)

    def test_each_observer_must_retain_full_rank(self):
        full = (
            BinaryConstraint(1, 1),
            BinaryConstraint(2, 0),
        )
        result = ablate_independent_constraints(
            payload_bit_length=2,
            observer_constraints=(
                ObserverConstraintSet("A", full),
                ObserverConstraintSet("B", full),
            ),
            remove_equation_indices={"B": (1,)},
        )
        self.assertEqual(result.ablated.classification, MechanismClass.INSUFFICIENT_EVIDENCE)
        self.assertIsNone(dict(result.ablated.observer_recoveries)["B"])

    def test_unknown_observer_is_rejected(self):
        with self.assertRaises(ValueError):
            ablate_independent_constraints(
                payload_bit_length=1,
                observer_constraints=(ObserverConstraintSet("A", (BinaryConstraint(1, 1),)),),
                remove_equation_indices={"Z": (0,)},
            )

    def test_duplicate_ablation_indices_are_rejected(self):
        with self.assertRaises(ValueError):
            ablate_independent_constraints(
                payload_bit_length=1,
                observer_constraints=(ObserverConstraintSet("A", (BinaryConstraint(1, 1),)),),
                remove_equation_indices={"A": (0, 0)},
            )

    def test_empty_equation_ablation_is_rejected(self):
        with self.assertRaises(ValueError):
            ablate_independent_constraints(
                payload_bit_length=1,
                observer_constraints=(ObserverConstraintSet("A", (BinaryConstraint(1, 1),)),),
                remove_equation_indices={"A": ()},
            )


if __name__ == "__main__":
    unittest.main()
