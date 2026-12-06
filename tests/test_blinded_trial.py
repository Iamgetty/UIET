import unittest

from uiet.blinded_trial import (
    EvaluatorKey,
    Trial,
    TrialResult,
    analyze_result,
    exact_binomial_upper_tail,
    generate_blinded_trials,
    run_blinded_queries,
)


class MemorizingFakeSystem:
    def __init__(self, mapping):
        self.mapping = mapping

    def query(self, identity_token):
        return self.mapping.get(identity_token, "ABSTAIN")


class NoStateSystem:
    def query(self, identity_token):
        del identity_token
        return "ABSTAIN"


class BlindedTrialTests(unittest.TestCase):
    def test_generator_returns_unique_opaque_tokens_and_key(self):
        trials, key = generate_blinded_trials(40)
        tokens = [trial.identity_token for trial in trials]
        self.assertEqual(len(tokens), len(set(tokens)))
        self.assertEqual(len(trials), 40)
        self.assertIsInstance(key, EvaluatorKey)
        self.assertTrue(all(len(token) >= 20 for token in tokens))

    def test_generator_rejects_non_positive_count(self):
        with self.assertRaises(ValueError):
            generate_blinded_trials(0)

    def test_key_rejects_invalid_assignment(self):
        with self.assertRaises(ValueError):
            EvaluatorKey({"opaque": "GREEN"})

    def test_evaluator_scores_correct_incorrect_and_abstain(self):
        trials = [
            Trial(1, "token-a"),
            Trial(2, "token-b"),
            Trial(3, "token-c"),
        ]
        key = EvaluatorKey({
            "token-a": "BLUE",
            "token-b": "RED",
            "token-c": "BLUE",
        })
        result = key.score(trials, ["BLUE", "BLUE", "ABSTAIN"])
        self.assertEqual(result, TrialResult(3, 1, 2, 1, 1 / 3))

    def test_evaluator_rejects_duplicate_tokens(self):
        trials = [Trial(1, "same"), Trial(2, "same")]
        key = EvaluatorKey({"same": "BLUE"})
        with self.assertRaises(ValueError):
            key.score(trials, ["BLUE", "BLUE"])

    def test_evaluator_rejects_unknown_token(self):
        key = EvaluatorKey({"known": "BLUE"})
        with self.assertRaises(ValueError):
            key.score([Trial(1, "unknown")], ["BLUE"])

    def test_query_runner_does_not_need_evaluator_key(self):
        trials = [Trial(1, "a"), Trial(2, "b")]
        outputs = run_blinded_queries(NoStateSystem(), trials)
        self.assertEqual(outputs, ["ABSTAIN", "ABSTAIN"])

    def test_query_runner_converts_system_exception_to_abstention(self):
        class BrokenSystem:
            def query(self, identity_token):
                raise RuntimeError("simulated failure")

        outputs = run_blinded_queries(BrokenSystem(), [Trial(1, "a")])
        self.assertEqual(outputs, ["ABSTAIN"])

    def test_exact_binomial_tail_known_values(self):
        self.assertAlmostEqual(exact_binomial_upper_tail(4, 4), 0.0625)
        self.assertAlmostEqual(exact_binomial_upper_tail(0, 4), 1.0)

    def test_analysis_uses_pre_registered_alpha(self):
        result = TrialResult(4, 4, 0, 0, 1.0)
        analysis = analyze_result(result, alpha=0.001)
        self.assertAlmostEqual(analysis["p_value"], 0.0625)
        self.assertFalse(analysis["above_chance_threshold"])

    def test_invalid_response_is_scored_as_incorrect(self):
        trials = [Trial(1, "a")]
        key = EvaluatorKey({"a": "BLUE"})
        result = key.score(trials, ["NOT-A-VALID-RESPONSE"])
        self.assertEqual(result.correct, 0)
        self.assertEqual(result.abstentions, 1)


if __name__ == "__main__":
    unittest.main()
