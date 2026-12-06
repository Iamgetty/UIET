import unittest
from dataclasses import replace
from uiet.peer_authentication import *
from uiet.revocation_gossip import PeerHistoryEnvelope, RevocationHistory
from uiet.witness_lifecycle import HMACKey

class PeerAuthenticationTests(unittest.TestCase):
    def setUp(self):
        self.key=HMACKey("peer-key",(b"x"*40))
        self.credential=PeerCredential("peer-a","peer-key","declared-org-a")
        self.envelope=PeerHistoryEnvelope("peer-a",RevocationHistory("authority",()))
        self.binding="a"*64
        self.challenge=create_peer_challenge(requester_id="client",responder_id="peer-a",nonce=b"n"*32,channel_binding_sha256=self.binding)
        self.attestation=create_peer_attestation(credential=self.credential,key=self.key,challenge=self.challenge,envelope=self.envelope)
    def verify(self, **kwargs):
        args=dict(attestation=self.attestation,credential=self.credential,trusted_keys={"peer-key":self.key},challenge=self.challenge,envelope=self.envelope,current_channel_binding_sha256=self.binding)
        args.update(kwargs)
        return verify_peer_attestation(**args)
    def test_valid_challenge_bound_attestation(self):
        r=self.verify(); self.assertEqual(r.status,AttestationStatus.VERIFIED); self.assertTrue(r.peer_key_possession_verified)
    def test_replay_is_rejected_after_challenge_consumed(self):
        first=self.verify(); second=self.verify(replay_guard=first.replay_guard)
        self.assertEqual(second.status,AttestationStatus.REPLAY_DETECTED)
    def test_wrong_transport_channel_binding_rejected(self):
        self.assertEqual(self.verify(current_channel_binding_sha256="b"*64).status,AttestationStatus.CHANNEL_BINDING_MISMATCH)
    def test_attestation_channel_binding_tamper_rejected(self):
        a=replace(self.attestation,channel_binding_sha256="c"*64)
        self.assertEqual(self.verify(attestation=a).status,AttestationStatus.CHANNEL_BINDING_MISMATCH)
    def test_wrong_responder_rejected(self):
        c=create_peer_challenge(requester_id="client",responder_id="peer-b",nonce=b"m"*32,channel_binding_sha256=self.binding)
        self.assertEqual(self.verify(challenge=c).status,AttestationStatus.WRONG_RESPONDER)
    def test_challenge_nonce_mismatch_rejected(self):
        c=create_peer_challenge(requester_id="client",responder_id="peer-a",nonce=b"z"*32,channel_binding_sha256=self.binding)
        self.assertEqual(self.verify(challenge=c).status,AttestationStatus.CHALLENGE_MISMATCH)
    def test_wrong_requester_rejected(self):
        c=create_peer_challenge(requester_id="other-client",responder_id="peer-a",nonce=b"n"*32,channel_binding_sha256=self.binding)
        self.assertEqual(self.verify(challenge=c).status,AttestationStatus.CHALLENGE_MISMATCH)
    def test_history_change_rejected(self):
        e=PeerHistoryEnvelope("peer-a",RevocationHistory("different-authority",()))
        self.assertEqual(self.verify(envelope=e).status,AttestationStatus.HISTORY_MISMATCH)
    def test_signature_tamper_rejected(self):
        a=replace(self.attestation,signature_hex="0"*64)
        self.assertEqual(self.verify(attestation=a).status,AttestationStatus.INVALID_SIGNATURE)
    def test_unknown_key_rejected(self):
        c=PeerCredential("peer-a","unknown")
        self.assertEqual(self.verify(credential=c).status,AttestationStatus.INVALID_CREDENTIAL)
    def test_peer_identity_and_envelope_binding_required(self):
        with self.assertRaises(ValueError):
            create_peer_attestation(credential=self.credential,key=self.key,challenge=self.challenge,envelope=PeerHistoryEnvelope("peer-b",self.envelope.history))
    def test_nonce_minimum_enforced(self):
        with self.assertRaises(ValueError):
            create_peer_challenge(requester_id="c",responder_id="p",nonce=b"short",channel_binding_sha256=self.binding)
    def test_channel_binding_digest_format_enforced(self):
        with self.assertRaises(ValueError):
            create_peer_challenge(requester_id="c",responder_id="p",nonce=b"n"*32,channel_binding_sha256="not-a-digest")
    def test_no_real_world_identity_or_independence_claim(self):
        r=self.verify()
        self.assertFalse(r.real_world_identity_verified)
        self.assertFalse(r.organizational_independence_verified)
        self.assertFalse(r.transport_security_verified)
    def test_same_key_cannot_attest_for_different_credential_key_id(self):
        with self.assertRaises(ValueError):
            create_peer_attestation(credential=PeerCredential("peer-a","other-key"),key=self.key,challenge=self.challenge,envelope=self.envelope)

    def test_peer_id_matching_key_id_does_not_bypass_key_binding(self):
        with self.assertRaises(ValueError):
            create_peer_attestation(credential=PeerCredential("peer-key","other-key"),key=self.key,challenge=self.challenge,envelope=self.envelope)

if __name__=="__main__": unittest.main()
