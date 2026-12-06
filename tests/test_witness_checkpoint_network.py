import unittest
from dataclasses import replace

from uiet.asymmetric_identity import generate_private_key, public_key_hex
from uiet.transparency_gossip import TreeHead
from uiet.witness_checkpoint_network import (
    CheckpointReceipt, CheckpointStatus, CheckpointView, WitnessDiversityRequirements,
    WitnessIdentity, WitnessedCheckpoint, observe_checkpoint, sign_checkpoint,
    verify_checkpoint,
)


class WitnessCheckpointNetworkTests(unittest.TestCase):
    def setUp(self):
        self.keys = {f"w{i}": generate_private_key() for i in range(4)}
        self.identities = tuple(
            WitnessIdentity(name, name + "-key", public_key_hex(key),
                            "admin-" + name, "custody-" + name, "infra-" + name)
            for name, key in self.keys.items()
        )
        self.requirements = WitnessDiversityRequirements(3, 3, 3, 3)
        self.head = TreeHead("uiet.transparency.tree-head.v1", "log-A", 10, "a" * 64)

    def make(self, head=None, sequence=1, previous=None, names=None):
        names = names or tuple(self.keys)[:3]
        head = head or self.head
        receipts = tuple(sign_checkpoint(
            head, sequence=sequence, previous_checkpoint_sha256=previous,
            witness_id=name, key_id=name + "-key", private_key=self.keys[name]
        ) for name in names)
        return WitnessedCheckpoint(head, sequence, previous, receipts)

    def assess(self, checkpoint=None, **kwargs):
        return verify_checkpoint(checkpoint or self.make(), identities=self.identities,
                                 requirements=self.requirements, **kwargs)

    def test_valid_ed25519_witness_quorum(self):
        result = self.assess()
        self.assertEqual(result.status, CheckpointStatus.ACCEPTED_INITIAL)
        self.assertEqual(len(result.valid_witness_ids), 3)

    def test_receipt_tampering_rejected(self):
        cp = self.make()
        bad = replace(cp, receipts=(replace(cp.receipts[0], signature_hex="0" * 128), *cp.receipts[1:]))
        result = self.assess(bad)
        self.assertEqual(result.status, CheckpointStatus.INVALID_QUORUM)
        self.assertNotIn("w0", result.valid_witness_ids)

    def test_wrong_key_id_rejected(self):
        cp = self.make()
        bad = replace(cp, receipts=(replace(cp.receipts[0], key_id="wrong"), *cp.receipts[1:]))
        self.assertNotIn("w0", self.assess(bad).valid_witness_ids)

    def test_duplicate_witness_receipts_do_not_inflate_quorum(self):
        cp = self.make(names=("w0", "w0", "w0"))
        self.assertEqual(self.assess(cp).status, CheckpointStatus.INVALID_QUORUM)

    def test_revoked_witness_not_counted(self):
        identities = (replace(self.identities[0], revoked=True), *self.identities[1:])
        result = verify_checkpoint(self.make(), identities=identities,
                                   requirements=self.requirements)
        self.assertNotIn("w0", result.valid_witness_ids)
        self.assertEqual(result.status, CheckpointStatus.INVALID_QUORUM)

    def test_compromised_domains_removed_from_quorum(self):
        result = self.assess(compromised_administrator_domains=frozenset({"admin-w0", "admin-w1"}))
        self.assertEqual(result.status, CheckpointStatus.INVALID_QUORUM)

    def test_shared_administrator_domain_fails_diversity(self):
        identities = tuple(replace(x, administrator_domain="same-admin") for x in self.identities)
        result = verify_checkpoint(self.make(), identities=identities,
                                   requirements=self.requirements)
        self.assertEqual(result.status, CheckpointStatus.INVALID_DIVERSITY)

    def test_shared_custody_domain_fails_diversity(self):
        identities = tuple(replace(x, custody_domain="same-custody") for x in self.identities)
        result = verify_checkpoint(self.make(), identities=identities,
                                   requirements=self.requirements)
        self.assertEqual(result.status, CheckpointStatus.INVALID_DIVERSITY)

    def test_shared_infrastructure_fails_diversity(self):
        identities = tuple(replace(x, infrastructure_domain="same-infra") for x in self.identities)
        result = verify_checkpoint(self.make(), identities=identities,
                                   requirements=self.requirements)
        self.assertEqual(result.status, CheckpointStatus.INVALID_DIVERSITY)

    def test_invalid_threshold_rejected(self):
        result = verify_checkpoint(self.make(), identities=self.identities,
            requirements=WitnessDiversityRequirements(0, 1, 1, 1))
        self.assertEqual(result.status, CheckpointStatus.INVALID_DIVERSITY)

    def test_checkpoint_signature_binds_predecessor(self):
        cp = self.make(previous="b" * 64)
        altered = replace(cp, previous_checkpoint_sha256="c" * 64)
        self.assertEqual(self.assess(altered).status, CheckpointStatus.INVALID_QUORUM)

    def test_checkpoint_signature_binds_sequence(self):
        cp = self.make(sequence=2)
        altered = replace(cp, sequence=3)
        self.assertEqual(self.assess(altered).status, CheckpointStatus.INVALID_QUORUM)

    def test_initial_view_accepts_verified_checkpoint(self):
        result = observe_checkpoint(CheckpointView(), self.assess())
        self.assertEqual(result.status, CheckpointStatus.ACCEPTED_INITIAL)
        self.assertEqual(result.view.sequence, 1)

    def test_same_checkpoint_is_repeated(self):
        accepted = self.assess()
        result = observe_checkpoint(accepted.view, accepted)
        self.assertEqual(result.status, CheckpointStatus.REPEATED)

    def test_same_sequence_different_digest_is_fork(self):
        accepted = self.assess()
        fork = self.assess(self.make(head=replace(self.head, root_sha256="b" * 64)))
        result = observe_checkpoint(accepted.view, fork)
        self.assertEqual(result.status, CheckpointStatus.FORK_DETECTED)
        self.assertEqual(result.view, accepted.view)

    def test_older_checkpoint_is_rollback(self):
        accepted = self.assess()
        newer = self.assess(self.make(sequence=2, previous=accepted.view.checkpoint_sha256))
        advanced = observe_checkpoint(accepted.view, newer)
        old = observe_checkpoint(advanced.view, accepted)
        self.assertEqual(old.status, CheckpointStatus.ROLLBACK_DETECTED)

    def test_sequence_gap_rejected(self):
        accepted = self.assess()
        later = self.assess(self.make(sequence=3, previous=accepted.view.checkpoint_sha256))
        result = observe_checkpoint(accepted.view, later)
        self.assertEqual(result.status, CheckpointStatus.GAP_OR_BAD_PREDECESSOR)

    def test_wrong_predecessor_digest_rejected_even_at_next_sequence(self):
        accepted = self.assess()
        next_checkpoint = self.assess(self.make(sequence=2, previous="f" * 64))
        result = observe_checkpoint(accepted.view, next_checkpoint)
        self.assertEqual(result.status, CheckpointStatus.GAP_OR_BAD_PREDECESSOR)
        self.assertEqual(result.view, accepted.view)

    def test_wrong_log_rejected(self):
        accepted = self.assess()
        other = self.assess(self.make(head=replace(self.head, log_id="log-B"), sequence=2))
        result = observe_checkpoint(accepted.view, other)
        self.assertEqual(result.status, CheckpointStatus.INVALID_CHECKPOINT)

    def test_checkpoint_claims_no_trusted_time_or_actual_independence(self):
        result = self.assess()
        self.assertTrue(result.declared_independence_only)
        self.assertFalse(result.trusted_timestamp_established)


if __name__ == "__main__":
    unittest.main()
