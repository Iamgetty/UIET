import unittest
from dataclasses import replace

from uiet.experiment_evidence import (
    ArtifactKind, CustodyEvent, CustodyEventKind, DependencyRecord,
    EvidenceArtifact, EvidenceClassification, EvidenceRole,
    ExperimentEvidenceBundle, TrialEvidenceRecord,
    assess_experiment_evidence,
)

DIGEST = "a" * 64


def valid_bundle(**changes):
    roles = (
        (EvidenceRole.ASSIGNMENT_CONTROLLER, "controller"),
        (EvidenceRole.KEY_CUSTODIAN, "custodian"),
        (EvidenceRole.SUT_OPERATOR, "operator"),
        (EvidenceRole.EVALUATOR, "evaluator"),
        (EvidenceRole.INDEPENDENT_REVIEWER, "reviewer"),
    )
    trial = TrialEvidenceRecord(
        "trial-1", "opaque-identity-1", "query-1", "commitment-ref-1",
        "BLUE", "output-1", DIGEST, "2026-12-06T10:03:00Z",
        provenance_refs=("external-provenance-1",),
    )
    artifact = EvidenceArtifact(
        "output-1", "trial-1", ArtifactKind.RAW_OUTPUT, DIGEST, 1,
        "2026-12-06T10:00:00Z", EvidenceRole.SUT_OPERATOR,
        evidence_refs=("external-provenance-1",), declared_sealed=True,
    )
    events = (
        CustodyEvent("event-1", "output-1", 1, "operator", EvidenceRole.SUT_OPERATOR,
                     CustodyEventKind.CREATE, "2026-12-06T10:00:00Z", "clock-1"),
        CustodyEvent("event-2", "output-1", 2, "operator", EvidenceRole.SUT_OPERATOR,
                     CustodyEventKind.HASH, "2026-12-06T10:01:00Z", "clock-1",
                     predecessor_event_ref="event-1", sha256=DIGEST),
        CustodyEvent("event-3", "output-1", 3, "operator", EvidenceRole.SUT_OPERATOR,
                     CustodyEventKind.SEAL, "2026-12-06T10:02:00Z", "clock-1",
                     predecessor_event_ref="event-2"),
        CustodyEvent("event-4", "output-1", 4, "operator", EvidenceRole.SUT_OPERATOR,
                     CustodyEventKind.EXTERNAL_ANCHOR, "2026-12-06T10:03:00Z", "clock-1",
                     predecessor_event_ref="event-3", evidence_ref="anchor-1"),
    )
    bundle = ExperimentEvidenceBundle(
        "bundle-1", (trial,), (artifact,), events,
        (DependencyRecord("dep-1", "declared test environment"),),
        roles, "custodian", "2026-12-06T11:00:00Z",
        "protocol-v1", "analysis-v1", "randomization-v1", "reviewer",
        "leakage-audit-1", ("clock-1",), True, ("anchor-1",), ("external-provenance-1",),
    )
    return replace(bundle, **changes)


class ExperimentEvidenceTests(unittest.TestCase):
    def assess(self, bundle=None):
        return assess_experiment_evidence(bundle or valid_bundle())

    def test_complete_bundle_is_eligible_only_within_declared_boundary(self):
        result = self.assess()
        self.assertEqual(result.classification, EvidenceClassification.ELIGIBLE_WITHIN_DECLARED_BOUNDARY)
        self.assertFalse(result.primary_trial_authorized)
        self.assertFalse(result.scientific_truth_established)

    def test_no_primary_authorization_even_when_bundle_passes(self):
        self.assertFalse(self.assess().primary_trial_authorized)

    def test_duplicate_trial_reference_blocks(self):
        b = valid_bundle()
        result = self.assess(replace(b, trials=b.trials + b.trials))
        self.assertTrue(any("Duplicate trial reference" in x for x in result.blockers))

    def test_duplicate_identity_token_blocks(self):
        b = valid_bundle()
        second = replace(b.trials[0], trial_ref="trial-2", query_ref="query-2")
        result = self.assess(replace(b, trials=b.trials + (second,)))
        self.assertEqual(result.duplicate_identity_tokens, ("opaque-identity-1",))

    def test_duplicate_query_blocks(self):
        b = valid_bundle()
        second = replace(b.trials[0], trial_ref="trial-2", identity_token_ref="identity-2")
        result = self.assess(replace(b, trials=b.trials + (second,)))
        self.assertEqual(result.duplicate_queries, ("query-1",))

    def test_missing_output_artifact_blocks(self):
        b = valid_bundle()
        result = self.assess(replace(b, artifacts=()))
        self.assertTrue(any("no custody events" in x or "output artifact is missing" in x for x in result.blockers))

    def test_wrong_artifact_kind_blocks(self):
        b = valid_bundle()
        a = replace(b.artifacts[0], kind=ArtifactKind.OTHER)
        self.assertTrue(any("not a RAW_OUTPUT" in x for x in self.assess(replace(b, artifacts=(a,))).blockers))

    def test_invalid_digest_format_blocks(self):
        b = valid_bundle()
        a = replace(b.artifacts[0], sha256="not-a-digest")
        self.assertTrue(any("invalid SHA-256" in x for x in self.assess(replace(b, artifacts=(a,))).blockers))

    def test_trial_and_artifact_digest_mismatch_blocks(self):
        b = valid_bundle()
        t = replace(b.trials[0], output_sha256="b" * 64)
        self.assertTrue(any("differs from its artifact digest" in x for x in self.assess(replace(b, trials=(t,))).blockers))

    def test_custody_hash_mismatch_blocks(self):
        b = valid_bundle()
        events = list(b.custody_events)
        events[1] = replace(events[1], sha256="b" * 64)
        self.assertTrue(any("Custody hash does not match" in x for x in self.assess(replace(b, custody_events=tuple(events))).blockers))

    def test_missing_seal_blocks(self):
        b = valid_bundle()
        self.assertTrue(any("lacks HASH or SEAL" in x for x in self.assess(replace(b, custody_events=b.custody_events[:2])).blockers))

    def test_unsealed_artifact_blocks(self):
        b = valid_bundle()
        a = replace(b.artifacts[0], declared_sealed=False)
        self.assertTrue(any("not declared sealed" in x for x in self.assess(replace(b, artifacts=(a,))).blockers))

    def test_broken_predecessor_chain_blocks(self):
        b = valid_bundle()
        events = list(b.custody_events)
        events[2] = replace(events[2], predecessor_event_ref="missing")
        self.assertTrue(any("Broken custody predecessor" in x for x in self.assess(replace(b, custody_events=tuple(events))).blockers))

    def test_noncontiguous_sequence_blocks(self):
        b = valid_bundle()
        events = list(b.custody_events)
        events[2] = replace(events[2], sequence=9)
        self.assertTrue(any("not contiguous" in x for x in self.assess(replace(b, custody_events=tuple(events))).blockers))

    def test_key_reveal_before_output_seal_blocks(self):
        b = valid_bundle(key_reveal_at_utc="2026-12-06T10:01:30Z")
        self.assertTrue(any("at or after key reveal" in x for x in self.assess(b).blockers))

    def test_explicit_key_reveal_event_blocks(self):
        b = valid_bundle()
        event = replace(b.custody_events[-1], kind=CustodyEventKind.KEY_REVEAL)
        self.assertTrue(any("key-reveal event" in x for x in self.assess(replace(b, custody_events=b.custody_events[:-1] + (event,))).blockers))

    def test_plain_assignment_value_is_not_a_trial_field(self):
        self.assertFalse(hasattr(valid_bundle().trials[0], "assignment_value"))

    def test_role_overlap_blocks(self):
        b = valid_bundle()
        roles = b.role_assignments + ((EvidenceRole.EVALUATOR, "operator"),)
        self.assertTrue(any("role conflict" in x for x in self.assess(replace(b, role_assignments=roles)).blockers))

    def test_missing_role_assignment_blocks(self):
        b = valid_bundle()
        self.assertTrue(any("Exactly one declared actor" in x for x in self.assess(replace(b, role_assignments=b.role_assignments[:-1])).blockers))

    def test_custodian_overlap_blocks(self):
        b = valid_bundle(assignment_key_custodian_ref="operator")
        self.assertTrue(any("custodian overlaps" in x for x in self.assess(b).blockers))

    def test_unknown_clock_source_blocks(self):
        b = valid_bundle()
        events = tuple(replace(e, clock_source_ref="unknown-clock") for e in b.custody_events)
        self.assertTrue(any("undeclared clock source" in x for x in self.assess(replace(b, custody_events=events)).blockers))

    def test_timezone_free_timestamp_blocks(self):
        b = valid_bundle()
        t = replace(b.trials[0], recorded_at_utc="2026-12-06T10:03:00")
        self.assertTrue(any("lacks an explicit timezone" in x for x in self.assess(replace(b, trials=(t,))).blockers))

    def test_dependency_reference_must_resolve(self):
        b = valid_bundle()
        dep = DependencyRecord("dep-1", "broken", dependencies=("missing-dep",))
        result = self.assess(replace(b, dependencies=(dep,)))
        self.assertEqual(result.unresolved_dependencies, ("missing-dep",))

    def test_dependency_cycle_blocks(self):
        b = valid_bundle()
        deps = (DependencyRecord("a", "A", ("b",)), DependencyRecord("b", "B", ("a",)))
        result = self.assess(replace(b, dependencies=deps))
        self.assertTrue(result.dependency_cycles)
        self.assertTrue(any("cycles" in x for x in result.blockers))

    def test_incomplete_channel_inventory_blocks(self):
        b = valid_bundle(channel_inventory_complete_claimed=False)
        self.assertTrue(any("inventory is incomplete" in x for x in self.assess(b).blockers))

    def test_deviations_are_reported_not_silently_excluded(self):
        b = valid_bundle()
        t = replace(b.trials[0], deviations=("operator restart",))
        result = self.assess(replace(b, trials=(t,)))
        self.assertTrue(any("Protocol deviations recorded" in x for x in result.trial_audits[0].warnings))

    def test_abstain_remains_distinct(self):
        b = valid_bundle()
        t = replace(b.trials[0], response="ABSTAIN")
        result = self.assess(replace(b, trials=(t,)))
        self.assertTrue(any("ABSTAIN is retained" in x for x in result.trial_audits[0].warnings))

    def test_missing_external_anchor_warns_about_rewrite_risk(self):
        b = valid_bundle(external_anchor_refs=())
        result = self.assess(b)
        self.assertFalse(result.externally_anchored_claim_supported)
        self.assertTrue(any("can be rewritten or truncated" in x for x in result.warnings))

    def test_anchor_claim_is_not_authentication(self):
        result = self.assess()
        self.assertTrue(result.externally_anchored_claim_supported)
        self.assertTrue(any("authenticity and independent custody are not verified" in x for x in result.warnings))

    def test_seal_status_is_measured_before_key_reveal(self):
        b = valid_bundle(key_reveal_at_utc="2026-12-06T10:01:30Z")
        result = self.assess(b)
        self.assertFalse(result.sealed_before_key_reveal)

    def test_external_provenance_and_anchor_references_are_separate(self):
        b = valid_bundle(external_evidence_refs=("external-provenance-1",))
        result = self.assess(b)
        self.assertTrue(result.externally_anchored_claim_supported)
        self.assertFalse(result.blockers)

    def test_digest_does_not_establish_truth_or_authorship(self):
        result = self.assess()
        self.assertFalse(result.scientific_truth_established)
        self.assertTrue(any("does not authenticate authorship" in x for x in result.warnings))

    def test_empty_bundle_is_ineligible(self):
        b = ExperimentEvidenceBundle("empty", (), (), (), (), (), "", "", "", "", "", "", "", (), False)
        self.assertEqual(self.assess(b).classification, EvidenceClassification.INELIGIBLE)


if __name__ == "__main__":
    unittest.main()
