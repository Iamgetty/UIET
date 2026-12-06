import unittest
from dataclasses import replace

from uiet.asymmetric_identity import Ed25519Credential, generate_private_key, public_key_hex
from uiet.trust_root_lifecycle import TrustRootHistory, TrustRootPolicy
from uiet.identity_continuity import (
    ContinuityRegistry, ContinuityStatus, TransitionKind,
    append_identity_transition, sign_identity_transition, verify_identity_transition,
)


class IdentityContinuityTests(unittest.TestCase):
    def setUp(self):
        self.root = generate_private_key()
        self.root2 = generate_private_key()
        self.recovery = generate_private_key()
        self.history = TrustRootHistory(TrustRootPolicy(
            "authority-A", 1, (("root-A", public_key_hex(self.root)),), 1,
            (("recovery-A", public_key_hex(self.recovery)),), 1))
        self.old = generate_private_key()
        self.new = generate_private_key()
        self.old_credential = Ed25519Credential("peer-A", "key-1", public_key_hex(self.old), 1, "authority-A")
        self.new_credential = Ed25519Credential("peer-A", "key-2", public_key_hex(self.new), 2, "authority-A")

    def signed(self, kind=TransitionKind.KEY_ROTATION, **kwargs):
        return sign_identity_transition(
            kind=kind, identity_id="identity-X", sequence=kwargs.pop("sequence", 1),
            previous_transition_sha256=kwargs.pop("previous_transition_sha256", "0" * 64),
            authority_id="authority-A", root_epoch=1, root_key_id="root-A",
            predecessor=self.old_credential, predecessor_private_key=self.old,
            successor=self.new_credential, successor_private_key=self.new,
            authority_private_key=self.root, **kwargs)

    def test_key_rotation_verifies_three_distinct_signatures(self):
        t = self.signed()
        result = verify_identity_transition(t, authority_history=self.history,
            predecessor=self.old_credential, successor=self.new_credential)
        self.assertEqual(result.status, ContinuityStatus.VERIFIED)
        self.assertTrue(result.cryptographic_continuity)
        self.assertTrue(result.identity_continuity)
        self.assertFalse(result.information_lineage)

    def test_registry_reverifies_and_appends(self):
        t = self.signed()
        registry = append_identity_transition(ContinuityRegistry(), t,
            authority_history=self.history, predecessor=self.old_credential,
            successor=self.new_credential)
        self.assertEqual(len(registry.events), 1)
        self.assertEqual(registry.records[0].status, ContinuityStatus.VERIFIED)

    def test_wrong_root_signer_rejected(self):
        t = sign_identity_transition(kind=TransitionKind.KEY_ROTATION,
            identity_id="identity-X", sequence=1, previous_transition_sha256="0"*64,
            authority_id="authority-A", root_epoch=1, root_key_id="root-A",
            predecessor=self.old_credential, predecessor_private_key=self.old,
            successor=self.new_credential, successor_private_key=self.new,
            authority_private_key=self.root2)
        self.assertEqual(verify_identity_transition(t, authority_history=self.history,
            predecessor=self.old_credential, successor=self.new_credential).status,
            ContinuityStatus.INVALID_AUTHORITY_SIGNATURE)

    def test_predecessor_signature_tampering_rejected(self):
        t = replace(self.signed(), predecessor_signature_hex="0"*128)
        self.assertEqual(verify_identity_transition(t, authority_history=self.history,
            predecessor=self.old_credential, successor=self.new_credential).status,
            ContinuityStatus.INVALID_PREDECESSOR_SIGNATURE)

    def test_successor_confirmation_tampering_rejected(self):
        t = replace(self.signed(), successor_confirmation_hex="0"*128)
        self.assertEqual(verify_identity_transition(t, authority_history=self.history,
            predecessor=self.old_credential, successor=self.new_credential).status,
            ContinuityStatus.INVALID_SUCCESSOR_CONFIRMATION)

    def test_root_epoch_and_key_are_bound(self):
        t = replace(self.signed(), root_epoch=9)
        self.assertEqual(verify_identity_transition(t, authority_history=self.history,
            predecessor=self.old_credential, successor=self.new_credential).status,
            ContinuityStatus.UNKNOWN_ROOT_EPOCH)

    def test_key_rotation_cannot_change_peer_id(self):
        other = Ed25519Credential("peer-B", "key-2", public_key_hex(self.new), 2, "authority-A")
        with self.assertRaises(ValueError):
            sign_identity_transition(kind=TransitionKind.KEY_ROTATION,
                identity_id="identity-X", sequence=1, previous_transition_sha256="0"*64,
                authority_id="authority-A", root_epoch=1, root_key_id="root-A",
                predecessor=self.old_credential, predecessor_private_key=self.old,
                successor=other, successor_private_key=self.new, authority_private_key=self.root)

    def test_information_lineage_is_separate_from_key_continuity(self):
        t = self.signed(kind=TransitionKind.INFORMATION_TRANSFORMATION,
            information_predecessor_sha256="1"*64,
            information_successor_sha256="2"*64,
            transformation_claim="canonical re-encoding")
        result = verify_identity_transition(t, authority_history=self.history,
            predecessor=self.old_credential, successor=self.new_credential)
        self.assertTrue(result.cryptographic_continuity)
        self.assertTrue(result.identity_continuity)
        self.assertTrue(result.information_lineage)

    def test_information_transformation_without_digests_is_not_verified(self):
        t = self.signed(kind=TransitionKind.INFORMATION_TRANSFORMATION,
            transformation_claim="changed")
        result = verify_identity_transition(t, authority_history=self.history,
            predecessor=self.old_credential, successor=self.new_credential)
        self.assertEqual(result.status, ContinuityStatus.INFORMATION_LINEAGE_UNVERIFIED)

    def test_registry_rejects_sequence_gap(self):
        t = self.signed(sequence=2)
        with self.assertRaises(ValueError):
            append_identity_transition(ContinuityRegistry(), t,
                authority_history=self.history, predecessor=self.old_credential,
                successor=self.new_credential)

    def test_registry_rejects_previous_digest_mismatch(self):
        t = self.signed(previous_transition_sha256="f"*64)
        with self.assertRaises(ValueError):
            append_identity_transition(ContinuityRegistry(), t,
                authority_history=self.history, predecessor=self.old_credential,
                successor=self.new_credential)

    def test_registry_does_not_accept_forged_verification_object(self):
        from uiet.identity_continuity import TransitionVerification
        t = replace(self.signed(), authority_signature_hex="0"*128)
        with self.assertRaises(TypeError):
            append_identity_transition(ContinuityRegistry(), t,
                verification=TransitionVerification(ContinuityStatus.VERIFIED))

    def test_authority_succession_requires_both_authorities(self):
        next_root = generate_private_key()
        next_recovery = generate_private_key()
        next_history = TrustRootHistory(TrustRootPolicy(
            "authority-B", 1, (("root-B", public_key_hex(next_root)),), 1,
            (("recovery-B", public_key_hex(next_recovery)),), 1))
        next_peer = generate_private_key()
        next_credential = Ed25519Credential(
            "peer-B", "key-B", public_key_hex(next_peer), 1, "authority-B")
        t = sign_identity_transition(
            kind=TransitionKind.AUTHORITY_SUCCESSION, identity_id="identity-X",
            sequence=1, previous_transition_sha256="0"*64,
            authority_id="authority-A", root_epoch=1, root_key_id="root-A",
            predecessor=self.old_credential, predecessor_private_key=self.old,
            successor=next_credential, successor_private_key=next_peer,
            authority_private_key=self.root, successor_authority_id="authority-B",
            successor_root_epoch=1, successor_root_key_id="root-B",
            successor_authority_private_key=next_root)
        result = verify_identity_transition(t, authority_history=self.history,
            predecessor=self.old_credential, successor=next_credential,
            successor_authority_history=next_history)
        self.assertEqual(result.status, ContinuityStatus.VERIFIED)
        self.assertTrue(result.cryptographic_continuity)
        self.assertTrue(result.identity_continuity)

    def test_private_key_must_match_credential(self):
        with self.assertRaises(ValueError):
            sign_identity_transition(kind=TransitionKind.KEY_ROTATION,
                identity_id="identity-X", sequence=1, previous_transition_sha256="0"*64,
                authority_id="authority-A", root_epoch=1, root_key_id="root-A",
                predecessor=self.old_credential, predecessor_private_key=self.new,
                successor=self.new_credential, successor_private_key=self.new,
                authority_private_key=self.root)


if __name__ == "__main__":
    unittest.main()
