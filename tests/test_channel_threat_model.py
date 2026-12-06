import unittest
from uiet.channel_threat_model import ChannelKind, InformationChannel, RemovalClaim, ThreatModel, ThreatStatus, TrustBoundary, audit_threat_model

def channel(cid="state", **overrides):
    v=dict(channel_id=cid,kind=ChannelKind.PROCESS_STATE,boundary=TrustBoundary.SUT,
      description="Process memory and execution state.",can_carry_assignment_information=False,
      persistence_or_transformation="Volatile process state may persist during execution.",
      dependencies=(),inventory_evidence="review:inventory-01")
    v.update(overrides)
    return InformationChannel(**v)

class ChannelThreatModelTests(unittest.TestCase):
    def model(self, channels=None, **overrides):
        v=dict(boundary_description="SUT, evaluator, host, operator, network and environment.",
          channels=(channel(),),prior_readout_eligible=True,independent_review_complete=True,
          unknown_channel_risk_acknowledged=True)
        if channels is not None: v["channels"]=channels
        v.update(overrides)
        return ThreatModel(**v)
    def test_eight_candidate_categories_are_representable(self):
        self.assertEqual(len({ChannelKind.BINARY_TRANSFORMATION,ChannelKind.PROCESS_STATE,ChannelKind.TIMING_SEQUENCE,ChannelKind.ENVIRONMENTAL_INTERACTION,ChannelKind.CAUSAL_RELATIONSHIP,ChannelKind.DISTRIBUTED_FRAGMENT,ChannelKind.IDENTITY_CORRESPONDENCE,ChannelKind.UNKNOWN}),8)
    def test_unknown_and_other_require_classification(self):
        for kind in (ChannelKind.UNKNOWN,ChannelKind.OTHER):
            self.assertEqual(audit_threat_model(self.model((channel(kind=kind),))).status,ThreatStatus.INCOMPLETE)
    def test_missing_inventory_evidence_blocks(self):
        self.assertEqual(audit_threat_model(self.model((channel(inventory_evidence=None),))).status,ThreatStatus.BLOCKED)
    def test_claimed_removal_without_evidence_blocks(self):
        r=audit_threat_model(self.model((channel(removal_claim=RemovalClaim.CLAIMED_REMOVED),)))
        self.assertTrue(any("without verification evidence" in x for x in r.blockers))
    def test_claimed_removal_with_evidence_still_not_verified(self):
        r=audit_threat_model(self.model((channel(removal_claim=RemovalClaim.CLAIMED_REMOVED,removal_evidence="claim:1"),)))
        self.assertEqual(r.claimed_removed_count,1); self.assertEqual(r.status,ThreatStatus.BLOCKED)
    def test_verified_removal_requires_evidence(self):
        r=audit_threat_model(self.model((channel(removal_claim=RemovalClaim.VERIFIED_REMOVED),)))
        self.assertTrue(any("without evidence" in x for x in r.blockers))
    def test_verified_removal_is_not_certified_by_validator(self):
        r=audit_threat_model(self.model((channel(removal_claim=RemovalClaim.VERIFIED_REMOVED,removal_evidence="review:1"),)))
        self.assertEqual(r.verified_removed_count,1)
        self.assertTrue(any("cannot verify it" in x for x in r.warnings))
    def test_duplicate_ids_block(self):
        r=audit_threat_model(self.model((channel("same"),channel("same"))))
        self.assertTrue(any("Duplicate channel" in x for x in r.blockers))
    def test_missing_boundary_blocks(self):
        r=audit_threat_model(self.model(boundary_description=" "))
        self.assertTrue(any("trust-boundary scope" in x for x in r.blockers))
    def test_assignment_channel_requires_test_and_evidence(self):
        r=audit_threat_model(self.model((channel(can_carry_assignment_information=True),)))
        self.assertTrue(any("not been independently tested" in x for x in r.blockers))
        self.assertTrue(any("lacks independence evidence" in x for x in r.blockers))
    def test_assignment_channel_with_evidence_still_requires_review(self):
        c=channel(can_carry_assignment_information=True,independence_tested=True,independence_evidence="audit:1")
        self.assertEqual(audit_threat_model(self.model((c,))).status,ThreatStatus.REVIEW_REQUIRED)
    def test_undeclared_dependency_blocks(self):
        r=audit_threat_model(self.model((channel(dependencies=("missing",)),)))
        self.assertEqual(r.unresolved_dependency_count,1)
    def test_empty_inventory_not_ready(self):
        self.assertEqual(audit_threat_model(self.model(())).status,ThreatStatus.NOT_READY)
    def test_prior_readout_gate_required(self):
        r=audit_threat_model(self.model(prior_readout_eligible=False))
        self.assertTrue(any("STEP-028" in x for x in r.blockers))
    def test_unknown_residual_risk_never_cleared(self):
        r=audit_threat_model(self.model())
        self.assertTrue(r.unknown_channel_risk)
        self.assertTrue(any("finite declaration cannot prove" in x for x in r.warnings))
    def test_unacknowledged_unknown_risk_still_requires_review(self):
        r=audit_threat_model(self.model(unknown_channel_risk_acknowledged=False))
        self.assertEqual(r.status,ThreatStatus.REVIEW_REQUIRED)
    def test_missing_description_and_mechanism_block(self):
        r=audit_threat_model(self.model((channel(description=" ",persistence_or_transformation=" "),)))
        self.assertEqual(len(r.blockers),2)

if __name__ == "__main__":
    unittest.main()
