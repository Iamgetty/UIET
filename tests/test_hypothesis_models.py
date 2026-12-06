"""Tests for STEP-027 hypothesis prediction matrix."""
import unittest

from uiet.hypothesis_models import (
    Hypothesis, Intervention, Prediction, assess, forced_guess_chance,
    full_prediction_matrix,
)


class HypothesisModelTests(unittest.TestCase):
    def test_matrix_covers_all_twelve_combinations(self):
        matrix = full_prediction_matrix()
        self.assertEqual(len(matrix), 12)
        self.assertEqual(len({(x.hypothesis, x.intervention) for x in matrix}), 12)

    def test_representational_model_fails_when_representation_removed(self):
        result = assess(Hypothesis.REPRESENTATIONAL, Intervention.REPRESENTATION_REMOVED)
        self.assertEqual(result.correspondence_existence, Prediction.DOES_NOT_SURVIVE)
        self.assertEqual(result.recoverability, Prediction.DOES_NOT_SURVIVE)

    def test_causal_model_survives_representation_removal_if_process_continues(self):
        result = assess(Hypothesis.CAUSAL, Intervention.REPRESENTATION_REMOVED)
        self.assertEqual(result.correspondence_existence, Prediction.SURVIVES)
        self.assertIn("carrier", result.unresolved_dependency)

    def test_causal_model_does_not_survive_process_interruption(self):
        result = assess(Hypothesis.CAUSAL, Intervention.CAUSAL_PROCESS_INTERRUPTED)
        self.assertEqual(result.correspondence_existence, Prediction.DOES_NOT_SURVIVE)

    def test_causal_model_does_not_survive_both_removed(self):
        result = assess(Hypothesis.CAUSAL, Intervention.BOTH_REMOVED)
        self.assertEqual(result.correspondence_existence, Prediction.DOES_NOT_SURVIVE)

    def test_fundamental_model_predicts_existence_but_not_retrieval(self):
        result = assess(Hypothesis.FUNDAMENTAL, Intervention.BOTH_REMOVED)
        self.assertEqual(result.correspondence_existence, Prediction.SURVIVES)
        self.assertEqual(result.recoverability, Prediction.UNDERDETERMINED)
        self.assertEqual(result.manifestation, Prediction.UNDERDETERMINED)

    def test_fundamental_model_requires_non_circular_readout_criterion(self):
        result = assess(Hypothesis.FUNDAMENTAL, Intervention.BOTH_REMOVED)
        self.assertIn("non-circular", result.unresolved_dependency)

    def test_intact_controls_are_not_discriminating(self):
        results = [assess(h, Intervention.INTACT).correspondence_existence for h in Hypothesis]
        self.assertEqual(results, [Prediction.SURVIVES] * 3)

    def test_binary_forced_guess_chance(self):
        self.assertEqual(forced_guess_chance(2), 0.5)

    def test_four_label_forced_guess_chance(self):
        self.assertEqual(forced_guess_chance(4), 0.25)

    def test_invalid_label_count_rejected(self):
        for value in (True, 1, 0, -2, 2.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    forced_guess_chance(value)


if __name__ == "__main__":
    unittest.main()
