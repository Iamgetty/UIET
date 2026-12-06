import unittest

from uiet.chained_binary import ChainedBinaryModel
from uiet.dependency_ablation import (
    RecoveryRecord,
    RecoveryStatus,
    address_identity,
    evaluate_ablation,
    run_standard_ablation_suite,
)


class DependencyAblationTests(unittest.TestCase):
    def setUp(self):
        self.identity = "identity-ABLATION-01"
        self.information = b"BLUE"
        self.key = b"0123456789abcdef0123456789abcdef"
        self.seed = b"ablation-seed-01"
        self.model = ChainedBinaryModel(
            self.identity, self.information, self.key, nonce_seed=self.seed
        )
        for _ in range(7):
            self.model.tick()
        snapshot = self.model.snapshot()
        self.record = RecoveryRecord(
            identity=self.identity,
            representation=snapshot.representation,
            key=self.key,
            nonce_seed=self.seed,
            generation=snapshot.generation,
        )

    def test_intact_record_recovers_and_is_addressable(self):
        result = run_standard_ablation_suite(self.record)[0]
        self.assertEqual(result.recovery_status, RecoveryStatus.RECOVERED)
        self.assertEqual(result.recovered_information, self.information)
        self.assertTrue(result.identity_addressable)

    def test_removing_representation_prevents_recovery(self):
        result = evaluate_ablation(
            self.record, {self.identity: self.record},
            intervention="remove-representation", remove=("representation",)
        )
        self.assertEqual(result.recovery_status, RecoveryStatus.ABSTAIN)
        self.assertTrue(result.identity_addressable)

    def test_removing_key_prevents_recovery(self):
        result = evaluate_ablation(
            self.record, {self.identity: self.record},
            intervention="remove-key", remove=("key",)
        )
        self.assertEqual(result.recovery_status, RecoveryStatus.ABSTAIN)

    def test_removing_seed_prevents_recovery(self):
        result = evaluate_ablation(
            self.record, {self.identity: self.record},
            intervention="remove-seed", remove=("nonce_seed",)
        )
        self.assertEqual(result.recovery_status, RecoveryStatus.ABSTAIN)

    def test_removing_generation_count_prevents_recovery(self):
        result = evaluate_ablation(
            self.record, {self.identity: self.record},
            intervention="remove-generation", remove=("generation",)
        )
        self.assertEqual(result.recovery_status, RecoveryStatus.ABSTAIN)

    def test_removing_identity_label_preserves_bytes_but_loses_addressability(self):
        result = evaluate_ablation(
            self.record, {self.identity: self.record},
            intervention="remove-identity", remove=("identity",)
        )
        self.assertEqual(result.recovery_status, RecoveryStatus.RECOVERED)
        self.assertEqual(result.recovered_information, self.information)
        self.assertFalse(result.identity_addressable)

    def test_missing_directory_entry_prevents_addressing(self):
        self.assertIsNone(address_identity({}, self.identity))

    def test_suite_has_intact_and_five_interventions(self):
        results = run_standard_ablation_suite(self.record)
        self.assertEqual(len(results), 6)
        self.assertEqual(results[0].intervention, "INTACT")

    def test_unknown_ablation_component_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_ablation(
                self.record, {}, intervention="invalid", remove=("cache",)
            )

    def test_negative_generation_rejected(self):
        bad = RecoveryRecord(
            self.identity, self.record.representation, self.key, self.seed, -1
        )
        result = evaluate_ablation(
            bad, {self.identity: bad}, intervention="negative-generation"
        )
        self.assertEqual(result.recovery_status, RecoveryStatus.ABSTAIN)


if __name__ == "__main__":
    unittest.main()
