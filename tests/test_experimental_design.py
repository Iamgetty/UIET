import unittest

from uiet.experimental_design import (
    DesignClassification,
    ExperimentalDesign,
    analyze_binomial_result,
    assess_experimental_design,
    binomial_lower_tail,
    binomial_upper_tail,
    clopper_pearson_interval,
    critical_success_count,
    exact_power,
    minimum_sample_size,
)


def valid_design(**overrides):
    values = dict(
        sample_size=400,
        independent_assignments_declared=True,
        one_query_per_identity=True,
        blinded=True,
        independent_evaluator=True,
        no_optional_stopping=True,
        no_posthoc_exclusions=True,
        analysis_version_ref="analysis-v1",
        randomization_protocol_ref="random-v1",
        leakage_audit_ref="audit-v1",
        independent_reviewer_ref="reviewer-1",
    )
    values.update(overrides)
    return ExperimentalDesign(**values)


class ExperimentalDesignTests(unittest.TestCase):
    def test_existing_400_trial_plan_power(self):
        self.assertAlmostEqual(exact_power(400, .5, .6, .001), 0.8073947364206531, places=10)

    def test_minimum_n_for_90_percent_power(self):
        self.assertEqual(minimum_sample_size(.5, .6, .001, .9), 479)

    def test_400_trials_classified_underpowered(self):
        result = assess_experimental_design(valid_design())
        self.assertEqual(result.classification, DesignClassification.INSUFFICIENT_POWER)
        self.assertEqual(result.critical_success_count, 232)
        self.assertAlmostEqual(result.achieved_power, 0.8073947364206531, places=10)

    def test_479_trials_ready_for_review(self):
        result = assess_experimental_design(valid_design(sample_size=479))
        self.assertEqual(result.classification, DesignClassification.READY_FOR_INDEPENDENT_REVIEW)
        self.assertEqual(result.minimum_sample_size, 479)

    def test_ready_does_not_mean_authorized(self):
        result = assess_experimental_design(valid_design(sample_size=479))
        self.assertTrue(any("not approved or authorized" in w for w in result.warnings))

    def test_missing_blinding_blocks(self):
        result = assess_experimental_design(valid_design(blinded=False))
        self.assertEqual(result.classification, DesignClassification.INELIGIBLE)

    def test_missing_randomization_blocks(self):
        result = assess_experimental_design(valid_design(independent_assignments_declared=False))
        self.assertEqual(result.classification, DesignClassification.INELIGIBLE)

    def test_missing_one_query_rule_blocks(self):
        result = assess_experimental_design(valid_design(one_query_per_identity=False))
        self.assertEqual(result.classification, DesignClassification.INELIGIBLE)

    def test_missing_independent_reviewer_blocks(self):
        result = assess_experimental_design(valid_design(independent_reviewer_ref=""))
        self.assertEqual(result.classification, DesignClassification.INELIGIBLE)

    def test_missing_analysis_reference_blocks(self):
        result = assess_experimental_design(valid_design(analysis_version_ref=""))
        self.assertEqual(result.classification, DesignClassification.INELIGIBLE)

    def test_no_optional_stopping_required(self):
        self.assertEqual(
            assess_experimental_design(valid_design(no_optional_stopping=False)).classification,
            DesignClassification.INELIGIBLE,
        )

    def test_no_posthoc_exclusions_required(self):
        self.assertEqual(
            assess_experimental_design(valid_design(no_posthoc_exclusions=False)).classification,
            DesignClassification.INELIGIBLE,
        )

    def test_invalid_probability_is_ineligible(self):
        self.assertEqual(
            assess_experimental_design(valid_design(target_probability=.5)).classification,
            DesignClassification.INELIGIBLE,
        )

    def test_upper_tail_boundaries(self):
        self.assertEqual(binomial_upper_tail(4, .5, 0), 1.0)
        self.assertEqual(binomial_upper_tail(4, .5, 5), 0.0)

    def test_lower_tail_boundaries(self):
        self.assertEqual(binomial_lower_tail(4, .5, -1), 0.0)
        self.assertEqual(binomial_lower_tail(4, .5, 4), 1.0)

    def test_critical_count_is_minimal(self):
        cutoff = critical_success_count(20, .5, .05)
        self.assertLessEqual(binomial_upper_tail(20, .5, cutoff), .05)
        self.assertGreater(binomial_upper_tail(20, .5, cutoff - 1), .05)

    def test_exact_interval_contains_observed_rate(self):
        lower, upper = clopper_pearson_interval(20, 12, .05)
        self.assertLess(lower, .6)
        self.assertGreater(upper, .6)

    def test_zero_success_interval_boundary(self):
        lower, upper = clopper_pearson_interval(10, 0, .05)
        self.assertEqual(lower, 0.0)
        self.assertGreater(upper, 0.0)

    def test_all_success_interval_boundary(self):
        lower, upper = clopper_pearson_interval(10, 10, .05)
        self.assertLess(lower, 1.0)
        self.assertEqual(upper, 1.0)

    def test_result_analysis_reports_exact_values(self):
        result = analyze_binomial_result(400, 250)
        self.assertEqual(result.critical_success_count, 232)
        self.assertEqual(result.correct_count, 250)
        self.assertTrue(result.reject_null)
        self.assertAlmostEqual(result.observed_accuracy, .625)

    def test_result_invalid_counts_rejected(self):
        with self.assertRaises(ValueError):
            analyze_binomial_result(10, 11)

    def test_minimum_sample_rejects_wrong_direction(self):
        with self.assertRaises(ValueError):
            minimum_sample_size(.6, .5, .001, .9)

    def test_sample_search_cap_is_enforced(self):
        with self.assertRaises(ValueError):
            minimum_sample_size(.5, .6, .001, .99, maximum_n=10)

    def test_invalid_n_rejected(self):
        with self.assertRaises(ValueError):
            critical_success_count(0, .5, .05)


if __name__ == "__main__":
    unittest.main()
