import unittest
from dataclasses import replace
from uiet.asymmetric_identity import *
from uiet.authenticated_peer_evidence import *
from uiet.multi_peer_evidence import PeerObservation
from uiet.revocation_gossip import PeerHistoryEnvelope,RevocationHistory
from uiet.witness_lifecycle import RevocationView

class AuthenticatedPeerEvidenceTests(unittest.TestCase):
 def setUp(self):
  self.root=generate_private_key(); self.peer=generate_private_key()
  self.store=trust_root(TrustStore(()),issuer_id="root",issuer_public_key_hex=public_key_hex(self.root))
  self.issued=issue_credential(peer_id="peer-a",key_id="k1",public_key_hex_value=public_key_hex(self.peer),epoch=1,issuer_id="root",issuer_private_key=self.root)
  self.store=register_credential(self.store,self.issued)
  self.obs=PeerObservation("peer-a",PeerHistoryEnvelope("peer-a",RevocationHistory("authority",())))
 def signed(self,obs=None,key=None,key_id="k1",epoch=1):
  obs=obs or self.obs; key=key or self.peer
  return SignedPeerObservation(obs,key_id,epoch,key.sign(peer_evidence_payload(obs,key_id=key_id,epoch=epoch)).hex())
 def test_valid_signed_observation_accepted(self):
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),self.signed(),trust_store=self.store)
  self.assertEqual(r.status,AuthenticatedEvidenceStatus.ACCEPTED); self.assertTrue(r.signature_verified)
 def test_tampered_history_rejected(self):
  s=self.signed(); changed=replace(s.observation,peer_declared_at="tampered")
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),replace(s,observation=changed),trust_store=self.store)
  self.assertEqual(r.status,AuthenticatedEvidenceStatus.INVALID_SIGNATURE)
 def test_wrong_peer_binding_rejected(self):
  wrong=replace(self.obs,envelope=PeerHistoryEnvelope("peer-b",self.obs.envelope.history))
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),self.signed(wrong),trust_store=self.store)
  self.assertEqual(r.status,AuthenticatedEvidenceStatus.PEER_MISMATCH)
 def test_unknown_key_rejected(self):
  s=self.signed(key_id="unknown")
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),s,trust_store=self.store)
  self.assertEqual(r.status,AuthenticatedEvidenceStatus.UNKNOWN_OR_STALE_CREDENTIAL)
 def test_revoked_key_rejected(self):
  store=revoke_key(self.store,key_id="k1")
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),self.signed(),trust_store=store)
  self.assertEqual(r.status,AuthenticatedEvidenceStatus.REVOKED_KEY)
 def test_revocation_view_applied_only_to_known_keys(self):
  view=RevocationView("authority",1,"a"*64,frozenset({"k1","unregistered"}))
  updated=apply_revocation_view(self.store,view)
  self.assertEqual(updated.revoked_key_ids,frozenset({"k1"}))
 def test_first_key_establishes_credential_continuity(self):
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),self.signed(),trust_store=self.store)
  self.assertTrue(r.identity_continuity_verified)
 def test_same_key_continues_same_peer(self):
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),self.signed(),trust_store=self.store)
  r2=append_authenticated_observation(r.registry,self.signed(),trust_store=self.store)
  self.assertTrue(r2.identity_continuity_verified)
 def test_rotated_key_requires_transition_evidence(self):
  new=generate_private_key()
  rotated,statement=rotate_credential(self.store,old_credential=self.issued.credential,old_private_key=self.peer,new_key_id="k2",new_private_key=new,issuer_private_key=self.root)
  obs=self.obs
  s=self.signed(obs,new,"k2",2)
  first=append_authenticated_observation(AuthenticatedEvidenceRegistry(),self.signed(),trust_store=self.store)
  denied=append_authenticated_observation(first.registry,s,trust_store=rotated)
  self.assertEqual(denied.status,AuthenticatedEvidenceStatus.IDENTITY_CONFLICT)
  accepted=append_authenticated_observation(first.registry,s,trust_store=rotated,rotation_statements={("k1","k2"):statement})
  self.assertTrue(accepted.identity_continuity_verified)
  self.assertEqual(accepted.registry.identities[-1].predecessor_key_id,"k1")
 def test_forged_rotation_statement_rejected(self):
  new=generate_private_key()
  rotated,statement=rotate_credential(self.store,old_credential=self.issued.credential,old_private_key=self.peer,new_key_id="k2",new_private_key=new,issuer_private_key=self.root)
  s=self.signed(self.obs,new,"k2",2)
  forged=replace(statement,issuer_signature_hex="0"*128)
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),s,trust_store=rotated,rotation_statements={("k1","k2"):forged})
  self.assertEqual(r.status,AuthenticatedEvidenceStatus.IDENTITY_CONFLICT)
 def test_old_epoch_signature_rejected_after_rotation(self):
  new=generate_private_key()
  rotated,_=rotate_credential(self.store,old_credential=self.issued.credential,old_private_key=self.peer,new_key_id="k2",new_private_key=new,issuer_private_key=self.root)
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),self.signed(),trust_store=rotated)
  self.assertEqual(r.status,AuthenticatedEvidenceStatus.UNKNOWN_OR_STALE_CREDENTIAL)
 def test_identity_claims_bounded(self):
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),self.signed(),trust_store=self.store)
  self.assertFalse(r.real_world_identity_verified); self.assertFalse(r.peer_independence_verified)
 def test_registry_tampering_detected(self):
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),self.signed(),trust_store=self.store)
  event=replace(r.registry.events[0],payload_sha256="f"*64)
  self.assertFalse(verify_authenticated_registry(AuthenticatedEvidenceRegistry((event,),r.registry.identities))[0])
 def test_registry_integrity_valid(self):
  r=append_authenticated_observation(AuthenticatedEvidenceRegistry(),self.signed(),trust_store=self.store)
  self.assertTrue(verify_authenticated_registry(r.registry)[0])

if __name__=="__main__": unittest.main()
