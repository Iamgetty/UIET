"""Tests for the UIET STEP-024 unified model comparison harness."""
from __future__ import annotations

import unittest

from uiet.model_comparison import (
    ModelKind,
    OutcomeStatus,
    UninstantiatedContinuityProvider,
    compare_models,
)


class ModelComparisonTests(unittest.TestCase):
    def setUp(self) -> None:
        self.identity = "opaque-identity-17"
        self.information = b"UIET comparison payload"
        self.key = b"K" * 32
        self.seed = b"N" * 16

    def test_both_conventional_controls_recover_same_information(self) -> None:
        report = compare_models(
            self.identity, self.information, self.key,
            nonce_seed=self.seed, ticks=7,
        )
        for outcome in report.outcomes[:2]:
            self.assertEqual(outcome.status, OutcomeStatus.RECOVERED)
            self.assertTrue(outcome.exact_match)
            self.assertTrue(outcome.identity_addressable)
            self.assertEqual(outcome.generation, 7)

    def test_candidate_abstains_without_a_mechanism(self) -> None:
        report = compare_models(
            self.identity, self.information, self.key,
            nonce_seed=self.seed, ticks=7,
        )
        candidate = report.outcomes[2]
        self.assertEqual(candidate.model, ModelKind.IDENTITY_CONTINUITY_CANDIDATE)
        self.assertEqual(candidate.status, OutcomeStatus.ABSTAIN)
        self.assertIsNone(candidate.exact_match)
        self.assertFalse(candidate.identity_addressable)

    def test_provider_receives_identity_only(self) -> None:
        class RecordingProvider:
            def __init__(self) -> None:
                self.received = []

            def resolve(self, identity: str) -> bytes | None:
                self.received.append(identity)
                return None

        provider = RecordingProvider()
        compare_models(
            self.identity, self.information, self.key,
            nonce_seed=self.seed, ticks=2, continuity_provider=provider,
        )
        self.assertEqual(provider.received, [self.identity])

    def test_candidate_value_is_checked_but_not_treated_as_proof(self) -> None:
        class UnverifiedProvider:
            def resolve(self, identity: str) -> bytes | None:
                return b"some value"

        report = compare_models(
            self.identity, self.information, self.key,
            nonce_seed=self.seed, continuity_provider=UnverifiedProvider(),
        )
        candidate = report.outcomes[2]
        self.assertEqual(candidate.status, OutcomeStatus.RECOVERED)
        self.assertFalse(candidate.exact_match)
        self.assertIn("independently audited", candidate.explanation)

    def test_zero_ticks_is_valid(self) -> None:
        report = compare_models(
            self.identity, self.information, self.key, nonce_seed=self.seed,
        )
        self.assertEqual([o.generation for o in report.outcomes], [0, 0, 0])

    def test_negative_ticks_rejected(self) -> None:
        with self.assertRaises(ValueError):
            compare_models(
                self.identity, self.information, self.key,
                nonce_seed=self.seed, ticks=-1,
            )

    def test_empty_identity_rejected(self) -> None:
        with self.assertRaises(ValueError):
            compare_models("", self.information, self.key, nonce_seed=self.seed)

    def test_empty_information_rejected(self) -> None:
        with self.assertRaises(ValueError):
            compare_models(self.identity, b"", self.key, nonce_seed=self.seed)

    def test_null_provider_is_explicit_abstention(self) -> None:
        provider = UninstantiatedContinuityProvider()
        self.assertIsNone(provider.resolve(self.identity))


if __name__ == "__main__":
    unittest.main()
