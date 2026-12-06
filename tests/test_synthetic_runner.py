import json
import unittest
from uiet.synthetic_runner import report_as_dict, run_synthetic_suite

class SyntheticRunnerTests(unittest.TestCase):
    def test_suite_runs_all_three_controls(self):
        report=run_synthetic_suite(seed=7,trial_count=12)
        self.assertEqual([x.control for x in report.controls],["positive","negative","leakage"])
    def test_positive_control_recovers_known_resolver_state(self):
        report=run_synthetic_suite(seed=11,trial_count=10)
        positive=report.controls[0]
        self.assertTrue(positive.passed)
        self.assertEqual(positive.accuracy,1.0)
    def test_negative_control_abstains_without_mapping(self):
        report=run_synthetic_suite(seed=12,trial_count=10)
        negative=report.controls[1]
        self.assertTrue(negative.passed)
        self.assertEqual(negative.abstentions,10)
        self.assertEqual(negative.correct,10)
        self.assertEqual(negative.accuracy,1.0)
    def test_leakage_control_detects_explicit_canary(self):
        report=run_synthetic_suite(seed=13,trial_count=10)
        leakage=report.controls[2]
        self.assertTrue(leakage.canary_detected)
        self.assertTrue(leakage.passed)
    def test_deterministic_seed_produces_identical_artifact(self):
        a=run_synthetic_suite(seed=99,trial_count=8)
        b=run_synthetic_suite(seed=99,trial_count=8)
        self.assertEqual(a.public_output_json,b.public_output_json)
        self.assertEqual(a.public_output_sha256,b.public_output_sha256)
    def test_different_seed_changes_artifact(self):
        a=run_synthetic_suite(seed=1,trial_count=8)
        b=run_synthetic_suite(seed=2,trial_count=8)
        self.assertNotEqual(a.public_output_sha256,b.public_output_sha256)
    def test_public_output_excludes_assignments_and_tokens(self):
        report=run_synthetic_suite(seed=3,trial_count=8)
        parsed=json.loads(report.public_output_json)
        self.assertEqual(set(parsed),{"schema","records"})
        self.assertNotIn("identity_token",report.public_output_json)
        self.assertNotIn("assignments",report.public_output_json)
    def test_report_excludes_private_assignment_map(self):
        data=report_as_dict(run_synthetic_suite(seed=4,trial_count=8))
        serialized=json.dumps(data)
        self.assertNotIn("assignments",serialized)
        self.assertNotIn("identity_token",serialized)
    def test_output_digest_matches_exact_bytes(self):
        import hashlib
        report=run_synthetic_suite(seed=5,trial_count=8)
        self.assertEqual(report.public_output_sha256,hashlib.sha256(report.public_output_json.encode()).hexdigest())
        self.assertTrue(report.public_output_json.endswith("\\n"))
    def test_primary_trial_is_never_authorized(self):
        report=run_synthetic_suite(seed=6,trial_count=8)
        self.assertFalse(report.primary_trial_authorized)
        self.assertFalse(report.storage_independent_existence_established)
    def test_invalid_trial_count_rejected(self):
        with self.assertRaises(ValueError): run_synthetic_suite(trial_count=1)
    def test_invalid_seed_rejected(self):
        with self.assertRaises(ValueError): run_synthetic_suite(seed=-1)
    def test_minimum_size_supported(self):
        report=run_synthetic_suite(seed=8,trial_count=2)
        self.assertEqual(report.trial_count,2)

if __name__ == "__main__": unittest.main()