import unittest
from dataclasses import replace

from uiet.transparency_gossip import (
    ClientView, ConsistencyProof, GossipStatus, TransparencyLog,
    WitnessAuthenticator, WitnessPolicy, observe_tree_head,
    verify_consistency, verify_inclusion,
)


SECRETS = {
    "w1": b"witness-one-secret-material-at-least-32-bytes",
    "w2": b"witness-two-secret-material-at-least-32-bytes",
    "w3": b"witness-three-secret-material-at-least-32-bytes",
}


def event(value):
    import hashlib
    return hashlib.sha256(value.encode()).hexdigest()


class TransparencyGossipTests(unittest.TestCase):
    def setUp(self):
        self.witnesses = {
            name: WitnessAuthenticator(witness_id=name, secret=secret)
            for name, secret in SECRETS.items()
        }
        self.policies = {
            name: WitnessPolicy(authenticator)
            for name, authenticator in self.witnesses.items()
        }

    def log(self, count, name="log-a"):
        log = TransparencyLog(name)
        for index in range(count):
            log = log.append(event(f"event-{index}"))
        return log

    def witness(self, log):
        return log.witnessed(tuple(self.witnesses.values()))

    def test_inclusion_proofs_verify_for_every_leaf_in_non_power_of_two_trees(self):
        for size in range(1, 18):
            log = self.log(size)
            for index in range(size):
                self.assertTrue(verify_inclusion(
                    log.event_digests[index], log.inclusion_proof(index), log.tree_head
                ), (size, index))

    def test_inclusion_proof_rejects_wrong_leaf_and_modified_path(self):
        log = self.log(5)
        proof = log.inclusion_proof(2)
        self.assertFalse(verify_inclusion(event("not-the-event"), proof, log.tree_head))
        altered = replace(proof, audit_path=("f" * 64,) + proof.audit_path[1:])
        self.assertFalse(verify_inclusion(log.event_digests[2], altered, log.tree_head))

    def test_inclusion_index_out_of_range_is_rejected(self):
        with self.assertRaises(IndexError):
            self.log(2).inclusion_proof(2)

    def test_consistency_proofs_verify_for_all_prefix_sizes(self):
        log = self.log(11)
        for old_size in range(12):
            old = self.log(old_size).tree_head
            proof = log.consistency_proof(old_size)
            self.assertTrue(verify_consistency(proof, old, log.tree_head), old_size)

    def test_consistency_proof_rejects_altered_prefix_or_suffix(self):
        old, new = self.log(3), self.log(7)
        proof = new.consistency_proof(3)
        altered = replace(proof, appended_leaf_hashes=("f" * 64,) + proof.appended_leaf_hashes[1:])
        self.assertFalse(verify_consistency(altered, old.tree_head, new.tree_head))

    def test_consistency_proof_rejects_different_log(self):
        old, new = self.log(2), self.log(4, "log-b")
        self.assertFalse(verify_consistency(
            new.consistency_proof(2), old.tree_head, new.tree_head
        ))

    def test_client_accepts_initial_witnessed_head(self):
        result = observe_tree_head(
            ClientView(), self.witness(self.log(3)),
            trusted_witnesses=self.policies, quorum=2,
        )
        self.assertEqual(result.status, GossipStatus.ACCEPTED_INITIAL)
        self.assertEqual(result.view.head.tree_size, 3)

    def test_client_accepts_consistent_growth(self):
        old, new = self.log(3), self.log(6)
        view = ClientView(old.tree_head)
        result = observe_tree_head(
            view, self.witness(new), trusted_witnesses=self.policies,
            quorum=2, consistency_proof=new.consistency_proof(3),
        )
        self.assertEqual(result.status, GossipStatus.ACCEPTED_CONSISTENT)
        self.assertEqual(result.view.head, new.tree_head)

    def test_client_detects_same_size_fork(self):
        old = self.log(3)
        fork = TransparencyLog("log-a").append(event("different-0"))
        fork = fork.append(event("different-1")).append(event("different-2"))
        result = observe_tree_head(
            ClientView(old.tree_head), self.witness(fork),
            trusted_witnesses=self.policies, quorum=2,
        )
        self.assertEqual(result.status, GossipStatus.FORK_DETECTED)
        self.assertEqual(result.view.head, old.tree_head)

    def test_client_detects_rollback(self):
        old, smaller = self.log(5), self.log(2)
        result = observe_tree_head(
            ClientView(old.tree_head), self.witness(smaller),
            trusted_witnesses=self.policies, quorum=2,
        )
        self.assertEqual(result.status, GossipStatus.ROLLBACK_DETECTED)

    def test_client_rejects_growth_without_consistency_proof(self):
        old, new = self.log(2), self.log(4)
        result = observe_tree_head(
            ClientView(old.tree_head), self.witness(new),
            trusted_witnesses=self.policies, quorum=2,
        )
        self.assertEqual(result.status, GossipStatus.INVALID_CONSISTENCY_PROOF)

    def test_client_rejects_invalid_consistency_proof_without_advancing_view(self):
        old, new = self.log(2), self.log(4)
        proof = replace(new.consistency_proof(2), prior_leaf_hashes=("a" * 64, "b" * 64))
        result = observe_tree_head(
            ClientView(old.tree_head), self.witness(new),
            trusted_witnesses=self.policies, quorum=2, consistency_proof=proof,
        )
        self.assertEqual(result.status, GossipStatus.INVALID_CONSISTENCY_PROOF)
        self.assertEqual(result.view.head, old.tree_head)

    def test_witness_quorum_is_required(self):
        signed = self.log(1).witnessed((self.witnesses["w1"],))
        result = observe_tree_head(
            ClientView(), signed, trusted_witnesses=self.policies, quorum=2,
        )
        self.assertEqual(result.status, GossipStatus.INVALID_WITNESS_QUORUM)

    def test_untrusted_or_tampered_witness_signature_is_ignored(self):
        signed = self.witness(self.log(2))
        bad = replace(signed.signatures[0], signature_hex="0" * 64)
        altered = replace(signed, signatures=(bad,) + signed.signatures[1:])
        result = observe_tree_head(
            ClientView(), altered, trusted_witnesses=self.policies, quorum=3,
        )
        self.assertEqual(result.status, GossipStatus.INVALID_WITNESS_QUORUM)

    def test_duplicate_witness_signatures_do_not_inflate_quorum(self):
        signed = self.log(1).witnessed((self.witnesses["w1"],))
        duplicated = replace(signed, signatures=signed.signatures * 3)
        result = observe_tree_head(
            ClientView(), duplicated, trusted_witnesses=self.policies, quorum=2,
        )
        self.assertEqual(result.status, GossipStatus.INVALID_WITNESS_QUORUM)

    def test_repeated_head_is_idempotent(self):
        log = self.log(3)
        first = observe_tree_head(
            ClientView(), self.witness(log), trusted_witnesses=self.policies, quorum=2,
        )
        second = observe_tree_head(
            first.view, self.witness(log), trusted_witnesses=self.policies, quorum=2,
        )
        self.assertEqual(second.status, GossipStatus.REPEATED_HEAD)

    def test_client_rejects_different_log_id(self):
        old, other = self.log(2), self.log(3, "log-b")
        result = observe_tree_head(
            ClientView(old.tree_head), self.witness(other),
            trusted_witnesses=self.policies, quorum=2,
            consistency_proof=other.consistency_proof(2),
        )
        self.assertEqual(result.status, GossipStatus.INVALID_CONSISTENCY_PROOF)

    def test_tree_append_is_immutable_and_invalid_digest_rejected(self):
        log = self.log(1)
        extended = log.append(event("next"))
        self.assertEqual(len(log.event_digests), 1)
        self.assertEqual(len(extended.event_digests), 2)
        with self.assertRaises(ValueError):
            log.append("not-a-digest")

    def test_claims_remain_bounded(self):
        result = observe_tree_head(
            ClientView(), self.witness(self.log(1)),
            trusted_witnesses=self.policies, quorum=2,
        )
        self.assertFalse(result.provider_independence_established)
        self.assertFalse(result.trusted_timestamp_established)
        self.assertFalse(result.storage_independent_existence_established)


if __name__ == "__main__":
    unittest.main()
