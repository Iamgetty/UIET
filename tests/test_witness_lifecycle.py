import unittest
from dataclasses import replace

from uiet.witness_lifecycle import (
    HMACKey, HistoricalValidity, KeyLifecycle, KeyRecord, RevocationStatement,
    RevocationStatus, RevocationView, assess_historical_signature,
    create_key_transition, observe_revocation, revocation_digest, sign_revocation,
    verify_key_transition,
)


def key(name):
    return HMACKey(name, (name + "-secret-material-long-enough-for-test").encode())


class WitnessLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.signers = {name: key(name) for name in ("r1", "r2", "r3")}
        self.empty = RevocationView("governance")

    def statement(self, sequence=1, previous=None, revoked=(), compromised=(), times=()):
        base = RevocationStatement("uiet.revocation.v1", "governance",
            sequence, previous, tuple(revoked), tuple(compromised), tuple(times))
        return sign_revocation(base, tuple(self.signers.values()))

    def test_old_key_and_new_key_both_authenticate_rotation(self):
        old, new = key("old"), key("new")
        current = KeyRecord("witness", "old", 4)
        transition = create_key_transition("witness", old, new, 4)
        self.assertTrue(verify_key_transition(transition, old_key=old,
            new_key=new, current=current))

    def test_transition_rejects_wrong_epoch(self):
        old, new = key("old"), key("new")
        transition = create_key_transition("witness", old, new, 4)
        self.assertFalse(verify_key_transition(transition, old_key=old,
            new_key=new, current=KeyRecord("witness", "old", 3)))

    def test_transition_rejects_retired_old_key(self):
        old, new = key("old"), key("new")
        transition = create_key_transition("witness", old, new, 4)
        current = KeyRecord("witness", "old", 4, KeyLifecycle.RETIRED)
        self.assertFalse(verify_key_transition(transition, old_key=old,
            new_key=new, current=current))

    def test_transition_rejects_missing_new_key_confirmation(self):
        old, new = key("old"), key("new")
        transition = create_key_transition("witness", old, new, 1)
        altered = replace(transition, new_key_confirmation=key("other").sign(b"wrong"))
        self.assertFalse(verify_key_transition(altered, old_key=old,
            new_key=new, current=KeyRecord("witness", "old", 1)))

    def test_first_revocation_checkpoint_is_accepted_by_quorum(self):
        statement = self.statement(revoked=("old-key",))
        result = observe_revocation(self.empty, statement,
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, RevocationStatus.ACCEPTED_INITIAL)
        self.assertIn("old-key", result.view.revoked_key_ids)

    def test_revocation_chain_advances_only_from_predecessor_digest(self):
        first = self.statement()
        accepted = observe_revocation(self.empty, first,
            trusted_signers=self.signers, quorum=2)
        second = self.statement(2, revocation_digest(first), compromised=("k2",))
        advanced = observe_revocation(accepted.view, second,
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(advanced.status, RevocationStatus.ACCEPTED_ADVANCED)
        self.assertIn("k2", advanced.view.compromised_key_ids)

    def test_duplicate_signers_do_not_inflate_quorum(self):
        statement = self.statement()
        repeated = replace(statement, signatures=(statement.signatures[0],) * 3)
        result = observe_revocation(self.empty, repeated,
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, RevocationStatus.INVALID_QUORUM)

    def test_tampered_revocation_signature_is_rejected(self):
        statement = self.statement()
        altered = replace(statement, signatures=(replace(
            statement.signatures[0], signature_hex="0" * 64),))
        result = observe_revocation(self.empty, altered,
            trusted_signers=self.signers, quorum=1)
        self.assertEqual(result.status, RevocationStatus.INVALID_QUORUM)

    def test_same_sequence_conflicting_statement_is_fork(self):
        first = self.statement()
        accepted = observe_revocation(self.empty, first,
            trusted_signers=self.signers, quorum=2)
        conflict = self.statement(revoked=("different-key",))
        result = observe_revocation(accepted.view, conflict,
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, RevocationStatus.FORK_DETECTED)
        self.assertEqual(result.view, accepted.view)

    def test_older_statement_is_rollback(self):
        first = self.statement()
        accepted = observe_revocation(self.empty, first,
            trusted_signers=self.signers, quorum=2)
        second = self.statement(2, revocation_digest(first))
        advanced = observe_revocation(accepted.view, second,
            trusted_signers=self.signers, quorum=2)
        result = observe_revocation(advanced.view, first,
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, RevocationStatus.ROLLBACK_DETECTED)

    def test_missing_predecessor_is_rejected_without_advancing(self):
        result = observe_revocation(self.empty, self.statement(2, "a" * 64),
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(result.status, RevocationStatus.GAP_OR_BAD_PREDECESSOR)
        self.assertEqual(result.view, self.empty)

    def test_clients_with_different_views_converge_by_valid_chain(self):
        first = self.statement()
        client_a = observe_revocation(self.empty, first,
            trusted_signers=self.signers, quorum=2).view
        client_b = observe_revocation(self.empty, first,
            trusted_signers=self.signers, quorum=2).view
        second = self.statement(2, revocation_digest(first), revoked=("k3",))
        a2 = observe_revocation(client_a, second,
            trusted_signers=self.signers, quorum=2)
        b2 = observe_revocation(client_b, second,
            trusted_signers=self.signers, quorum=2)
        self.assertEqual(a2.view, b2.view)

    def test_unknown_compromise_time_is_indeterminate(self):
        view = RevocationView("governance", 1, "a" * 64,
            compromised_key_ids=frozenset({"key-x"}))
        result = assess_historical_signature(
            key=KeyRecord("w", "key-x", 2, KeyLifecycle.COMPROMISED),
            signature_valid=True, signed_at_declared="2026-01-01",
            revocation_view=view)
        self.assertEqual(result, HistoricalValidity.INDETERMINATE_COMPROMISE_TIME_UNKNOWN)

    def test_declared_pre_and_post_compromise_times_are_only_claims(self):
        view = RevocationView("governance", 1, "a" * 64,
            compromised_key_ids=frozenset({"key-x"}),
            compromise_times_declared=(("key-x", "2026-05-01"),))
        key_record = KeyRecord("w", "key-x", 2, KeyLifecycle.COMPROMISED)
        before = assess_historical_signature(key=key_record, signature_valid=True,
            signed_at_declared="2026-04-01", revocation_view=view)
        after = assess_historical_signature(key=key_record, signature_valid=True,
            signed_at_declared="2026-06-01", revocation_view=view)
        self.assertEqual(before, HistoricalValidity.CLAIMED_PRE_COMPROMISE)
        self.assertEqual(after, HistoricalValidity.CLAIMED_POST_COMPROMISE)

    def test_revoked_key_is_not_historically_accepted(self):
        view = RevocationView("governance", 1, "a" * 64,
            revoked_key_ids=frozenset({"key-x"}))
        result = assess_historical_signature(
            key=KeyRecord("w", "key-x", 1, KeyLifecycle.REVOKED),
            signature_valid=True, signed_at_declared="2026-01-01",
            revocation_view=view)
        self.assertEqual(result, HistoricalValidity.INVALID_KEY_STATE)

    def test_retired_key_can_remain_historically_valid(self):
        result = assess_historical_signature(
            key=KeyRecord("w", "old", 1, KeyLifecycle.RETIRED),
            signature_valid=True, signed_at_declared="2026-01-01",
            revocation_view=self.empty)
        self.assertEqual(result, HistoricalValidity.VALID_UNDER_CURRENT_RECORD)

    def test_no_central_authority_or_trusted_time_is_claimed(self):
        result = observe_revocation(self.empty, self.statement(),
            trusted_signers=self.signers, quorum=2)
        self.assertFalse(result.central_authority_required)
        self.assertFalse(result.trusted_timestamp_established)


if __name__ == "__main__":
    unittest.main()
