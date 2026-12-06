import unittest

from uiet.identity_graph import (
    ContinuityEvidence, EdgeStatus, EvidenceKind, GraphStatus, IdentityStage,
    assess_identity_graph,
)


class IdentityGraphTests(unittest.TestCase):
    def setUp(self):
        self.old = (IdentityStage("stage-old", "Daniel"),)
        self.new = (IdentityStage("stage-new", "Daniel"),)

    def ev(self, kind, domain="domain-A", evidence_id="e1", predecessor="stage-old", successor="stage-new"):
        return ContinuityEvidence(evidence_id, predecessor, successor, kind, domain)

    def test_two_evidence_families_and_domains_support_continuity(self):
        result = assess_identity_graph(self.old, self.new, (
            self.ev(EvidenceKind.DIRECT_CAUSAL, "physical-process"),
            self.ev(EvidenceKind.MUTUAL_RECOGNITION, "independent-observer", "e2"),
        ))
        self.assertEqual(result.status, GraphStatus.CONTINUITY_SUPPORTED_WITHIN_MODEL)
        self.assertEqual(result.supported_successors, ("stage-new",))

    def test_label_match_alone_never_supports_continuity(self):
        result = assess_identity_graph(self.old, self.new, (
            self.ev(EvidenceKind.LABEL_MATCH),
            self.ev(EvidenceKind.LABEL_MATCH, "domain-B", "e2"),
        ))
        self.assertEqual(result.status, GraphStatus.INDETERMINATE)

    def test_changed_or_missing_label_does_not_block_evidence(self):
        result = assess_identity_graph((IdentityStage("stage-old", "Daniel"),),
            (IdentityStage("stage-new", None),), (
                self.ev(EvidenceKind.DIRECT_CAUSAL, "process"),
                self.ev(EvidenceKind.SHARED_RELATION, "external-relation", "e2"),
            ))
        self.assertEqual(result.status, GraphStatus.CONTINUITY_SUPPORTED_WITHIN_MODEL)

    def test_reused_label_does_not_create_continuity(self):
        result = assess_identity_graph(self.old, (IdentityStage("stage-new", "Daniel"),), ())
        self.assertEqual(result.status, GraphStatus.INDETERMINATE)

    def test_single_domain_is_insufficient_even_with_two_evidence_families(self):
        result = assess_identity_graph(self.old, self.new, (
            self.ev(EvidenceKind.DIRECT_CAUSAL, "same-system"),
            self.ev(EvidenceKind.MUTUAL_RECOGNITION, "same-system", "e2"),
        ))
        self.assertEqual(result.edges[0].status, EdgeStatus.INSUFFICIENT_EVIDENCE)

    def test_single_evidence_family_is_insufficient_even_across_domains(self):
        result = assess_identity_graph(self.old, self.new, (
            self.ev(EvidenceKind.DIRECT_CAUSAL, "system-A"),
            self.ev(EvidenceKind.DIRECT_CAUSAL, "system-B", "e2"),
        ))
        self.assertEqual(result.status, GraphStatus.INDETERMINATE)

    def test_contradiction_marks_edge_contested(self):
        result = assess_identity_graph(self.old, self.new, (
            self.ev(EvidenceKind.DIRECT_CAUSAL, "system-A"),
            self.ev(EvidenceKind.MUTUAL_RECOGNITION, "system-B", "e2"),
            self.ev(EvidenceKind.CONTRADICTION, "reviewer", "e3"),
        ))
        self.assertEqual(result.edges[0].status, EdgeStatus.CONTESTED)
        self.assertEqual(result.status, GraphStatus.CONTESTED)

    def test_two_supported_successors_are_ambiguous_not_ranked(self):
        successors = (IdentityStage("new-A"), IdentityStage("new-B"))
        evidence = (
            self.ev(EvidenceKind.DIRECT_CAUSAL, "process-A", "a1", successor="new-A"),
            self.ev(EvidenceKind.MUTUAL_RECOGNITION, "observer-A", "a2", successor="new-A"),
            self.ev(EvidenceKind.DIRECT_CAUSAL, "process-B", "b1", successor="new-B"),
            self.ev(EvidenceKind.MUTUAL_RECOGNITION, "observer-B", "b2", successor="new-B"),
        )
        result = assess_identity_graph(self.old, successors, evidence)
        self.assertEqual(result.status, GraphStatus.AMBIGUOUS_SUCCESSORS)
        self.assertEqual(result.supported_successors, ("new-A", "new-B"))

    def test_two_supported_predecessors_to_one_successor_are_merge_ambiguous(self):
        predecessors = (IdentityStage("old-A"), IdentityStage("old-B"))
        evidence = (
            self.ev(EvidenceKind.DIRECT_CAUSAL, "process-A", "a1", predecessor="old-A"),
            self.ev(EvidenceKind.MUTUAL_RECOGNITION, "observer-A", "a2", predecessor="old-A"),
            self.ev(EvidenceKind.DIRECT_CAUSAL, "process-B", "b1", predecessor="old-B"),
            self.ev(EvidenceKind.SHARED_RELATION, "observer-B", "b2", predecessor="old-B"),
        )
        result = assess_identity_graph(predecessors, self.new, evidence)
        self.assertEqual(result.status, GraphStatus.MERGE_AMBIGUITY)
        self.assertEqual(result.supported_predecessors, ("old-A", "old-B"))

    def test_no_successor_returns_no_candidate(self):
        result = assess_identity_graph(self.old, (), ())
        self.assertEqual(result.status, GraphStatus.NO_CANDIDATE)

    def test_duplicate_evidence_id_rejected(self):
        with self.assertRaises(ValueError):
            assess_identity_graph(self.old, self.new, (
                self.ev(EvidenceKind.DIRECT_CAUSAL, "A", "same"),
                self.ev(EvidenceKind.MUTUAL_RECOGNITION, "B", "same"),
            ))

    def test_unknown_stage_reference_rejected(self):
        with self.assertRaises(ValueError):
            assess_identity_graph(self.old, self.new, (
                self.ev(EvidenceKind.DIRECT_CAUSAL, predecessor="not-in-graph"),
            ))

    def test_minimum_independence_cannot_be_lowered_to_one(self):
        with self.assertRaises(ValueError):
            assess_identity_graph(self.old, self.new, (), minimum_independence_domains=1)


if __name__ == "__main__":
    unittest.main()
