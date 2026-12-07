import unittest
from dataclasses import replace

from uiet.evolving_rule_continuity import (
    EVOLUTION_ID,
    EvolvingRule,
    EvolutionStatus,
    GenerationCommitment,
    audit_evolving_rule_continuity,
    evolve_representation,
    recover_evolved_representation,
)


class EvolvingRuleContinuityTests(unittest.TestCase):
    def setUp(self):
        self.target = b"identity-associated-continuity-through-generations"
        self.rule = EvolvingRule(EVOLUTION_ID, b"root-seed-material-0123456789", 37)
        self.commitments, self.terminal = evolve_representation(self.target, self.rule)

    def _audit(self, rule=None, terminal=None, commitments=None):
        return audit_evolving_rule_continuity(
            target_payload=self.target,
            terminal_payload=self.terminal if terminal is None else terminal,
            rule=self.rule if rule is None else rule,
            commitments=self.commitments if commitments is None else commitments,
        )

    def test_recursive_rule_evolution_recovers_exact_target(self):
        result = self._audit()
        self.assertEqual(result.status, EvolutionStatus.EXACT_RECOVERY)
        self.assertTrue(result.exact_recovery)
        self.assertEqual(result.recovered_payload, self.target)
        self.assertEqual(len(result.verified_generations), 37)

    def test_no_per_generation_seeds_are_required_as_inputs(self):
        result = self._audit()
        self.assertIn("root seed", result.dependencies)
        self.assertIn("generation-index derivation rule", result.dependencies)
        self.assertNotIn("per-generation seed list", result.dependencies)

    def test_zero_generations_is_identity(self):
        rule = replace(self.rule, generations=0)
        commitments, terminal = evolve_representation(self.target, rule)
        self.assertEqual(commitments, ())
        self.assertEqual(terminal, self.target)
        self.assertEqual(recover_evolved_representation(terminal, rule), self.target)
        result = audit_evolving_rule_continuity(
            target_payload=self.target, terminal_payload=terminal,
            rule=rule, commitments=commitments,
        )
        self.assertEqual(result.status, EvolutionStatus.EXACT_RECOVERY)

    def test_one_generation(self):
        rule = replace(self.rule, generations=1)
        commitments, terminal = evolve_representation(self.target, rule)
        self.assertEqual(recover_evolved_representation(terminal, rule), self.target)
        self.assertEqual(len(commitments), 1)

    def test_odd_and_even_generation_counts(self):
        for count in (2, 3, 10, 11, 64):
            rule = replace(self.rule, generations=count)
            commitments, terminal = evolve_representation(self.target, rule)
            self.assertEqual(recover_evolved_representation(terminal, rule), self.target)
            result = audit_evolving_rule_continuity(
                target_payload=self.target, terminal_payload=terminal,
                rule=rule, commitments=commitments,
            )
            self.assertEqual(result.status, EvolutionStatus.EXACT_RECOVERY)

    def test_wrong_root_seed_fails_commitment_verification(self):
        wrong = replace(self.rule, root_seed=b"different-root-seed-0123456789")
        result = self._audit(rule=wrong)
        self.assertEqual(result.status, EvolutionStatus.RECOVERY_MISMATCH)

    def test_wrong_generation_count_fails(self):
        wrong = replace(self.rule, generations=36)
        result = self._audit(rule=wrong, commitments=self.commitments[:36])
        self.assertEqual(result.status, EvolutionStatus.RECOVERY_MISMATCH)

    def test_missing_root_seed_is_insufficient(self):
        wrong = replace(self.rule, root_seed=b"")
        result = self._audit(rule=wrong)
        self.assertEqual(result.status, EvolutionStatus.INSUFFICIENT_DEPENDENCY)

    def test_short_root_seed_is_insufficient(self):
        wrong = replace(self.rule, root_seed=b"short")
        result = self._audit(rule=wrong)
        self.assertEqual(result.status, EvolutionStatus.INSUFFICIENT_DEPENDENCY)

    def test_unsupported_evolution_identifier(self):
        wrong = replace(self.rule, evolution_id="unknown.evolution")
        result = self._audit(rule=wrong)
        self.assertEqual(result.status, EvolutionStatus.UNSUPPORTED_EVOLUTION)

    def test_missing_generation_commitment_is_insufficient(self):
        result = self._audit(commitments=self.commitments[:-1])
        self.assertEqual(result.status, EvolutionStatus.INSUFFICIENT_DEPENDENCY)

    def test_reordered_generation_commitments_fail(self):
        altered = list(self.commitments)
        altered[0], altered[1] = altered[1], altered[0]
        result = self._audit(commitments=tuple(altered))
        self.assertEqual(result.status, EvolutionStatus.RECOVERY_MISMATCH)

    def test_tampered_generation_digest_fails(self):
        altered = list(self.commitments)
        altered[5] = GenerationCommitment(5, "0" * 64)
        result = self._audit(commitments=tuple(altered))
        self.assertEqual(result.status, EvolutionStatus.RECOVERY_MISMATCH)
        self.assertEqual(len(result.verified_generations), 5)

    def test_wrong_terminal_bytes_fail_exact_recovery(self):
        altered = self.terminal[:-1] + bytes([self.terminal[-1] ^ 1])
        result = self._audit(terminal=altered)
        self.assertEqual(result.status, EvolutionStatus.RECOVERY_MISMATCH)

    def test_boolean_generation_count_is_rejected(self):
        wrong = replace(self.rule, generations=True)
        with self.assertRaises(ValueError):
            evolve_representation(self.target, wrong)

    def test_negative_generation_count_is_rejected(self):
        wrong = replace(self.rule, generations=-1)
        with self.assertRaises(ValueError):
            evolve_representation(self.target, wrong)

    def test_generation_bound_is_enforced(self):
        wrong = replace(self.rule, generations=100001)
        with self.assertRaises(ValueError):
            evolve_representation(self.target, wrong)

    def test_dependency_digest_changes_with_root_seed(self):
        first = self._audit()
        changed = replace(self.rule, root_seed=b"another-root-seed-material-01234")
        _, terminal = evolve_representation(self.target, changed)
        second = audit_evolving_rule_continuity(
            target_payload=self.target, terminal_payload=terminal,
            rule=changed,
            commitments=evolve_representation(self.target, changed)[0],
        )
        self.assertNotEqual(first.dependency_digest_sha256, second.dependency_digest_sha256)

    def test_empty_payload_rejected(self):
        with self.assertRaises(ValueError):
            evolve_representation(b"", self.rule)
        with self.assertRaises(ValueError):
            recover_evolved_representation(b"", self.rule)


if __name__ == "__main__":
    unittest.main()
