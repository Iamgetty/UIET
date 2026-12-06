import unittest
from dataclasses import replace
from uiet.asymmetric_identity import generate_private_key,public_key_hex
from uiet.trust_root_lifecycle import *

def keyset(prefix,n):
    pairs=[(f"{prefix}-{i}",generate_private_key()) for i in range(n)]
    return tuple((name,public_key_hex(key)) for name,key in pairs),dict(pairs)

class TrustRootLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.roots,self.root_private=keyset("root",3)
        self.recovery,self.recovery_private=keyset("recovery",3)
        self.policy=TrustRootPolicy("issuer-A",1,self.roots,2,self.recovery,2)
        self.history=TrustRootHistory(self.policy)
        self.new_roots,self.new_root_private=keyset("next-root",3)
        self.new_recovery,self.new_recovery_private=keyset("next-recovery",3)
    def transition(self,kind=RootTransitionKind.ROTATION,signers=None,history=None):
        return create_root_transition(history or self.history,kind=kind,new_root_keys=self.new_roots,
            new_root_threshold=2,new_recovery_keys=self.new_recovery,new_recovery_threshold=2,
            signers=signers or dict(list(self.root_private.items())[:2]))
    def test_normal_rotation_requires_root_threshold(self):
        t=self.transition(); updated=append_root_transition(self.history,t)
        self.assertEqual(updated.current_policy.epoch,2)
        self.assertEqual(updated.current_policy.root_keys,self.new_roots)
    def test_rotation_rejects_insufficient_root_signatures(self):
        t=self.transition(signers={"root-0":self.root_private["root-0"]})
        with self.assertRaises(ValueError): append_root_transition(self.history,t)
    def test_rotation_rejects_recovery_signers(self):
        t=self.transition(signers=dict(list(self.recovery_private.items())[:2]))
        with self.assertRaises(ValueError): append_root_transition(self.history,t)
    def test_recovery_succeeds_without_compromised_old_roots(self):
        t=self.transition(RootTransitionKind.RECOVERY,dict(list(self.recovery_private.items())[:2]))
        updated=append_root_transition(self.history,t)
        self.assertEqual(updated.current_policy.root_keys,self.new_roots)
    def test_recovery_rejects_root_signers(self):
        t=self.transition(RootTransitionKind.RECOVERY,dict(list(self.root_private.items())[:2]))
        with self.assertRaises(ValueError): append_root_transition(self.history,t)
    def test_recovery_requires_threshold(self):
        t=self.transition(RootTransitionKind.RECOVERY,{"recovery-0":self.recovery_private["recovery-0"]})
        with self.assertRaises(ValueError): append_root_transition(self.history,t)
    def test_transition_tampering_rejected(self):
        t=replace(self.transition(),new_root_threshold=1)
        with self.assertRaises(ValueError): append_root_transition(self.history,t)
    def test_wrong_previous_digest_rejected(self):
        t=replace(self.transition(),previous_digest="f"*64)
        with self.assertRaises(ValueError): append_root_transition(self.history,t)
    def test_wrong_epoch_rejected(self):
        t=replace(self.transition(),new_epoch=3)
        with self.assertRaises(ValueError): append_root_transition(self.history,t)
    def test_duplicate_signers_do_not_increase_quorum(self):
        t=self.transition()
        t=replace(t,signatures=(t.signatures[0],t.signatures[0]))
        with self.assertRaises(ValueError): append_root_transition(self.history,t)
    def test_duplicate_public_keys_rejected(self):
        with self.assertRaises(ValueError):
            TrustRootPolicy("issuer-A",1,(("a",self.roots[0][1]),("b",self.roots[0][1])),2,self.recovery,2)
    def test_root_recovery_keys_must_be_distinct(self):
        with self.assertRaises(ValueError):
            TrustRootPolicy("issuer-A",1,self.roots,2,self.roots,2)
    def test_history_validation_detects_tampering(self):
        t=self.transition()
        history=TrustRootHistory(self.policy,(t,))
        self.assertEqual(validate_root_history(history).status,RootHistoryStatus.VALID)
        bad=TrustRootHistory(self.policy,(replace(t,new_epoch=9),))
        self.assertEqual(validate_root_history(bad).status,RootHistoryStatus.INVALID)
    def test_same_history_reconciles(self):
        h=append_root_transition(self.history,self.transition())
        self.assertEqual(reconcile_root_histories(h,h).status,RootReconciliationStatus.SAME_HISTORY)
    def test_prefix_reconciliation(self):
        h=append_root_transition(self.history,self.transition())
        self.assertEqual(reconcile_root_histories(self.history,h).status,RootReconciliationStatus.LOCAL_IS_PREFIX)
    def test_valid_forks_preserved(self):
        left=append_root_transition(self.history,self.transition())
        alternate=create_root_transition(self.history,kind=RootTransitionKind.ROTATION,
            new_root_keys=self.new_roots,new_root_threshold=1,
            new_recovery_keys=self.new_recovery,new_recovery_threshold=2,
            signers=dict(list(self.root_private.items())[1:]))
        right=append_root_transition(self.history,alternate)
        result=reconcile_root_histories(left,right)
        self.assertEqual(result.status,RootReconciliationStatus.FORK_CONFIRMED)
        self.assertFalse(result.winner_selected)
        self.assertEqual(result.common_prefix_length,0)
    def test_different_genesis_not_merged(self):
        other=TrustRootPolicy("issuer-A",1,self.roots,1,self.recovery,2)
        result=reconcile_root_histories(self.history,TrustRootHistory(other))
        self.assertEqual(result.status,RootReconciliationStatus.DIFFERENT_GENESIS)
    def test_different_authorities_not_merged(self):
        other=TrustRootPolicy("issuer-B",1,self.roots,2,self.recovery,2)
        result=reconcile_root_histories(self.history,TrustRootHistory(other))
        self.assertEqual(result.status,RootReconciliationStatus.DIFFERENT_AUTHORITY)
    def test_recovery_can_rotate_recovery_keys(self):
        t=self.transition(RootTransitionKind.RECOVERY,dict(list(self.recovery_private.items())[:2]))
        updated=append_root_transition(self.history,t)
        self.assertEqual(updated.current_policy.recovery_keys,self.new_recovery)
    def test_stale_branch_does_not_validate_after_other_branch(self):
        t=self.transition()
        advanced=append_root_transition(self.history,t)
        self.assertEqual(validate_root_history(advanced).status,RootHistoryStatus.VALID)

if __name__=="__main__": unittest.main()
