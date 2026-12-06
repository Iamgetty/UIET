import unittest
from dataclasses import replace

from uiet.revocation_gossip import (
    HistoryValidation, PeerHistoryEnvelope, ReconciliationStatus,
    RevocationHistory, exchange_peer_history, reconcile_histories, validate_history,
)
from uiet.witness_lifecycle import (
    HMACKey, RevocationStatement, revocation_digest, sign_revocation,
)


def key(name):
    return HMACKey(name, (name + "-secret-material-long-enough-for-test").encode())


class RevocationGossipTests(unittest.TestCase):
    def setUp(self):
        self.signers = {name: key(name) for name in ("g1", "g2", "g3")}

    def statement(self, sequence, previous, revoked=(), compromised=()):
        base = RevocationStatement("uiet.revocation.v1", "gov",
            sequence, previous, tuple(revoked), tuple(compromised), ())
        return sign_revocation(base, tuple(self.signers.values()))

    def chain(self, branch="a", length=2):
        result = []
        previous = None
        for seq in range(1, length + 1):
            item = self.statement(seq, previous,
                revoked=((f"{branch}-{seq}",) if seq == length else ()))
            result.append(item)
            previous = revocation_digest(item)
        return RevocationHistory("gov", tuple(result))

    def test_identical_histories_are_same(self):
        h = self.chain()
        result = reconcile_histories(h, h, trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, ReconciliationStatus.SAME_HISTORY)

    def test_local_history_can_be_prefix_of_remote(self):
        short, long = self.chain(length=1), self.chain(length=3)
        result = reconcile_histories(short, long, trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, ReconciliationStatus.LOCAL_IS_PREFIX)
        self.assertEqual(result.common_prefix_length, 1)

    def test_remote_history_can_be_prefix_of_local(self):
        short, long = self.chain(length=1), self.chain(length=3)
        result = reconcile_histories(long, short, trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, ReconciliationStatus.REMOTE_IS_PREFIX)

    def test_two_valid_histories_with_same_parent_are_fork(self):
        first = self.statement(1, None)
        parent = revocation_digest(first)
        a = self.statement(2, parent, revoked=("key-a",))
        b = self.statement(2, parent, revoked=("key-b",))
        left, right = RevocationHistory("gov", (first, a)), RevocationHistory("gov", (first, b))
        result = reconcile_histories(left, right, trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, ReconciliationStatus.FORK_CONFIRMED)
        self.assertEqual(result.first_conflicting_sequence, 2)
        self.assertNotEqual(result.local_digest_at_conflict, result.remote_digest_at_conflict)

    def test_fork_reconciliation_preserves_both_branches(self):
        first = self.statement(1, None)
        parent = revocation_digest(first)
        left = RevocationHistory("gov", (first, self.statement(2, parent, revoked=("x",))))
        right = RevocationHistory("gov", (first, self.statement(2, parent, revoked=("y",))))
        result = reconcile_histories(left, right, trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.local_history, left)
        self.assertEqual(result.remote_history, right)
        self.assertFalse(result.winner_selected)

    def test_higher_sequence_is_not_used_to_choose_fork_winner(self):
        first = self.statement(1, None)
        a2 = self.statement(2, revocation_digest(first), revoked=("a",))
        b2 = self.statement(2, revocation_digest(first), revoked=("b",))
        b3 = self.statement(3, revocation_digest(b2), revoked=("c",))
        left, right = RevocationHistory("gov", (first, a2)), RevocationHistory("gov", (first, b2, b3))
        result = reconcile_histories(left, right, trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, ReconciliationStatus.FORK_CONFIRMED)
        self.assertFalse(result.highest_sequence_used_as_authority)

    def test_invalid_local_history_is_rejected(self):
        good = self.chain()
        bad = RevocationHistory("gov", (replace(good.statements[0], signatures=()),))
        result = reconcile_histories(bad, good, trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, ReconciliationStatus.INVALID_LOCAL_HISTORY)

    def test_invalid_remote_history_is_rejected(self):
        good = self.chain()
        bad = RevocationHistory("gov", (replace(good.statements[0], signatures=()),))
        result = reconcile_histories(good, bad, trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, ReconciliationStatus.INVALID_REMOTE_HISTORY)

    def test_sequence_gap_is_invalid(self):
        first = self.statement(1, None)
        third = self.statement(3, revocation_digest(first))
        history = RevocationHistory("gov", (first, third))
        result = validate_history(history, trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, HistoryValidation.INVALID_OR_INCOMPLETE)

    def test_wrong_predecessor_is_invalid(self):
        first = self.statement(1, None)
        second = self.statement(2, "f" * 64)
        result = validate_history(RevocationHistory("gov", (first, second)),
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, HistoryValidation.INVALID_OR_INCOMPLETE)

    def test_different_authority_namespaces_do_not_reconcile(self):
        result = reconcile_histories(RevocationHistory("gov-a"), RevocationHistory("gov-b"),
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, ReconciliationStatus.DIFFERENT_AUTHORITY)

    def test_peer_exchange_returns_comparison_without_mutating_local(self):
        local, remote = self.chain(length=1), self.chain(length=2)
        result = exchange_peer_history(local, PeerHistoryEnvelope("peer-1", remote),
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, ReconciliationStatus.LOCAL_IS_PREFIX)
        self.assertEqual(local, result.local_history)

    def test_insufficient_quorum_invalidates_history(self):
        h = self.chain()
        result = validate_history(h, trusted_signers=self.signers, quorum=3)
        self.assertEqual(result.status, HistoryValidation.VALID)

    def test_tampered_signature_invalidates_history(self):
        h = self.chain(length=1)
        bad_statement = replace(h.statements[0],
            signatures=(replace(h.statements[0].signatures[0], signature_hex="0"*64),))
        result = validate_history(RevocationHistory("gov", (bad_statement,)),
            trusted_signers=self.signers, quorum=1)
        self.assertEqual(result.status, HistoryValidation.INVALID_OR_INCOMPLETE)

    def test_empty_histories_are_same_empty_prefix(self):
        result = reconcile_histories(RevocationHistory("gov"), RevocationHistory("gov"),
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, ReconciliationStatus.SAME_HISTORY)
        self.assertEqual(result.common_prefix_length, 0)

    def test_arrival_order_does_not_change_conflict_classification(self):
        first = self.statement(1, None)
        parent = revocation_digest(first)
        left = RevocationHistory("gov", (first, self.statement(2, parent, revoked=("left",))))
        right = RevocationHistory("gov", (first, self.statement(2, parent, revoked=("right",))))
        a = reconcile_histories(left, right, trusted_signers=self.signers, quorum=2)
        b = reconcile_histories(right, left, trusted_signers=self.signers, quorum=2)
        self.assertEqual(a.status, b.status)
        self.assertEqual(a.first_conflicting_sequence, b.first_conflicting_sequence)
        self.assertFalse(a.arrival_order_used)


if __name__ == "__main__":
    unittest.main()
