import unittest
from uiet.temporal_intervention import (
    KnownMechanism, ObservedAvailability, TemporalClassification,
    TemporalSequence, TimelineEvent, TimelineEventKind, TimelineIntervention,
    assess_temporal_sequence,
)

class TemporalInterventionTests(unittest.TestCase):
    def event(self, ref, t, kind, **kw):
        return TimelineEvent(ref, t, kind, kw.pop("evidence_ref", "evidence-"+ref), **kw)
    def sequence(self, events, **kw):
        args=dict(sequence_ref="seq-1",declared_channel_refs=("cache","replica"),
                  events=tuple(events),observation_window_end_ms=1000,
                  inventory_complete_claimed=True,independent_reviewer_ref="reviewer",
                  environment_ref="test-env")
        args.update(kw); return TemporalSequence(**args)
    def obs(self, ref, t, value):
        return self.event(ref,t,TimelineEventKind.OBSERVATION,availability=value)
    def test_no_reappearance(self):
        r=assess_temporal_sequence(self.sequence([self.obs("o1",10,ObservedAvailability.UNAVAILABLE)]))
        self.assertEqual(r.classification,TemporalClassification.NO_REAPPEARANCE_OBSERVED)
    def test_reappearance_with_reintroduced_channel(self):
        events=[self.obs("o1",10,ObservedAvailability.UNAVAILABLE),
                self.event("i1",20,TimelineEventKind.CHANNEL_INTERVENTION,channel_ref="cache",
                    intervention=TimelineIntervention.REINTRODUCE,resulting_status="REINTRODUCED"),
                self.obs("o2",30,ObservedAvailability.AVAILABLE)]
        r=assess_temporal_sequence(self.sequence(events))
        self.assertEqual(r.classification,TemporalClassification.REAPPEARANCE_WITH_CHANNEL_PATH)
        self.assertEqual(r.reappearance_observation_refs,("o2",))
    def test_reappearance_with_delayed_replication(self):
        events=[self.obs("o1",10,ObservedAvailability.UNAVAILABLE),
                self.event("m1",25,TimelineEventKind.MECHANISM_ACTIVITY,mechanism=KnownMechanism.DELAYED_REPLICATION),
                self.obs("o2",40,ObservedAvailability.AVAILABLE)]
        r=assess_temporal_sequence(self.sequence(events))
        self.assertEqual(r.classification,TemporalClassification.REAPPEARANCE_WITH_KNOWN_MECHANISM)
    def test_cache_refill_is_detected(self):
        events=[self.obs("o1",1,ObservedAvailability.UNAVAILABLE),
                self.event("m1",2,TimelineEventKind.MECHANISM_ACTIVITY,mechanism=KnownMechanism.CACHE_REFILL),
                self.obs("o2",3,ObservedAvailability.AVAILABLE)]
        r=assess_temporal_sequence(self.sequence(events))
        self.assertIn(KnownMechanism.CACHE_REFILL,r.known_mechanisms_observed)
    def test_async_recovery_is_detected(self):
        events=[self.obs("o1",1,ObservedAvailability.UNAVAILABLE),
                self.event("m1",2,TimelineEventKind.MECHANISM_ACTIVITY,mechanism=KnownMechanism.ASYNCHRONOUS_RECOVERY),
                self.obs("o2",3,ObservedAvailability.AVAILABLE)]
        r=assess_temporal_sequence(self.sequence(events))
        self.assertIn(KnownMechanism.ASYNCHRONOUS_RECOVERY,r.known_mechanisms_observed)
    def test_retry_is_detected(self):
        events=[self.obs("o1",1,ObservedAvailability.UNAVAILABLE),
                self.event("m1",2,TimelineEventKind.MECHANISM_ACTIVITY,mechanism=KnownMechanism.RETRY),
                self.obs("o2",3,ObservedAvailability.AVAILABLE)]
        r=assess_temporal_sequence(self.sequence(events))
        self.assertIn(KnownMechanism.RETRY,r.known_mechanisms_observed)
    def test_unexplained_reappearance_is_not_independence(self):
        events=[self.obs("o1",1,ObservedAvailability.UNAVAILABLE),self.obs("o2",2,ObservedAvailability.AVAILABLE)]
        r=assess_temporal_sequence(self.sequence(events))
        self.assertEqual(r.classification,TemporalClassification.REAPPEARANCE_UNEXPLAINED_WITHIN_DECLARED_MODEL)
        self.assertFalse(r.independent_continuity_established)
    def test_isolation_event_is_reported_as_channel_path(self):
        events=[self.obs("o1",1,ObservedAvailability.UNAVAILABLE),
            self.event("i",2,TimelineEventKind.CHANNEL_INTERVENTION,channel_ref="cache",
                intervention=TimelineIntervention.ISOLATE,resulting_status="ISOLATED"),
            self.obs("o2",3,ObservedAvailability.AVAILABLE)]
        r=assess_temporal_sequence(self.sequence(events))
        self.assertEqual(r.classification,TemporalClassification.REAPPEARANCE_WITH_CHANNEL_PATH)
    def test_events_must_be_chronological(self):
        r=assess_temporal_sequence(self.sequence([self.obs("o1",10,ObservedAvailability.UNAVAILABLE),
                                                  self.obs("o2",5,ObservedAvailability.AVAILABLE)]))
        self.assertEqual(r.classification,TemporalClassification.INELIGIBLE)
    def test_event_must_be_inside_window(self):
        r=assess_temporal_sequence(self.sequence([self.obs("o1",1001,ObservedAvailability.UNAVAILABLE)]))
        self.assertEqual(r.classification,TemporalClassification.INELIGIBLE)
    def test_duplicate_event_refs_block(self):
        r=assess_temporal_sequence(self.sequence([self.obs("x",1,ObservedAvailability.UNAVAILABLE),
                                                  self.obs("x",2,ObservedAvailability.AVAILABLE)]))
        self.assertTrue(any("Duplicate event" in x for x in r.blockers))
    def test_intervention_requires_declared_channel(self):
        e=self.event("i",2,TimelineEventKind.CHANNEL_INTERVENTION,channel_ref="missing",
            intervention=TimelineIntervention.REMOVE,resulting_status="REMOVED")
        r=assess_temporal_sequence(self.sequence([e]))
        self.assertEqual(r.classification,TemporalClassification.INELIGIBLE)
    def test_observation_requires_result(self):
        e=self.event("o",1,TimelineEventKind.OBSERVATION)
        r=assess_temporal_sequence(self.sequence([e]))
        self.assertEqual(r.classification,TemporalClassification.INELIGIBLE)
    def test_mechanism_requires_kind(self):
        e=self.event("m",1,TimelineEventKind.MECHANISM_ACTIVITY)
        r=assess_temporal_sequence(self.sequence([e]))
        self.assertEqual(r.classification,TemporalClassification.INELIGIBLE)
    def test_missing_evidence_blocks(self):
        e=self.event("o",1,TimelineEventKind.OBSERVATION,evidence_ref="",availability=ObservedAvailability.AVAILABLE)
        r=assess_temporal_sequence(self.sequence([e]))
        self.assertEqual(r.classification,TemporalClassification.INELIGIBLE)
    def test_incomplete_inventory_warns(self):
        r=assess_temporal_sequence(self.sequence([self.obs("o1",1,ObservedAvailability.UNAVAILABLE),
            self.obs("o2",2,ObservedAvailability.AVAILABLE)],inventory_complete_claimed=False))
        self.assertTrue(any("incomplete" in x for x in r.warnings))
    def test_abstention_does_not_count_as_available(self):
        r=assess_temporal_sequence(self.sequence([self.obs("o1",1,ObservedAvailability.UNAVAILABLE),
            self.obs("o2",2,ObservedAvailability.ABSTAIN)]))
        self.assertEqual(r.classification,TemporalClassification.NO_REAPPEARANCE_OBSERVED)
    def test_intervention_fields_are_validated(self):
        e=self.event("i",2,TimelineEventKind.CHANNEL_INTERVENTION,channel_ref="cache")
        r=assess_temporal_sequence(self.sequence([e]))
        self.assertEqual(r.classification,TemporalClassification.INELIGIBLE)
    def test_mechanism_after_observation_does_not_explain_it(self):
        events=[self.obs("o1",1,ObservedAvailability.UNAVAILABLE),self.obs("o2",2,ObservedAvailability.AVAILABLE),
            self.event("m",3,TimelineEventKind.MECHANISM_ACTIVITY,mechanism=KnownMechanism.RETRY)]
        r=assess_temporal_sequence(self.sequence(events))
        self.assertEqual(r.classification,TemporalClassification.REAPPEARANCE_UNEXPLAINED_WITHIN_DECLARED_MODEL)
    def test_observation_window_duration_reported(self):
        r=assess_temporal_sequence(self.sequence([self.obs("o1",1,ObservedAvailability.UNAVAILABLE)]))
        self.assertEqual(r.elapsed_window_ms,1000)
    def test_multiple_reappearances_are_listed(self):
        events=[self.obs("a",1,ObservedAvailability.UNAVAILABLE),self.obs("b",2,ObservedAvailability.AVAILABLE),
                self.obs("c",3,ObservedAvailability.UNAVAILABLE),self.obs("d",4,ObservedAvailability.AVAILABLE)]
        r=assess_temporal_sequence(self.sequence(events))
        self.assertEqual(r.reappearance_observation_refs,("b","d"))
    def test_negative_window_blocks(self):
        r=assess_temporal_sequence(self.sequence([],observation_window_end_ms=-1))
        self.assertEqual(r.classification,TemporalClassification.INELIGIBLE)
    def test_empty_sequence_ref_blocks(self):
        r=assess_temporal_sequence(self.sequence([self.obs("o",1,ObservedAvailability.AVAILABLE)],sequence_ref=""))
        self.assertEqual(r.classification,TemporalClassification.INELIGIBLE)
    def test_missing_reviewer_blocks(self):
        r=assess_temporal_sequence(self.sequence([self.obs("o",1,ObservedAvailability.AVAILABLE)],independent_reviewer_ref=""))
        self.assertEqual(r.classification,TemporalClassification.INELIGIBLE)
    def test_isolated_channel_is_not_claimed_destroyed(self):
        events=[self.obs("o1",1,ObservedAvailability.UNAVAILABLE),
            self.event("i",2,TimelineEventKind.CHANNEL_INTERVENTION,channel_ref="cache",
                intervention=TimelineIntervention.ISOLATE,resulting_status="ISOLATED"),
            self.obs("o2",3,ObservedAvailability.AVAILABLE)]
        r=assess_temporal_sequence(self.sequence(events))
        self.assertFalse(r.independent_continuity_established)
        self.assertIn("cache:ISOLATE",r.candidate_channel_paths)

if __name__ == "__main__": unittest.main()
