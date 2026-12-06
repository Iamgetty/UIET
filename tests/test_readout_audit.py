import unittest
from uiet.readout_audit import ChannelAudit, ChannelKind, ReadoutSpecification, ReadoutStatus, audit_readout

class ReadoutAuditTests(unittest.TestCase):
    def setUp(self):
        self.spec=ReadoutSpecification(("identity_token",),("BLUE","RED","ABSTAIN"),True,"Declared candidate mechanism.",evaluator_key_separated=True,assignment_randomized_independently=True)
        self.channels=(
            ChannelAudit("memory",ChannelKind.SUT_STATE,True,False),
            ChannelAudit("network",ChannelKind.NETWORK,True,False),
            ChannelAudit("evaluator-key",ChannelKind.EVALUATOR,True,True,True,"audit:key-separation",True),
            ChannelAudit("randomizer",ChannelKind.RANDOMIZATION,True,True,True,"audit:rng"),
        )
    def test_valid_declaration_only_eligible_for_review(self):
        r=audit_readout(self.spec,self.channels)
        self.assertEqual(r.status,ReadoutStatus.ELIGIBLE_FOR_INDEPENDENT_REVIEW)
        self.assertTrue(any("physical independence" in x for x in r.warnings))
    def test_extra_query_field_blocks(self):
        s=ReadoutSpecification(("identity_token","expected_value"),self.spec.allowed_outputs,True,"x",evaluator_key_separated=True,assignment_randomized_independently=True)
        self.assertEqual(audit_readout(s,self.channels).status,ReadoutStatus.NOT_TESTABLE)
    def test_assignment_key_access_blocks(self):
        s=ReadoutSpecification(("identity_token",),self.spec.allowed_outputs,True,"x",uses_assignment_key=True,evaluator_key_separated=True,assignment_randomized_independently=True)
        self.assertTrue(audit_readout(s,self.channels).blockers)
    def test_expected_value_access_blocks(self):
        s=ReadoutSpecification(("identity_token",),self.spec.allowed_outputs,True,"x",uses_expected_value=True,evaluator_key_separated=True,assignment_randomized_independently=True)
        self.assertTrue(audit_readout(s,self.channels).blockers)
    def test_unregistered_criterion_blocks(self):
        s=ReadoutSpecification(("identity_token",),self.spec.allowed_outputs,False,"x",evaluator_key_separated=True,assignment_randomized_independently=True)
        self.assertTrue(audit_readout(s,self.channels).blockers)
    def test_missing_mechanism_blocks(self):
        s=ReadoutSpecification(("identity_token",),self.spec.allowed_outputs,True," ",evaluator_key_separated=True,assignment_randomized_independently=True)
        self.assertTrue(audit_readout(s,self.channels).blockers)
    def test_unverified_possible_channel_blocks(self):
        cs=self.channels+(ChannelAudit("ambient",ChannelKind.PHYSICAL_ENVIRONMENT,True,True),)
        self.assertEqual(audit_readout(self.spec,cs).status,ReadoutStatus.NOT_TESTABLE)
    def test_possible_channel_needs_evidence(self):
        cs=(ChannelAudit("rng",ChannelKind.RANDOMIZATION,True,True,True),)
        self.assertTrue(any("evidence reference" in x for x in audit_readout(self.spec,cs).blockers))
    def test_uninventoried_channel_blocks(self):
        cs=(ChannelAudit("cache",ChannelKind.SUT_STATE,False,False),)
        self.assertTrue(audit_readout(self.spec,cs).blockers)
    def test_external_lookup_blocks(self):
        s=ReadoutSpecification(("identity_token",),self.spec.allowed_outputs,True,"x",uses_external_lookup=True,evaluator_key_separated=True,assignment_randomized_independently=True)
        self.assertTrue(audit_readout(s,self.channels).blockers)
    def test_duplicate_channel_blocks(self):
        self.assertTrue(audit_readout(self.spec,self.channels+(self.channels[0],)).blockers)
    def test_other_channel_requires_review(self):
        cs=(ChannelAudit("misc",ChannelKind.OTHER,True,False),)
        self.assertEqual(audit_readout(self.spec,cs).status,ReadoutStatus.AUDIT_INCOMPLETE)
    def test_empty_inventory_blocks(self):
        self.assertEqual(audit_readout(self.spec,()).status,ReadoutStatus.NOT_TESTABLE)
    def test_randomization_must_be_independent(self):
        s=ReadoutSpecification(("identity_token",),self.spec.allowed_outputs,True,"x",evaluator_key_separated=True)
        self.assertTrue(audit_readout(s,self.channels).blockers)

if __name__=="__main__": unittest.main()
