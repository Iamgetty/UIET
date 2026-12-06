import unittest

from uiet.correspondence_challenge import (
    AssignmentKey,
    ChallengeTrial,
    Intervention,
    VALUES,
    generate_challenge,
    run_challenge,
)


class ExplicitMappingControl:
    def __init__(self, assignments):
        self.assignments = dict(assignments)

    def query(self, identity_token, intervention):
        if intervention is Intervention.EXPLICIT_MAPPING_REMOVED:
            return "ABSTAIN"
        return self.assignments.get(identity_token, "ABSTAIN")


class CandidateCarrierControl:
    def __init__(self, assignments):
        self.assignments = dict(assignments)

    def query(self, identity_token, intervention):
        if intervention is Intervention.CANDIDATE_CARRIER_SCRAMBLED:
            return "ABSTAIN"
        return self.assignments.get(identity_token, "ABSTAIN")


class NoStateControl:
    def query(self, identity_token, intervention):
        del identity_token, intervention
        return "ABSTAIN"


class BrokenControl:
    def query(self, identity_token, intervention):
        raise RuntimeError("simulated resolver failure")


class CorrespondenceChallengeTests(unittest.TestCase):
    def setUp(self):
        self.assignments = {
            "opaque-a": "BLUE",
            "opaque-b": "RED",
            "opaque-c": "GREEN",
            "opaque-d": "GOLD",
        }
        self.trials = [
            ChallengeTrial(index, token)
            for index, token in enumerate(self.assignments, start=1)
        ]
        self.key = AssignmentKey(self.assignments)

    def test_generator_uses_opaque_unique_tokens_and_declared_values(self):
        trials, key = generate_challenge(80)
        tokens = [trial.identity_token for trial in trials]
        self.assertEqual(len(tokens), len(set(tokens)))
        self.assertEqual(len(trials), 80)
        self.assertIsInstance(key, AssignmentKey)
        self.assertTrue(all(len(token) >= 20 for token in tokens))
        self.assertEqual(set(VALUES), {"BLUE", "RED", "GREEN", "GOLD"})

    def test_generator_rejects_non_positive_count(self):
        with self.assertRaises(ValueError):
            generate_challenge(0)

    def test_key_rejects_empty_or_invalid_assignments(self):
        with self.assertRaises(ValueError):
            AssignmentKey({})
        with self.assertRaises(ValueError):
            AssignmentKey({"a": "PURPLE"})

    def test_explicit_mapping_control_fails_only_when_mapping_removed(self):
        result = run_challenge(
            ExplicitMappingControl(self.assignments), self.trials, self.key
        )
        scores = {score.intervention: score for score in result.scores}
        self.assertEqual(scores[Intervention.INTACT].accuracy, 1.0)
        self.assertEqual(scores[Intervention.EXPLICIT_MAPPING_REMOVED].accuracy, 0.0)
        self.assertEqual(scores[Intervention.EXPLICIT_MAPPING_REMOVED].abstentions, 4)

    def test_candidate_carrier_control_is_disrupted_by_carrier_scramble(self):
        result = run_challenge(
            CandidateCarrierControl(self.assignments), self.trials, self.key
        )
        scores = {score.intervention: score for score in result.scores}
        self.assertEqual(scores[Intervention.INTACT].accuracy, 1.0)
        self.assertEqual(scores[Intervention.CANDIDATE_CARRIER_SCRAMBLED].accuracy, 0.0)

    def test_no_state_control_abstains_in_every_condition(self):
        result = run_challenge(NoStateControl(), self.trials, self.key)
        self.assertTrue(all(score.correct == 0 for score in result.scores))
        self.assertTrue(all(score.abstentions == 4 for score in result.scores))

    def test_resolver_exceptions_fail_closed(self):
        result = run_challenge(
            BrokenControl(), self.trials, self.key,
            interventions=[Intervention.INTACT],
        )
        self.assertEqual(result.scores[0].abstentions, 4)

    def test_unknown_token_is_rejected_by_evaluator(self):
        with self.assertRaises(ValueError):
            self.key.score(
                Intervention.INTACT,
                [ChallengeTrial(99, "not-assigned")],
                ["BLUE"],
            )

    def test_invalid_output_is_abstention(self):
        score = self.key.score(
            Intervention.INTACT,
            [self.trials[0]],
            ["NOT-A-VALUE"],
        )
        self.assertEqual(score.incorrect, 1)
        self.assertEqual(score.abstentions, 1)

    def test_duplicate_tokens_are_rejected_within_condition(self):
        with self.assertRaises(ValueError):
            self.key.score(
                Intervention.INTACT,
                [self.trials[0], self.trials[0]],
                ["BLUE", "BLUE"],
            )


if __name__ == "__main__":
    unittest.main()
