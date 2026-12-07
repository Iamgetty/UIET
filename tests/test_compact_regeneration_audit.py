import unittest
from dataclasses import replace

from uiet.compact_regeneration_audit import (
    SCHEDULE_ID,
    CompactSchedule,
    RegenerationStatus,
    audit_compact_regeneration,
    recover_representation,
    regenerate_representation,
)


class CompactRegenerationAuditTests(unittest.TestCase):
    def setUp(self):
        self.target = b"continuous-information-state"
        self.schedule = CompactSchedule(SCHEDULE_ID, b"0123456789abcdef-seed", 73)
        self.terminal = regenerate_representation(self.target, self.schedule)

    def test_compact_schedule_recovers_exact_target(self):
        result = audit_compact_regeneration(
            target_payload=self.target, terminal_payload=self.terminal,
            schedule=self.schedule,
        )
        self.assertEqual(result.status, RegenerationStatus.EXACT_RECOVERY)
        self.assertTrue(result.exact_recovery)
        self.assertEqual(result.recovered_payload, self.target)

    def test_round_count_zero_is_identity(self):
        schedule = CompactSchedule(SCHEDULE_ID, b"0123456789abcdef", 0)
        self.assertEqual(regenerate_representation(self.target, schedule), self.target)
        self.assertEqual(recover_representation(self.target, schedule), self.target)

    def test_odd_and_even_round_counts(self):
        for rounds in (1, 2, 3, 10, 11, 128):
            schedule = replace(self.schedule, rounds=rounds)
            terminal = regenerate_representation(self.target, schedule)
            self.assertEqual(recover_representation(terminal, schedule), self.target)

    def test_wrong_seed_does_not_recover_target(self):
        wrong = replace(self.schedule, seed=b"fedcba9876543210-other")
        result = audit_compact_regeneration(
            target_payload=self.target,
            terminal_payload=self.terminal, schedule=wrong,
        )
        self.assertEqual(result.status, RegenerationStatus.RECOVERY_MISMATCH)
        self.assertFalse(result.exact_recovery)

    def test_wrong_round_count_does_not_recover_target(self):
        wrong = replace(self.schedule, rounds=72)
        result = audit_compact_regeneration(
            target_payload=self.target,
            terminal_payload=self.terminal, schedule=wrong,
        )
        self.assertEqual(result.status, RegenerationStatus.RECOVERY_MISMATCH)

    def test_wrong_schedule_identifier_is_rejected(self):
        wrong = replace(self.schedule, schedule_id="unknown.v9")
        result = audit_compact_regeneration(
            target_payload=self.target, terminal_payload=self.terminal,
            schedule=wrong,
        )
        self.assertEqual(result.status, RegenerationStatus.UNSUPPORTED_SCHEDULE)
        self.assertIsNone(result.recovered_payload)

    def test_missing_seed_is_insufficient_dependency(self):
        wrong = replace(self.schedule, seed=b"")
        result = audit_compact_regeneration(
            target_payload=self.target, terminal_payload=self.terminal,
            schedule=wrong,
        )
        self.assertEqual(result.status, RegenerationStatus.INSUFFICIENT_DEPENDENCY)

    def test_short_seed_is_insufficient_dependency(self):
        wrong = replace(self.schedule, seed=b"short")
        result = audit_compact_regeneration(
            target_payload=self.target, terminal_payload=self.terminal,
            schedule=wrong,
        )
        self.assertEqual(result.status, RegenerationStatus.INSUFFICIENT_DEPENDENCY)

    def test_boolean_round_count_is_rejected(self):
        wrong = replace(self.schedule, rounds=True)
        with self.assertRaises(ValueError):
            regenerate_representation(self.target, wrong)

    def test_negative_round_count_is_rejected(self):
        wrong = replace(self.schedule, rounds=-1)
        with self.assertRaises(ValueError):
            regenerate_representation(self.target, wrong)

    def test_round_count_bound_is_enforced(self):
        wrong = replace(self.schedule, rounds=100001)
        with self.assertRaises(ValueError):
            regenerate_representation(self.target, wrong)

    def test_wrong_terminal_payload_is_detected(self):
        altered = self.terminal[:-1] + bytes([self.terminal[-1] ^ 1])
        result = audit_compact_regeneration(
            target_payload=self.target, terminal_payload=altered,
            schedule=self.schedule,
        )
        self.assertEqual(result.status, RegenerationStatus.RECOVERY_MISMATCH)

    def test_payload_length_is_preserved(self):
        self.assertEqual(len(self.terminal), len(self.target))

    def test_schedule_digest_binds_seed_and_round_count(self):
        first = audit_compact_regeneration(
            target_payload=self.target, terminal_payload=self.terminal,
            schedule=self.schedule,
        )
        changed = replace(self.schedule, rounds=74)
        second = audit_compact_regeneration(
            target_payload=self.target,
            terminal_payload=regenerate_representation(self.target, changed),
            schedule=changed,
        )
        self.assertNotEqual(first.schedule_digest_sha256, second.schedule_digest_sha256)

    def test_dependencies_are_explicit(self):
        result = audit_compact_regeneration(
            target_payload=self.target, terminal_payload=self.terminal,
            schedule=self.schedule,
        )
        self.assertEqual(
            result.dependencies,
            ("target payload bytes", "terminal payload bytes", "schedule identifier",
             "seed bytes", "round count"),
        )

    def test_empty_payloads_are_rejected(self):
        with self.assertRaises(ValueError):
            regenerate_representation(b"", self.schedule)
        with self.assertRaises(ValueError):
            recover_representation(b"", self.schedule)


if __name__ == "__main__":
    unittest.main()
