import hashlib
import json
import unittest

from uiet.evidence_controls import GateStatus
from uiet.unified_engine import report_as_dict, run_unified_experiment


class UnifiedEngineTests(unittest.TestCase):
    def test_unified_report_combines_all_three_components(self):
        report = run_unified_experiment(seed=35, trial_count=8)
        self.assertEqual(report.schema, "uiet-unified-synthetic-report-v1")
        self.assertIn("controls", report.synthetic_controls)
        self.assertIn("scenarios", report.intervention_matrix)
        self.assertIn("status", report.evidence_gate)

    def test_synthetic_evidence_cannot_pass_independent_gate(self):
        report = run_unified_experiment(seed=36, trial_count=8)
        self.assertEqual(report.evidence_gate["status"], GateStatus.INCOMPLETE.value)
        self.assertFalse(report.evidence_gate["primary_trial_authorized"])

    def test_each_dimension_is_counted_separately(self):
        report = run_unified_experiment(seed=37, trial_count=8)
        self.assertEqual(report.dimension_totals["recoverability"]["ESTABLISHED_WITHIN_MODEL"], 3)
        self.assertEqual(report.dimension_totals["addressability"]["ESTABLISHED_WITHIN_MODEL"], 5)
        self.assertEqual(report.dimension_totals["lineage"]["ESTABLISHED_WITHIN_MODEL"], 5)

    def test_combined_report_never_authorizes_primary_trial(self):
        report = run_unified_experiment(seed=38, trial_count=8)
        self.assertFalse(report.primary_trial_authorized)
        self.assertFalse(report.physical_removal_verified)
        self.assertFalse(report.storage_independent_existence_established)

    def test_canonical_digest_matches_exact_report_bytes(self):
        report = run_unified_experiment(seed=39, trial_count=8)
        self.assertEqual(report.sha256, hashlib.sha256(report.canonical_json.encode()).hexdigest())
        self.assertTrue(report.canonical_json.endswith("\n"))

    def test_seed_reproduces_identical_report(self):
        first = run_unified_experiment(seed=40, trial_count=8)
        second = run_unified_experiment(seed=40, trial_count=8)
        self.assertEqual(first.canonical_json, second.canonical_json)
        self.assertEqual(first.sha256, second.sha256)

    def test_report_does_not_expose_evaluator_assignments_or_tokens(self):
        report = run_unified_experiment(seed=41, trial_count=8)
        public = json.dumps(report_as_dict(report))
        self.assertNotIn('"assignments"', public)
        self.assertNotIn("uiet-opaque-", public)
        self.assertNotIn("evaluator_reference", public)

    def test_control_failure_or_incomplete_is_not_silently_promoted(self):
        report = run_unified_experiment(seed=42, trial_count=8)
        self.assertNotEqual(report.evidence_gate["status"], GateStatus.ELIGIBLE_FOR_INDEPENDENT_REVIEW.value)

    def test_invalid_trial_count_propagates_validation(self):
        with self.assertRaises(ValueError):
            run_unified_experiment(seed=43, trial_count=1)


if __name__ == "__main__":
    unittest.main()
