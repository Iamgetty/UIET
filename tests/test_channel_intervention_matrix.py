import unittest
from uiet.channel_intervention_matrix import (
    AuditClassification, ChannelAudit, ChannelFamily, ChannelIntervention,
    ChannelRecord, ChannelStatus, InterventionKind, assess_channel_audit,
)

class ChannelInterventionMatrixTests(unittest.TestCase):
    def record(self, ref="process-heap", family=ChannelFamily.PROCESS_MEMORY,
               status=ChannelStatus.PRESENT, dependencies=()):
        return ChannelRecord(ref, family, "runtime heap", status, "test host",
                             f"inventory-{ref}", tuple(dependencies))
    def audit(self, channels=None, interventions=(), **kwargs):
        values = dict(audit_ref="audit-1",
            channels=tuple(channels if channels is not None else [self.record()]),
            interventions=tuple(interventions), inventory_complete_claimed=True,
            independent_reviewer_ref="reviewer-1", test_environment_ref="isolated-lab-1")
        values.update(kwargs)
        return ChannelAudit(**values)
    def event(self, ref, channel, kind, before, after, evidence="evidence-1"):
        return ChannelIntervention(ref, channel, kind, before, after, evidence, "observed effect")
    def test_present_channel_reported(self):
        r=assess_channel_audit(self.audit()); self.assertEqual(r.channel_count,1)
        self.assertEqual(r.classification,AuditClassification.REVIEW_REQUIRED)
        self.assertFalse(r.exhaustive_absence_established)
    def test_removed_requires_verification_event(self):
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.REMOVED)]))
        self.assertEqual(r.classification,AuditClassification.INELIGIBLE)
    def test_verified_removal_is_not_exhaustive(self):
        e=self.event("i","process-heap",InterventionKind.VERIFY_ABSENCE,ChannelStatus.PRESENT,ChannelStatus.REMOVED)
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.REMOVED)],[e]))
        self.assertEqual(r.removed_channels,("process-heap",)); self.assertFalse(r.exhaustive_absence_established)
    def test_isolation_not_removal(self):
        e=self.event("i","process-heap",InterventionKind.ISOLATE,ChannelStatus.PRESENT,ChannelStatus.ISOLATED)
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.ISOLATED)],[e]))
        self.assertEqual(r.isolated_channels,("process-heap",)); self.assertEqual(r.removed_channels,())
    def test_isolation_requires_event(self):
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.ISOLATED)]))
        self.assertEqual(r.classification,AuditClassification.INELIGIBLE)
    def test_reintroduction_requires_event(self):
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.REINTRODUCED)]))
        self.assertEqual(r.classification,AuditClassification.INELIGIBLE)
    def test_reintroduced_recorded(self):
        e=self.event("i","process-heap",InterventionKind.REINTRODUCE,ChannelStatus.REMOVED,ChannelStatus.REINTRODUCED)
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.REINTRODUCED)],[e]))
        self.assertEqual(r.reintroduced_channels,("process-heap",))
    def test_unknown_blocks_boundary_eligibility(self):
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.UNKNOWN)]))
        self.assertEqual(r.classification,AuditClassification.DECLARED_INVENTORY_INCOMPLETE)
    def test_dynamic_family_is_unknown(self):
        r=assess_channel_audit(self.audit([self.record(family=ChannelFamily.DYNAMIC_UNCLASSIFIED)]))
        self.assertEqual(r.unknown_channels,("process-heap",))
    def test_untested_blocks_eligibility(self):
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.NOT_TESTED)]))
        self.assertEqual(r.untested_channels,("process-heap",))
    def test_inventory_not_claimed_complete(self):
        r=assess_channel_audit(self.audit(inventory_complete_claimed=False))
        self.assertEqual(r.classification,AuditClassification.DECLARED_INVENTORY_INCOMPLETE)
    def test_missing_families_reported(self):
        r=assess_channel_audit(self.audit()); self.assertIn(ChannelFamily.NETWORK,r.missing_families)
    def test_undeclared_dependency_blocks(self):
        r=assess_channel_audit(self.audit([self.record(dependencies=("remote-cache",))]))
        self.assertEqual(r.unresolved_dependencies,("process-heap->remote-cache",))
        self.assertEqual(r.classification,AuditClassification.INELIGIBLE)
    def test_declared_dependency_resolves(self):
        r=assess_channel_audit(self.audit([self.record(dependencies=("cache",)),self.record("cache",ChannelFamily.APPLICATION_STATE)]))
        self.assertEqual(r.unresolved_dependencies,())
    def test_cycle_reported(self):
        r=assess_channel_audit(self.audit([self.record("a",dependencies=("b",)),self.record("b",ChannelFamily.APPLICATION_STATE,dependencies=("a",))]))
        self.assertEqual(len(r.dependency_cycles),1); self.assertEqual(r.classification,AuditClassification.REVIEW_REQUIRED)
    def test_duplicate_channels_block(self):
        r=assess_channel_audit(self.audit([self.record(),self.record()]))
        self.assertTrue(any("Duplicate channel" in x for x in r.blockers))
    def test_duplicate_intervention_refs_block(self):
        e=self.event("i","process-heap",InterventionKind.OBSERVE,ChannelStatus.PRESENT,ChannelStatus.PRESENT)
        r=assess_channel_audit(self.audit(interventions=[e,e]))
        self.assertTrue(any("Duplicate intervention" in x for x in r.blockers))
    def test_missing_intervention_evidence_blocks(self):
        e=self.event("i","process-heap",InterventionKind.OBSERVE,ChannelStatus.PRESENT,ChannelStatus.PRESENT,evidence="")
        r=assess_channel_audit(self.audit(interventions=[e]))
        self.assertTrue(any("lacks evidence" in x for x in r.blockers))
    def test_missing_inventory_evidence_blocks(self):
        c=ChannelRecord("x",ChannelFamily.NETWORK,"socket",ChannelStatus.PRESENT,"host","")
        r=assess_channel_audit(self.audit([c]))
        self.assertTrue(any("lacks inventory evidence" in x for x in r.blockers))
    def test_final_status_matches_last_event(self):
        e=self.event("i","process-heap",InterventionKind.OBSERVE,ChannelStatus.PRESENT,ChannelStatus.PRESENT)
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.ISOLATED)],[e]))
        self.assertTrue(any("final status conflicts" in x for x in r.blockers))
    def test_invalid_transition_blocks(self):
        e=self.event("i","process-heap",InterventionKind.REMOVE,ChannelStatus.PRESENT,ChannelStatus.ISOLATED)
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.ISOLATED)],[e]))
        self.assertTrue(any("invalid status transition" in x for x in r.blockers))
    def test_missing_reviewer_blocks(self):
        r=assess_channel_audit(self.audit(independent_reviewer_ref=""))
        self.assertEqual(r.classification,AuditClassification.INELIGIBLE)
    def test_empty_inventory_blocks(self):
        r=assess_channel_audit(self.audit(channels=[]))
        self.assertEqual(r.classification,AuditClassification.INELIGIBLE)
    def test_not_applicable_without_observation_warns(self):
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.NOT_APPLICABLE)]))
        self.assertTrue(any("NOT_APPLICABLE" in x for x in r.warnings))
    def test_all_families_covered_but_no_universal_absence(self):
        cs=[self.record(f"c-{i}",f) for i,f in enumerate(ChannelFamily)]
        r=assess_channel_audit(self.audit(cs))
        self.assertEqual(r.missing_families,())
        self.assertEqual(r.classification,AuditClassification.DECLARED_INVENTORY_INCOMPLETE)
        self.assertIn("c-11", r.unknown_channels)
        self.assertFalse(r.exhaustive_absence_established)
    def test_observe_must_not_change_status(self):
        e=self.event("i","process-heap",InterventionKind.OBSERVE,ChannelStatus.PRESENT,ChannelStatus.REMOVED)
        r=assess_channel_audit(self.audit([self.record(status=ChannelStatus.REMOVED)],[e]))
        self.assertTrue(any("invalid status transition" in x for x in r.blockers))

if __name__ == "__main__":
    unittest.main()
