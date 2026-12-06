import unittest

from uiet.temporal_counterfactuals import (
    CounterfactualClassification as Class,
    CounterfactualCondition as Condition,
    MatchedTrialSet,
    TrialOutcome,
    TrialRecord,
    assess_matched_trials,
)


def make_trial(ref, condition, index, outcome=TrialOutcome.AVAILABLE, **kwargs):
    defaults = dict(
        matched_set_ref="set-1", environment_ref="env-1",
        matching_signature="same-protocol-v1", evidence_refs=(f"ev-{ref}",),
        active_mechanisms=(), channel_state_ref="",
        elapsed_ms=10, assignment_randomized_verified=False,
        intervention_fidelity_verified=False,
    )
    defaults.update(kwargs)
    matched_set_ref = defaults.pop("matched_set_ref")
    return TrialRecord(ref, matched_set_ref, condition, index, outcome, **defaults)


def full_trials(outcome=TrialOutcome.AVAILABLE):
    rows = []
    for condition in Condition:
        for index in range(2):
            mechanisms = ("replication",) if condition is Condition.MECHANISMS_ENABLED else ()
            channel = "channel-reintroduced" if condition is Condition.CHANNEL_REINTRODUCED else ""
            rows.append(make_trial(
                f"{condition.value}-{index}", condition, index, outcome,
                active_mechanisms=mechanisms, channel_state_ref=channel,
            ))
    return tuple(rows)


def assess(rows, **kwargs):
    defaults = dict(
        set_ref="set-1", trials=tuple(rows), required_conditions=tuple(Condition),
        minimum_replicates_per_condition=2, independent_reviewer_ref="reviewer",
    )
    defaults.update(kwargs)
    return assess_matched_trials(MatchedTrialSet(**defaults))


class CounterfactualTests(unittest.TestCase):
    def test_identical_repeated_signatures(self):
        self.assertEqual(assess(full_trials()).classification, Class.REPEATED_SIGNATURES_CONSISTENT)

    def test_condition_dependent_signature(self):
        rows = list(full_trials())
        rows[2] = make_trial("MECHANISMS_ENABLED-0", Condition.MECHANISMS_ENABLED, 0, TrialOutcome.UNAVAILABLE, active_mechanisms=("replication",))
        rows[3] = make_trial("MECHANISMS_ENABLED-1", Condition.MECHANISMS_ENABLED, 1, TrialOutcome.UNAVAILABLE, active_mechanisms=("replication",))
        self.assertEqual(assess(rows).classification, Class.CONDITION_DEPENDENT_SIGNATURES)

    def test_within_condition_variability(self):
        rows = list(full_trials())
        rows[1] = make_trial("BASELINE-1", Condition.BASELINE, 1, TrialOutcome.ABSTAIN)
        self.assertEqual(assess(rows).classification, Class.WITHIN_CONDITION_VARIABILITY)

    def test_missing_condition(self):
        rows = tuple(r for r in full_trials() if r.condition is not Condition.RECOVERY_DELAYED)
        result = assess(rows)
        self.assertEqual(result.classification, Class.INCOMPLETE_CONDITION_COVERAGE)
        self.assertIn(Condition.RECOVERY_DELAYED, result.missing_conditions)

    def test_under_replicated(self):
        rows = tuple(r for r in full_trials() if not (r.condition is Condition.BASELINE and r.replicate_index == 1))
        self.assertEqual(assess(rows).classification, Class.INCOMPLETE_CONDITION_COVERAGE)

    def test_duplicate_trial_ref(self):
        rows = list(full_trials())
        rows[1] = rows[0]
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_duplicate_replicate_index(self):
        rows = list(full_trials())
        rows[1] = make_trial("different", Condition.BASELINE, 0)
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_mismatched_environment(self):
        rows = list(full_trials())
        rows[0] = make_trial("changed", Condition.BASELINE, 0, environment_ref="env-2")
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_mismatched_matching_signature(self):
        rows = list(full_trials())
        rows[0] = make_trial("changed", Condition.BASELINE, 0, matching_signature="protocol-2")
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_different_set_reference(self):
        rows = list(full_trials())
        rows[0] = make_trial("changed", Condition.BASELINE, 0, matched_set_ref="other")
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_missing_evidence(self):
        rows = list(full_trials())
        rows[0] = make_trial("changed", Condition.BASELINE, 0, evidence_refs=())
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_duplicate_evidence(self):
        rows = list(full_trials())
        rows[0] = make_trial("changed", Condition.BASELINE, 0, evidence_refs=("x", "x"))
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_enabled_requires_mechanism_declaration(self):
        rows = list(full_trials())
        rows[2] = make_trial("changed", Condition.MECHANISMS_ENABLED, 0)
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_disabled_rejects_active_mechanisms(self):
        rows = list(full_trials())
        rows[4] = make_trial("changed", Condition.MECHANISMS_DISABLED, 0, active_mechanisms=("retry",))
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_reintroduced_channel_requires_reference(self):
        rows = list(full_trials())
        rows[8] = make_trial("changed", Condition.CHANNEL_REINTRODUCED, 0)
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_negative_replicate(self):
        rows = list(full_trials())
        rows[0] = make_trial("changed", Condition.BASELINE, -1)
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_negative_elapsed(self):
        rows = list(full_trials())
        rows[0] = make_trial("changed", Condition.BASELINE, 0, elapsed_ms=-1)
        self.assertEqual(assess(rows).classification, Class.INELIGIBLE)

    def test_abstain_count_is_separate(self):
        rows = list(full_trials())
        rows[0] = make_trial("changed", Condition.BASELINE, 0, TrialOutcome.ABSTAIN)
        result = assess(rows)
        baseline = next(s for s in result.summaries if s.condition is Condition.BASELINE)
        self.assertEqual(baseline.abstain_count, 1)
        self.assertEqual(baseline.available_count, 1)

    def test_timing_range_reported(self):
        rows = list(full_trials())
        rows[0] = make_trial("changed", Condition.BASELINE, 0, elapsed_ms=4)
        rows[1] = make_trial("changed2", Condition.BASELINE, 1, elapsed_ms=15)
        baseline = next(s for s in assess(rows).summaries if s.condition is Condition.BASELINE)
        self.assertEqual((baseline.elapsed_min_ms, baseline.elapsed_max_ms), (4, 15))

    def test_causal_flags_required(self):
        self.assertFalse(assess(full_trials()).design_verification_gate_passed)

    def test_verified_flags_allow_limited_causal_gate(self):
        rows = tuple(make_trial(
            f"{c.value}-{i}", c, i,
            active_mechanisms=("replication",) if c is Condition.MECHANISMS_ENABLED else (),
            channel_state_ref="reintroduced" if c is Condition.CHANNEL_REINTRODUCED else "",
            assignment_randomized_verified=True, intervention_fidelity_verified=True,
        ) for c in Condition for i in range(2))
        self.assertTrue(assess(rows).design_verification_gate_passed)

    def test_causal_gate_blocked_by_incomplete_coverage(self):
        rows = tuple(make_trial(
            f"{c.value}-{i}", c, i,
            active_mechanisms=("replication",) if c is Condition.MECHANISMS_ENABLED else (),
            channel_state_ref="reintroduced" if c is Condition.CHANNEL_REINTRODUCED else "",
            assignment_randomized_verified=True, intervention_fidelity_verified=True,
        ) for c in Condition for i in range(1))
        self.assertFalse(assess(rows).design_verification_gate_passed)

    def test_contrasts_compare_sorted_raw_signatures(self):
        result = assess(full_trials())
        self.assertEqual(len(result.contrasts), 4)
        self.assertFalse(any(c.differs_from_baseline for c in result.contrasts))

    def test_independent_continuity_never_established(self):
        self.assertFalse(assess(full_trials()).independent_continuity_established)

    def test_empty_reviewer_is_ineligible(self):
        self.assertEqual(assess(full_trials(), independent_reviewer_ref=" ").classification, Class.INELIGIBLE)

    def test_empty_set_is_ineligible(self):
        self.assertEqual(assess(full_trials(), set_ref=" ").classification, Class.INELIGIBLE)


if __name__ == "__main__":
    unittest.main()
