import unittest

from uiet.asymmetric_identity import generate_private_key, public_key_hex
from uiet.transparency_gossip import TransparencyLog
from uiet.witness_checkpoint_network import (
    CheckpointStatus, CheckpointView, WitnessDiversityRequirements,
    WitnessIdentity, WitnessedCheckpoint, sign_checkpoint,
)
from uiet.witness_checkpoint_integration import observe_consistent_checkpoint


class IntegratedCheckpointTests(unittest.TestCase):
    def setUp(self):
        self.keys = {f"w{i}": generate_private_key() for i in range(3)}
        self.identities = tuple(WitnessIdentity(
            name, name + "-key", public_key_hex(key),
            "admin-" + name, "custody-" + name, "infra-" + name
        ) for name, key in self.keys.items())
        self.requirements = WitnessDiversityRequirements(3, 3, 3, 3)

    def checkpoint(self, head, sequence, previous):
        receipts = tuple(sign_checkpoint(
            head, sequence=sequence, previous_checkpoint_sha256=previous,
            witness_id=name, key_id=name + "-key", private_key=key
        ) for name, key in self.keys.items())
        return WitnessedCheckpoint(head, sequence, previous, receipts)

    def test_initial_checkpoint_accepts_quorum_without_consistency_proof(self):
        log = TransparencyLog("log-A").append("a" * 64)
        result = observe_consistent_checkpoint(
            CheckpointView(), None, self.checkpoint(log.tree_head, 1, None),
            identities=self.identities, requirements=self.requirements,
        )
        self.assertEqual(result.assessment.status, CheckpointStatus.ACCEPTED_INITIAL)
        self.assertTrue(result.state_advanced)
        self.assertFalse(result.consistency_verified)

    def test_initial_checkpoint_must_start_at_sequence_one(self):
        log = TransparencyLog("log-A").append("a" * 64)
        result = observe_consistent_checkpoint(
            CheckpointView(), None, self.checkpoint(log.tree_head, 2, None),
            identities=self.identities, requirements=self.requirements,
        )
        self.assertEqual(result.assessment.status, CheckpointStatus.INVALID_CHECKPOINT)
        self.assertFalse(result.state_advanced)

    def test_valid_signed_successor_with_consistency_proof_advances(self):
        first = TransparencyLog("log-A").append("a" * 64)
        second = first.append("b" * 64)
        first_checkpoint = self.checkpoint(first.tree_head, 1, None)
        first_result = observe_consistent_checkpoint(
            CheckpointView(), None, first_checkpoint,
            identities=self.identities, requirements=self.requirements,
        )
        second_checkpoint = self.checkpoint(
            second.tree_head, 2, first_result.assessment.view.checkpoint_sha256
        )
        result = observe_consistent_checkpoint(
            first_result.assessment.view, first.tree_head, second_checkpoint,
            identities=self.identities, requirements=self.requirements,
            consistency_proof=second.consistency_proof(1),
        )
        self.assertEqual(result.assessment.status, CheckpointStatus.ACCEPTED_ADVANCED)
        self.assertTrue(result.consistency_verified)
        self.assertTrue(result.state_advanced)

    def test_missing_consistency_proof_does_not_advance(self):
        first = TransparencyLog("log-A").append("a" * 64)
        second = first.append("b" * 64)
        prior = observe_consistent_checkpoint(
            CheckpointView(), None, self.checkpoint(first.tree_head, 1, None),
            identities=self.identities, requirements=self.requirements,
        )
        candidate = self.checkpoint(second.tree_head, 2,
                                    prior.assessment.view.checkpoint_sha256)
        result = observe_consistent_checkpoint(
            prior.assessment.view, first.tree_head, candidate,
            identities=self.identities, requirements=self.requirements,
        )
        self.assertEqual(result.assessment.status, CheckpointStatus.INVALID_CONSISTENCY_PROOF)
        self.assertFalse(result.state_advanced)
        self.assertEqual(result.accepted_tree_head, first.tree_head)

    def test_tampered_consistency_proof_does_not_advance(self):
        first = TransparencyLog("log-A").append("a" * 64)
        second = first.append("b" * 64)
        prior = observe_consistent_checkpoint(
            CheckpointView(), None, self.checkpoint(first.tree_head, 1, None),
            identities=self.identities, requirements=self.requirements,
        )
        candidate = self.checkpoint(second.tree_head, 2,
                                    prior.assessment.view.checkpoint_sha256)
        proof = second.consistency_proof(1)
        from dataclasses import replace
        bad = replace(proof, appended_leaf_hashes=("f" * 64,))
        result = observe_consistent_checkpoint(
            prior.assessment.view, first.tree_head, candidate,
            identities=self.identities, requirements=self.requirements,
            consistency_proof=bad,
        )
        self.assertEqual(result.assessment.status, CheckpointStatus.INVALID_CONSISTENCY_PROOF)
        self.assertFalse(result.state_advanced)

    def test_signed_checkpoint_with_wrong_predecessor_does_not_advance(self):
        first = TransparencyLog("log-A").append("a" * 64)
        second = first.append("b" * 64)
        prior = observe_consistent_checkpoint(
            CheckpointView(), None, self.checkpoint(first.tree_head, 1, None),
            identities=self.identities, requirements=self.requirements,
        )
        candidate = self.checkpoint(second.tree_head, 2, "f" * 64)
        result = observe_consistent_checkpoint(
            prior.assessment.view, first.tree_head, candidate,
            identities=self.identities, requirements=self.requirements,
            consistency_proof=second.consistency_proof(1),
        )
        self.assertEqual(result.assessment.status, CheckpointStatus.GAP_OR_BAD_PREDECESSOR)
        self.assertFalse(result.state_advanced)

    def test_retained_view_must_match_retained_tree_head(self):
        first = TransparencyLog("log-A").append("a" * 64)
        prior = observe_consistent_checkpoint(
            CheckpointView(), None, self.checkpoint(first.tree_head, 1, None),
            identities=self.identities, requirements=self.requirements,
        )
        altered = TransparencyLog("log-A").append("z" * 64).tree_head
        next_log = first.append("b" * 64)
        candidate = self.checkpoint(next_log.tree_head, 2,
                                    prior.assessment.view.checkpoint_sha256)
        result = observe_consistent_checkpoint(
            prior.assessment.view, altered, candidate,
            identities=self.identities, requirements=self.requirements,
            consistency_proof=next_log.consistency_proof(1),
        )
        self.assertEqual(result.assessment.status, CheckpointStatus.INVALID_CHECKPOINT)
        self.assertFalse(result.state_advanced)


if __name__ == "__main__":
    unittest.main()
