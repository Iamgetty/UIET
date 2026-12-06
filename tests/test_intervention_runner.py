import unittest

from uiet.intervention_runner import (
    DimensionOutcome,
    make_fixture,
    run_intervention_matrix,
    intervene,
    evaluate,
)


class InterventionRunnerTests(unittest.TestCase):
    def test_intact_fixture_establishes_all_three_dimensions(self):
        report = run_intervention_matrix()
        intact = report.scenarios[0]
        self.assertEqual(intact.recoverability.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)
        self.assertEqual(intact.addressability.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)
        self.assertEqual(intact.lineage.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)

    def test_representation_removal_only_affects_recoverability(self):
        result = next(x for x in run_intervention_matrix().scenarios if x.scenario == "representation_removed")
        self.assertEqual(result.recoverability.outcome, DimensionOutcome.NOT_ESTABLISHED)
        self.assertEqual(result.addressability.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)
        self.assertEqual(result.lineage.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)

    def test_decoder_removal_only_affects_recoverability(self):
        result = next(x for x in run_intervention_matrix().scenarios if x.scenario == "decoder_removed")
        self.assertEqual(result.recoverability.outcome, DimensionOutcome.NOT_ESTABLISHED)
        self.assertEqual(result.addressability.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)
        self.assertEqual(result.lineage.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)

    def test_identity_index_removal_only_affects_addressability(self):
        result = next(x for x in run_intervention_matrix().scenarios if x.scenario == "identity_index_removed")
        self.assertEqual(result.recoverability.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)
        self.assertEqual(result.addressability.outcome, DimensionOutcome.NOT_ESTABLISHED)
        self.assertEqual(result.lineage.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)

    def test_history_removal_only_affects_lineage(self):
        result = next(x for x in run_intervention_matrix().scenarios if x.scenario == "history_removed")
        self.assertEqual(result.recoverability.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)
        self.assertEqual(result.addressability.outcome, DimensionOutcome.ESTABLISHED_WITHIN_MODEL)
        self.assertEqual(result.lineage.outcome, DimensionOutcome.NOT_ESTABLISHED)

    def test_process_removal_forces_abstention_across_dimensions(self):
        result = next(x for x in run_intervention_matrix().scenarios if x.scenario == "process_state_removed")
        self.assertEqual(result.recoverability.outcome, DimensionOutcome.ABSTAIN)
        self.assertEqual(result.addressability.outcome, DimensionOutcome.ABSTAIN)
        self.assertEqual(result.lineage.outcome, DimensionOutcome.ABSTAIN)

    def test_combined_representation_and_decoder_removal_blocks_recovery(self):
        result = next(x for x in run_intervention_matrix().scenarios if x.scenario == "representation_and_decoder_removed")
        self.assertEqual(result.recoverability.outcome, DimensionOutcome.NOT_ESTABLISHED)

    def test_interventions_do_not_mutate_original_fixture(self):
        fixture = make_fixture()
        changed = intervene(fixture, remove_representation=True)
        self.assertIsNotNone(fixture.representation)
        self.assertIsNone(changed.representation)

    def test_custom_reference_mismatch_does_not_claim_recovery(self):
        fixture = make_fixture(value=b"original")
        altered = intervene(fixture)
        from dataclasses import replace
        altered = replace(altered, representation=b"wrong!!!")
        self.assertEqual(evaluate(altered).recoverability.outcome, DimensionOutcome.NOT_ESTABLISHED)

    def test_report_never_claims_physical_removal_or_primary_authority(self):
        report = run_intervention_matrix()
        self.assertFalse(report.physical_removal_verified)
        self.assertFalse(report.storage_independent_existence_established)
        self.assertFalse(report.primary_trial_authorized)

    def test_matrix_contains_expected_scenarios(self):
        report = run_intervention_matrix()
        self.assertEqual(len(report.scenarios), 7)
        self.assertEqual(report.scenarios[0].scenario, "intact")


if __name__ == "__main__":
    unittest.main()
