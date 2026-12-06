import unittest
from dataclasses import replace
from cryptography.hazmat.primitives import serialization
from uiet.asymmetric_identity import generate_private_key, public_key_hex
from uiet.authenticated_peer_evidence import (
    AuthenticatedEvidenceRegistry, SignedPeerObservation, peer_evidence_payload,
)
from uiet.multi_peer_evidence import PeerObservation
from uiet.revocation_gossip import PeerHistoryEnvelope, RevocationHistory
from uiet.trust_root_lifecycle import (
    RootTransitionKind, TrustRootHistory, TrustRootPolicy, append_root_transition,
    create_root_transition,
)
from uiet.trust_root_integration import *

def keyset(prefix, n):
    pairs=[(f"{prefix}-{i}",generate_private_key()) for i in range(n)]
    return tuple((name,public_key_hex(key)) for name,key in pairs),dict(pairs)

class TrustRootIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.roots,self.root_private=keyset("root",3)
        self.recovery,self.recovery_private=keyset("recovery",3)
        self.policy=TrustRootPolicy("authority-X",1,self.roots,2,self.recovery,2)
        self.history=TrustRootHistory(self.policy)
        self.peer=generate_private_key()
        self.observation=PeerObservation("peer-X",PeerHistoryEnvelope(
            "peer-X",RevocationHistory("authority-X",())))
        self.bound=issue_root_bound_credential(self.history,peer_id="peer-X",
            key_id="peer-key-1",peer_public_key_hex=public_key_hex(self.peer),
            peer_epoch=1,root_key_id="root-0",root_private_key=self.root_private["root-0"])
    def signed(self, credential=None, observation=None):
        c=credential or self.bound.issued.credential
        o=observation or self.observation
        return SignedPeerObservation(o,c.key_id,c.epoch,
            self.peer.sign(peer_evidence_payload(o,key_id=c.key_id,epoch=c.epoch)).hex())
    def rotate_root(self):
        new_roots,new_private=keyset("next-root",3)
        new_recovery,new_recovery_private=keyset("next-recovery",3)
        t=create_root_transition(self.history,kind=RootTransitionKind.ROTATION,
            new_root_keys=new_roots,new_root_threshold=2,new_recovery_keys=new_recovery,
            new_recovery_threshold=2,signers=dict(list(self.root_private.items())[:2]))
        return append_root_transition(self.history,t),new_roots,new_private,new_recovery,new_recovery_private
    def test_issue_credential_from_active_root_member(self):
        self.assertEqual(verify_root_bound_credential(self.history,self.bound).status,
            RootCredentialStatus.TRUSTED_CURRENT_ROOT)
    def test_reject_non_active_root_key(self):
        with self.assertRaises(ValueError):
            issue_root_bound_credential(self.history,peer_id="p",key_id="k",
                peer_public_key_hex=public_key_hex(self.peer),peer_epoch=1,
                root_key_id="unknown",root_private_key=self.root_private["root-0"])
    def test_reject_wrong_private_key_for_root_member(self):
        with self.assertRaises(ValueError):
            issue_root_bound_credential(self.history,peer_id="p",key_id="k",
                peer_public_key_hex=public_key_hex(self.peer),peer_epoch=1,
                root_key_id="root-0",root_private_key=self.root_private["root-1"])
    def test_credential_signature_tampering_detected(self):
        bad=replace(self.bound,issued=replace(self.bound.issued,issuer_signature_hex="0"*128))
        self.assertEqual(verify_root_bound_credential(self.history,bad).status,
            RootCredentialStatus.INVALID_CREDENTIAL_SIGNATURE)
    def test_root_epoch_and_key_metadata_are_signature_bound(self):
        bad=replace(self.bound,root_key_id="root-1")
        self.assertEqual(verify_root_bound_credential(self.history,bad).status,
            RootCredentialStatus.INVALID_CREDENTIAL_SIGNATURE)
    def test_unknown_root_epoch_rejected(self):
        bad=replace(self.bound,root_epoch=99)
        self.assertEqual(verify_root_bound_credential(self.history,bad).status,
            RootCredentialStatus.UNKNOWN_ROOT_EPOCH)
    def test_unknown_root_key_rejected(self):
        bad=replace(self.bound,root_key_id="not-in-policy")
        self.assertEqual(verify_root_bound_credential(self.history,bad).status,
            RootCredentialStatus.UNKNOWN_ROOT_KEY)
    def test_wrong_authority_rejected(self):
        changed=replace(self.bound,issued=replace(self.bound.issued,
            credential=replace(self.bound.issued.credential,issuer_id="other")))
        self.assertEqual(verify_root_bound_credential(self.history,changed).status,
            RootCredentialStatus.WRONG_AUTHORITY)
    def test_root_rotation_preserves_historical_credential_verifiability(self):
        newer,_,_,_,_=self.rotate_root()
        self.assertEqual(verify_root_bound_credential(newer,self.bound).status,
            RootCredentialStatus.TRUSTED_HISTORICAL_ROOT)
    def test_new_credential_uses_new_root_epoch(self):
        newer,new_roots,new_private,_,_=self.rotate_root()
        bound=issue_root_bound_credential(newer,peer_id="peer-Y",key_id="peer-y-key",
            peer_public_key_hex=public_key_hex(self.peer),peer_epoch=1,
            root_key_id="next-root-0",root_private_key=new_private["next-root-0"])
        check=verify_root_bound_credential(newer,bound)
        self.assertEqual(check.status,RootCredentialStatus.TRUSTED_CURRENT_ROOT)
        self.assertEqual(check.root_epoch,2)
    def test_reject_invalid_root_history(self):
        newer,_,_,_,_=self.rotate_root()
        bad=replace(newer,transitions=(replace(newer.transitions[0],new_epoch=9),))
        self.assertEqual(verify_root_bound_credential(bad,self.bound).status,
            RootCredentialStatus.INVALID_ROOT_HISTORY)
    def test_accept_peer_evidence_after_root_verification(self):
        result=append_root_verified_observation(AuthenticatedEvidenceRegistry(),
            self.signed(),history=self.history,bound_credential=self.bound)
        self.assertEqual(result.status,RootEvidenceStatus.ACCEPTED)
        self.assertTrue(result.evidence_result.signature_verified)
    def test_peer_key_and_credential_binding_required(self):
        signed=replace(self.signed(),key_id="wrong-key")
        result=append_root_verified_observation(AuthenticatedEvidenceRegistry(),signed,
            history=self.history,bound_credential=self.bound)
        self.assertEqual(result.status,RootEvidenceStatus.PEER_BINDING_MISMATCH)
    def test_peer_identity_binding_required(self):
        other=replace(self.observation,peer_id="peer-other",
            envelope=PeerHistoryEnvelope("peer-other",self.observation.envelope.history))
        result=append_root_verified_observation(AuthenticatedEvidenceRegistry(),
            self.signed(observation=other),history=self.history,bound_credential=self.bound)
        self.assertEqual(result.status,RootEvidenceStatus.PEER_BINDING_MISMATCH)
    def test_reject_revoked_peer_key(self):
        result=append_root_verified_observation(AuthenticatedEvidenceRegistry(),
            self.signed(),history=self.history,bound_credential=self.bound,
            revoked_peer_key_ids=frozenset({"peer-key-1"}))
        self.assertEqual(result.status,RootEvidenceStatus.PEER_EVIDENCE_REJECTED)
    def test_reject_conflicting_root_history(self):
        fork_roots,fork_private=keyset("fork-root",3)
        fork_recovery,fork_recovery_private=keyset("fork-recovery",3)
        fork=create_root_transition(self.history,kind=RootTransitionKind.ROTATION,
            new_root_keys=fork_roots,new_root_threshold=2,new_recovery_keys=fork_recovery,
            new_recovery_threshold=2,signers=dict(list(self.root_private.items())[:2]))
        fork_history=append_root_transition(self.history,fork)
        newer,_,_,_,_=self.rotate_root()
        result=append_root_verified_observation(AuthenticatedEvidenceRegistry(),
            self.signed(),history=newer,bound_credential=self.bound,known_histories=(fork_history,))
        self.assertEqual(result.status,RootEvidenceStatus.ROOT_HISTORY_CONFLICT)
        self.assertEqual(result.registry,AuthenticatedEvidenceRegistry())
    def test_accept_consistent_prefix_history(self):
        newer,_,_,_,_=self.rotate_root()
        result=append_root_verified_observation(AuthenticatedEvidenceRegistry(),
            self.signed(),history=newer,bound_credential=self.bound,known_histories=(self.history,))
        self.assertEqual(result.status,RootEvidenceStatus.ACCEPTED)
    def test_history_invalid_blocks_observation(self):
        newer,_,_,_,_=self.rotate_root()
        bad=replace(newer,transitions=(replace(newer.transitions[0],new_epoch=8),))
        result=append_root_verified_observation(AuthenticatedEvidenceRegistry(),
            self.signed(),history=bad,bound_credential=self.bound)
        self.assertEqual(result.status,RootEvidenceStatus.ROOT_HISTORY_INVALID)
    def test_invalid_peer_signature_rejected(self):
        signed=replace(self.signed(),signature_hex="0"*128)
        result=append_root_verified_observation(AuthenticatedEvidenceRegistry(),signed,
            history=self.history,bound_credential=self.bound)
        self.assertEqual(result.status,RootEvidenceStatus.PEER_EVIDENCE_REJECTED)
    def test_historical_root_does_not_become_current_after_rotation(self):
        newer,_,_,_,_=self.rotate_root()
        check=verify_root_bound_credential(newer,self.bound)
        self.assertNotEqual(check.status,RootCredentialStatus.TRUSTED_CURRENT_ROOT)
        self.assertEqual(check.current_root_epoch,2)
    def test_real_world_identity_and_independence_not_asserted(self):
        result=append_root_verified_observation(AuthenticatedEvidenceRegistry(),
            self.signed(),history=self.history,bound_credential=self.bound)
        self.assertFalse(result.evidence_result.real_world_identity_verified)
        self.assertFalse(result.evidence_result.peer_independence_verified)

if __name__=="__main__": unittest.main()
