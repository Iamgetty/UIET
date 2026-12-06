"""Tests for UIET STEP-026 declared-state ablation challenge."""
import unittest

from uiet.correspondence_ablation import (
    Result, capture_state, evaluate, intervene, standard_intervention_suite,
)


class CorrespondenceAblationTests(unittest.TestCase):
    def setUp(self):
        self.state = capture_state("identity-A", "corr-1", b"BLUE", "corr-parent")

    def test_intact_recovers_each_declared_dimension(self):
        result = evaluate(self.state, "identity-A")
        self.assertEqual(result.identity, Result.RECOVERED)
        self.assertEqual(result.information, Result.RECOVERED)
        self.assertEqual(result.correspondence, Result.RECOVERED)
        self.assertEqual(result.lineage, Result.RECOVERED)
        self.assertTrue(result.addressable)

    def test_label_removal_leaves_value_but_loses_addressability(self):
        result = evaluate(intervene(self.state, remove_identity_label=True), "identity-A")
        self.assertEqual(result.identity, Result.ABSENT)
        self.assertEqual(result.information, Result.RECOVERED)
        self.assertEqual(result.correspondence, Result.ABSTAIN)
        self.assertFalse(result.addressable)

    def test_index_removal_leaves_value_but_blocks_resolution(self):
        result = evaluate(intervene(self.state, remove_index=True), "identity-A")
        self.assertEqual(result.information, Result.RECOVERED)
        self.assertEqual(result.correspondence, Result.ABSTAIN)
        self.assertFalse(result.addressable)

    def test_record_removal_blocks_information_and_correspondence(self):
        result = evaluate(intervene(self.state, remove_record=True), "identity-A")
        self.assertEqual(result.information, Result.ABSENT)
        self.assertEqual(result.correspondence, Result.ABSTAIN)
        self.assertFalse(result.addressable)

    def test_information_removal_preserves_identity_and_binding(self):
        result = evaluate(intervene(self.state, remove_information=True), "identity-A")
        self.assertEqual(result.identity, Result.RECOVERED)
        self.assertEqual(result.information, Result.ABSENT)
        self.assertEqual(result.correspondence, Result.RECOVERED)
        self.assertTrue(result.addressable)

    def test_lineage_removal_does_not_remove_current_correspondence(self):
        result = evaluate(intervene(self.state, remove_lineage=True), "identity-A")
        self.assertEqual(result.correspondence, Result.RECOVERED)
        self.assertEqual(result.lineage, Result.ABSENT)

    def test_process_removal_causes_abstention(self):
        result = evaluate(intervene(self.state, remove_process=True), "identity-A")
        self.assertEqual(result.identity, Result.ABSTAIN)
        self.assertEqual(result.information, Result.ABSTAIN)
        self.assertEqual(result.correspondence, Result.ABSTAIN)

    def test_wrong_identity_does_not_resolve(self):
        result = evaluate(self.state, "identity-B")
        self.assertEqual(result.identity, Result.ABSTAIN)
        self.assertFalse(result.addressable)
        self.assertEqual(result.correspondence, Result.ABSTAIN)

    def test_intervention_does_not_mutate_source(self):
        changed = intervene(self.state, remove_record=True)
        self.assertTrue(self.state.record_present)
        self.assertFalse(changed.record_present)

    def test_suite_runs_seven_separate_conditions(self):
        results = standard_intervention_suite(self.state)
        self.assertEqual(len(results), 7)
        self.assertTrue(results["intact"].addressable)
        self.assertFalse(results["index_removed"].addressable)

    def test_missing_lineage_is_absent_not_inferred(self):
        state = capture_state("A", "corr", b"BLUE")
        self.assertEqual(evaluate(state, "A").lineage, Result.ABSENT)

    def test_validation(self):
        with self.assertRaises(ValueError):
            capture_state("", "corr", b"BLUE")
        with self.assertRaises(ValueError):
            capture_state("A", "corr", b"")


if __name__ == "__main__":
    unittest.main()
