import unittest
from dataclasses import replace
from uiet.multi_peer_evidence import *
from uiet.revocation_gossip import PeerHistoryEnvelope, RevocationHistory
from uiet.witness_lifecycle import HMACKey, RevocationStatement, revocation_digest, sign_revocation

class MultiPeerEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.signers = {n: HMACKey(n, (n+"-secret-material-long-enough-for-test").encode()) for n in ("g1","g2","g3")}
    def history(self, branch="left"):
        first = sign_revocation(RevocationStatement("uiet.revocation.v1","authority",1,None,("genesis",),(),()), tuple(self.signers.values()))
        second = sign_revocation(RevocationStatement("uiet.revocation.v1","authority",2,revocation_digest(first),(branch,),(),()), tuple(self.signers.values()))
        return RevocationHistory("authority",(first,second))
    def add(self, registry, peer, history, **kwargs):
        return append_observation(registry, PeerObservation(peer,PeerHistoryEnvelope(peer,history),**kwargs),trusted_signers=self.signers,quorum=2)
    def test_shared_branch_grouping(self):
        h=self.history(); r=self.add(self.add(ObservationRegistry(),"p1",h),"p2",h)
        a=assess_multi_peer_observations(r); self.assertEqual(len(a.branch_groups),1); self.assertEqual(a.branch_groups[0].peer_ids,("p1","p2"))
    def test_valid_forks_preserved_without_winner(self):
        r=self.add(self.add(ObservationRegistry(),"p1",self.history("a")),"p2",self.history("b"))
        a=assess_multi_peer_observations(r); self.assertTrue(a.fork_detected); self.assertEqual(len(a.branch_groups),2); self.assertFalse(a.winner_selected)
    def test_invalid_history_retained(self):
        h=self.history(); bad=RevocationHistory("authority",(replace(h.statements[0],signatures=()),))
        r=self.add(ObservationRegistry(),"p1",bad); a=assess_multi_peer_observations(r)
        self.assertEqual(len(a.invalid_observation_ids),1); self.assertEqual(r.events[0].status,ObservationStatus.OBSERVED_INVALID)
    def test_nonresponse_is_unknown_not_withholding(self):
        a=assess_multi_peer_observations(self.add(ObservationRegistry(),"p1",self.history()),expected_peer_ids=("p1","p2"))
        self.assertEqual(a.unknown_peer_ids,("p2",)); self.assertFalse(a.withholding_inferred)
    def test_same_peer_conflicting_reports_visible(self):
        r=self.add(self.add(ObservationRegistry(),"p1",self.history("a")),"p1",self.history("b"))
        self.assertEqual(assess_multi_peer_observations(r).peer_assessments[0].visibility,PeerVisibility.CONFLICTING_OBSERVATIONS)
    def test_exact_duplicate_is_idempotent(self):
        h=self.history(); r=self.add(ObservationRegistry(),"p1",h); self.assertEqual(self.add(r,"p1",h),r)
    def test_tampered_event_detected(self):
        r=self.add(ObservationRegistry(),"p1",self.history()); e=replace(r.events[0],history_digest="f"*64)
        self.assertFalse(verify_observation_registry(ObservationRegistry((e,))).valid)
    def test_reordering_detected(self):
        r=self.add(self.add(ObservationRegistry(),"p1",self.history("a")),"p2",self.history("b"))
        self.assertFalse(verify_observation_registry(ObservationRegistry(tuple(reversed(r.events)))).valid)
    def test_expected_head_detects_truncation(self):
        r=self.add(ObservationRegistry(),"p1",self.history())
        self.assertFalse(verify_observation_registry(ObservationRegistry(),expected_head_sha256=r.head_sha256).valid)
    def test_domain_labels_do_not_prove_independence(self):
        r=self.add(self.add(ObservationRegistry(),"p1",self.history(),declared_admin_domain="org-a"),"p2",self.history(),declared_admin_domain="org-b")
        self.assertFalse(assess_multi_peer_observations(r).peer_independence_established)
    def test_timestamps_remain_separate_claims(self):
        r=self.add(ObservationRegistry(),"p1",self.history(),peer_declared_at="2030-01-01T00:00:00Z",locally_observed_at="2030-01-01T00:00:02Z")
        self.assertNotEqual(r.events[0].observation.peer_declared_at,r.events[0].observation.locally_observed_at)
    def test_observation_count(self):
        h=self.history(); r=self.add(self.add(self.add(ObservationRegistry(),"p1",h),"p2",h),"p3",h)
        self.assertEqual(assess_multi_peer_observations(r).branch_groups[0].observation_count,3)
    def test_bad_peer_id_and_envelope_mismatch_rejected(self):
        with self.assertRaises(ValueError): self.add(ObservationRegistry()," ",self.history())
        with self.assertRaises(ValueError):
            append_observation(ObservationRegistry(),PeerObservation("p1",PeerHistoryEnvelope("p2",self.history())),trusted_signers=self.signers,quorum=2)
    def test_valid_registry_and_anchor(self):
        r=self.add(self.add(ObservationRegistry(),"p1",self.history("a")),"p2",self.history("b"))
        self.assertTrue(verify_observation_registry(r,expected_head_sha256=r.head_sha256).valid)
    def test_empty_registry_valid(self):
        self.assertTrue(verify_observation_registry(ObservationRegistry()).valid)

if __name__ == "__main__": unittest.main()
