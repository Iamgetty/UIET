import unittest
from uiet.evidence_controls import (ControlKind, ControlPlan, ControlRecord, Dimension, DimensionObservation, EvidenceRecord, GateStatus, Outcome, audit_control_plan)

def evidence():
    return tuple(EvidenceRecord(f"e{i}",f"ref:{i}", "collector", f"custody:{i}", True) for i in range(10))
def observations(expected=Outcome.ESTABLISHED_WITHIN_MODEL, observed=None, offset=0):
    observed=expected if observed is None else observed
    return tuple(DimensionObservation(d,expected,observed,f"ref:{offset+i}") for i,d in enumerate(Dimension))
def controls():
    return (
      ControlRecord("positive",ControlKind.POSITIVE,observations(), "reviewer","operator","evaluator","pre:1","custody:positive"),
      ControlRecord("negative",ControlKind.NEGATIVE,observations(Outcome.ABSTAIN,offset=3), "reviewer","operator","evaluator","pre:1","custody:negative"),
      ControlRecord("leak",ControlKind.LEAKAGE,observations(offset=6), "reviewer","operator","evaluator","pre:1","custody:leak",("host","network"),("host","network"),"ref:9"),
    )
def plan(cs=None, ev=None, channels=("host","network")):
    return ControlPlan(controls() if cs is None else cs, evidence() if ev is None else ev, channels)
class EvidenceControlTests(unittest.TestCase):
    def test_complete_plan_is_only_eligible_for_review(self):
        r=audit_control_plan(plan()); self.assertEqual(r.status,GateStatus.ELIGIBLE_FOR_INDEPENDENT_REVIEW); self.assertFalse(r.primary_trial_authorized); self.assertFalse(r.physical_removal_verified)
    def test_positive_control_requires_establishment_expectations(self):
        c=controls()[0]; bad=ControlRecord(c.control_id,c.kind,observations(Outcome.ABSTAIN),c.independent_reviewer,c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref)
        self.assertEqual(audit_control_plan(plan((bad,)+controls()[1:])).status,GateStatus.INCOMPLETE)
    def test_negative_control_requires_abstention_expectations(self):
        c=controls()[1]; bad=ControlRecord(c.control_id,c.kind,observations(),c.independent_reviewer,c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref)
        self.assertEqual(audit_control_plan(plan((controls()[0],bad,controls()[2]))).status,GateStatus.INCOMPLETE)
    def test_outcome_mismatch_is_control_failure(self):
        c=controls()[0]; bad=ControlRecord(c.control_id,c.kind,observations(observed=Outcome.ABSTAIN),c.independent_reviewer,c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref)
        self.assertEqual(audit_control_plan(plan((bad,)+controls()[1:])).status,GateStatus.CONTROL_FAILURE)
    def test_missing_control_blocks(self):
        self.assertEqual(audit_control_plan(plan(controls()[:2])).status,GateStatus.BLOCKED)
    def test_missing_channel_inventory_blocks(self):
        self.assertEqual(audit_control_plan(plan(channels=())).status,GateStatus.BLOCKED)
    def test_leakage_canary_must_cover_inventory(self):
        c=controls()[2]; bad=ControlRecord(c.control_id,c.kind,c.observations,c.independent_reviewer,c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref,("host",),("host",),"ref:9")
        self.assertEqual(audit_control_plan(plan((controls()[0],controls()[1],bad))).status,GateStatus.INCOMPLETE)
    def test_undetected_canary_is_control_failure(self):
        c=controls()[2]; bad=ControlRecord(c.control_id,c.kind,c.observations,c.independent_reviewer,c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref,c.injected_channel_ids,("host",),c.leakage_monitor_evidence_ref)
        self.assertEqual(audit_control_plan(plan((controls()[0],controls()[1],bad))).status,GateStatus.CONTROL_FAILURE)
    def test_reviewer_cannot_be_operator(self):
        c=controls()[0]; bad=ControlRecord(c.control_id,c.kind,c.observations,"operator",c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref)
        self.assertEqual(audit_control_plan(plan((bad,)+controls()[1:])).status,GateStatus.INCOMPLETE)
    def test_reviewer_cannot_be_evaluator(self):
        c=controls()[0]; bad=ControlRecord(c.control_id,c.kind,c.observations,"evaluator",c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref)
        self.assertEqual(audit_control_plan(plan((bad,)+controls()[1:])).status,GateStatus.INCOMPLETE)
    def test_missing_evidence_blocks_dimension_observation(self):
        c=controls()[0]; obs=(DimensionObservation(Dimension.RECOVERABILITY,Outcome.ESTABLISHED_WITHIN_MODEL,Outcome.ESTABLISHED_WITHIN_MODEL,None),)+c.observations[1:]
        bad=ControlRecord(c.control_id,c.kind,obs,c.independent_reviewer,c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref)
        self.assertEqual(audit_control_plan(plan((bad,)+controls()[1:])).status,GateStatus.INCOMPLETE)
    def test_unregistered_evidence_is_incomplete(self):
        c=controls()[0]; obs=(DimensionObservation(Dimension.RECOVERABILITY,Outcome.ESTABLISHED_WITHIN_MODEL,Outcome.ESTABLISHED_WITHIN_MODEL,"missing"),)+c.observations[1:]
        bad=ControlRecord(c.control_id,c.kind,obs,c.independent_reviewer,c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref)
        self.assertEqual(audit_control_plan(plan((bad,)+controls()[1:])).status,GateStatus.INCOMPLETE)
    def test_unverified_evidence_is_not_eligible(self):
        ev=list(evidence()); ev[0]=EvidenceRecord("e0","ref:0","collector","custody:0",False)
        self.assertEqual(audit_control_plan(plan(ev=tuple(ev))).status,GateStatus.INCOMPLETE)
    def test_duplicate_control_ids_block(self):
        cs=controls(); duplicate=ControlRecord("positive",cs[1].kind,cs[1].observations,cs[1].independent_reviewer,cs[1].operator_identity,cs[1].evaluator_identity,cs[1].preregistration_ref,cs[1].custody_ref)
        self.assertEqual(audit_control_plan(plan((cs[0],duplicate,cs[2]))).status,GateStatus.BLOCKED)
    def test_duplicate_evidence_refs_block(self):
        ev=list(evidence()); ev[1]=EvidenceRecord("other","ref:0","collector","custody:x",True)
        self.assertEqual(audit_control_plan(plan(ev=tuple(ev))).status,GateStatus.BLOCKED)
    def test_duplicate_dimension_observation_is_incomplete(self):
        c=controls()[0]; bad=ControlRecord(c.control_id,c.kind,c.observations+(c.observations[0],),c.independent_reviewer,c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref)
        self.assertEqual(audit_control_plan(plan((bad,)+controls()[1:])).status,GateStatus.INCOMPLETE)
    def test_leakage_monitor_requires_registered_evidence(self):
        c=controls()[2]; bad=ControlRecord(c.control_id,c.kind,c.observations,c.independent_reviewer,c.operator_identity,c.evaluator_identity,c.preregistration_ref,c.custody_ref,c.injected_channel_ids,c.detected_channel_ids,"not-registered")
        self.assertEqual(audit_control_plan(plan((controls()[0],controls()[1],bad))).status,GateStatus.INCOMPLETE)
    def test_report_never_authorizes_primary_trial_or_claims_existence(self):
        r=audit_control_plan(plan()); self.assertFalse(r.primary_trial_authorized); self.assertFalse(r.storage_independent_existence_established)
if __name__ == "__main__": unittest.main()