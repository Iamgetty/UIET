import unittest
from dataclasses import replace
from hashlib import sha256

from uiet.transformation_chain_audit import (
    ChainStatus,
    TransformationInstruction,
    TransformOperation,
    TransformationStage,
    audit_transformation_chain,
    build_transformation_chain,
)


class TransformationChainAuditTests(unittest.TestCase):
    def _chain(self):
        initial = b"information-continuity"
        instructions = (
            TransformationInstruction("xor-1", TransformOperation.XOR, b"key"),
            TransformationInstruction("rotate-2", TransformOperation.ROTATE_LEFT, 7),
            TransformationInstruction("reverse-3", TransformOperation.REVERSE),
            TransformationInstruction("xor-4", TransformOperation.XOR, b"new-binary-state"),
        )
        stages, terminal = build_transformation_chain(
            initial_payload=initial, instructions=instructions,
        )
        return initial, stages, terminal

    def test_mixed_transformation_chain_recovers_exact_initial_bytes(self):
        initial, stages, terminal = self._chain()
        result = audit_transformation_chain(
            initial_payload=initial, stages=stages, terminal_payload=terminal,
        )
        self.assertEqual(result.status, ChainStatus.VERIFIED_RECOVERY)
        self.assertTrue(result.exact_initial_recovery)
        self.assertEqual(result.recovered_payload, initial)
        self.assertEqual(result.verified_stage_ids, tuple(x.stage_id for x in stages))

    def test_every_intermediate_digest_is_bound(self):
        initial, stages, terminal = self._chain()
        changed = replace(stages[1], output_digest_sha256=sha256(b"wrong").hexdigest())
        result = audit_transformation_chain(
            initial_payload=initial, stages=(stages[0], changed, *stages[2:]),
            terminal_payload=terminal,
        )
        self.assertEqual(result.status, ChainStatus.INVALID_CHAIN)
        self.assertFalse(result.exact_initial_recovery)

    def test_terminal_representation_must_match_computed_chain(self):
        initial, stages, terminal = self._chain()
        result = audit_transformation_chain(
            initial_payload=initial, stages=stages, terminal_payload=terminal[:-1] + b"!",
        )
        self.assertEqual(result.status, ChainStatus.INVALID_CHAIN)

    def test_missing_xor_key_is_reported_as_missing_dependency(self):
        initial, stages, terminal = self._chain()
        missing = replace(stages[0], parameter=None)
        result = audit_transformation_chain(
            initial_payload=initial, stages=(missing, *stages[1:]),
            terminal_payload=terminal,
        )
        self.assertEqual(result.status, ChainStatus.INSUFFICIENT_DEPENDENCY)
        self.assertIn("xor-key:xor-1", result.dependencies)

    def test_wrong_xor_key_fails_integrity_check(self):
        initial, stages, terminal = self._chain()
        wrong = replace(stages[0], parameter=b"wrong")
        result = audit_transformation_chain(
            initial_payload=initial, stages=(wrong, *stages[1:]),
            terminal_payload=terminal,
        )
        self.assertEqual(result.status, ChainStatus.INVALID_CHAIN)

    def test_missing_rotation_amount_is_reported(self):
        initial, stages, terminal = self._chain()
        missing = replace(stages[1], parameter=None)
        result = audit_transformation_chain(
            initial_payload=initial, stages=(stages[0], missing, *stages[2:]),
            terminal_payload=terminal,
        )
        self.assertEqual(result.status, ChainStatus.INSUFFICIENT_DEPENDENCY)
        self.assertIn("rotation-amount:rotate-2", result.dependencies)

    def test_wrong_stage_order_is_rejected(self):
        initial, stages, terminal = self._chain()
        result = audit_transformation_chain(
            initial_payload=initial, stages=tuple(reversed(stages)),
            terminal_payload=terminal,
        )
        self.assertEqual(result.status, ChainStatus.INVALID_CHAIN)

    def test_removed_stage_is_detected(self):
        initial, stages, terminal = self._chain()
        result = audit_transformation_chain(
            initial_payload=initial, stages=stages[1:], terminal_payload=terminal,
        )
        self.assertEqual(result.status, ChainStatus.INVALID_CHAIN)

    def test_malformed_digest_is_rejected(self):
        initial, stages, terminal = self._chain()
        malformed = replace(stages[0], output_digest_sha256="not-a-digest")
        result = audit_transformation_chain(
            initial_payload=initial, stages=(malformed, *stages[1:]),
            terminal_payload=terminal,
        )
        self.assertEqual(result.status, ChainStatus.INVALID_CHAIN)

    def test_identity_chain_recovers_without_transformation_stages(self):
        initial = b"unchanged"
        result = audit_transformation_chain(
            initial_payload=initial, stages=(), terminal_payload=initial,
        )
        self.assertEqual(result.status, ChainStatus.VERIFIED_RECOVERY)
        self.assertEqual(result.recovered_payload, initial)

    def test_builder_rejects_duplicate_stage_ids(self):
        with self.assertRaises(ValueError):
            build_transformation_chain(
                initial_payload=b"abc",
                instructions=(
                    TransformationInstruction("same", TransformOperation.REVERSE),
                    TransformationInstruction("same", TransformOperation.REVERSE),
                ),
            )

    def test_auditor_rejects_duplicate_stage_ids(self):
        initial, stages, terminal = self._chain()
        duplicate = replace(stages[1], stage_id=stages[0].stage_id)
        with self.assertRaises(ValueError):
            audit_transformation_chain(
                initial_payload=initial, stages=(stages[0], duplicate, *stages[2:]),
                terminal_payload=terminal,
            )

    def test_empty_payload_is_rejected(self):
        with self.assertRaises(ValueError):
            build_transformation_chain(initial_payload=b"", instructions=())

    def test_parameterless_reverse_stage(self):
        initial = b"abcdef"
        stages, terminal = build_transformation_chain(
            initial_payload=initial,
            instructions=(TransformationInstruction("reverse", TransformOperation.REVERSE),),
        )
        self.assertEqual(terminal, b"fedcba")
        self.assertEqual(
            audit_transformation_chain(initial_payload=initial, stages=stages,
                                       terminal_payload=terminal).recovered_payload,
            initial,
        )


if __name__ == "__main__":
    unittest.main()
