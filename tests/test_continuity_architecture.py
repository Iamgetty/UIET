import unittest
from uiet.continuity_architecture import (
    ArchitectureStatus, ContinuityArchitecture, ContinuityBasis, Dependency,
    DependencyKind, StateNode, Transition, audit_architecture,
)


def states():
    return (
        StateNode("s0", 0, "identity-A", "info-A", "repr-0", "Initial encoded state"),
        StateNode("s1", 1, "identity-A", "info-A", "repr-1", "Re-encoded state"),
        StateNode("s2", 2, "identity-A", "info-A", "repr-2", "Next regenerated state"),
    )


def transitions(basis=ContinuityBasis.REPRESENTATIONAL, **kw):
    return (
        Transition("t0", "s0", "s1", basis, "Decode and re-encode", ("d0",), "evidence:t0"),
        Transition("t1", "s1", "s2", basis, "Regenerate next representation", ("d0",), "evidence:t1"),
    )


def model(**kw):
    values = dict(states=states(), transitions=transitions(),
        dependencies=(Dependency("d0", DependencyKind.KEY_OR_DECODER, "Decoder/key state", "evidence:d0"),),
        declared_identity_ref="identity-A", declared_information_ref="info-A")
    values.update(kw)
    return ContinuityArchitecture(**values)


class ContinuityArchitectureTests(unittest.TestCase):
    def test_representation_changes_are_counted(self):
        r = audit_architecture(model())
        self.assertEqual(r.representation_change_count, 2)
        self.assertEqual(r.status, ArchitectureStatus.REPRESENTATION_DEPENDENT)

    def test_representation_change_does_not_claim_independence(self):
        r = audit_architecture(model())
        self.assertFalse(r.representation_independent_claim_supported)
        self.assertFalse(r.fundamental_correspondence_established)

    def test_causal_chain_is_classified_as_process_dependent(self):
        r = audit_architecture(model(transitions=transitions(ContinuityBasis.CAUSAL)))
        self.assertEqual(r.status, ArchitectureStatus.PROCESS_DEPENDENT)

    def test_relational_basis_remains_hypothesis_only(self):
        r = audit_architecture(model(transitions=transitions(ContinuityBasis.RELATIONAL)))
        self.assertEqual(r.status, ArchitectureStatus.RELATIONAL_HYPOTHESIS_ONLY)

    def test_unspecified_basis_is_incomplete(self):
        r = audit_architecture(model(transitions=transitions(ContinuityBasis.UNSPECIFIED)))
        self.assertEqual(r.status, ArchitectureStatus.INCOMPLETE)

    def test_missing_transition_state_blocks(self):
        ts = (Transition("t", "s0", "absent", ContinuityBasis.CAUSAL, "step"),)
        self.assertEqual(audit_architecture(model(transitions=ts)).status, ArchitectureStatus.BLOCKED)

    def test_sequence_must_advance(self):
        ss = (states()[0], StateNode("later", 0, "identity-A", "info-A", "r", "not later"))
        ts = (Transition("t", "s0", "later", ContinuityBasis.CAUSAL, "step"),)
        r = audit_architecture(model(states=ss, transitions=ts))
        self.assertTrue(any("does not advance" in x for x in r.blockers))

    def test_duplicate_state_ids_block(self):
        ss = (states()[0], states()[0])
        r = audit_architecture(model(states=ss))
        self.assertTrue(any("Duplicate state" in x for x in r.blockers))

    def test_undeclared_dependency_blocks(self):
        ts = (Transition("t", "s0", "s1", ContinuityBasis.CAUSAL, "step", ("missing",)),)
        r = audit_architecture(model(transitions=ts))
        self.assertTrue(any("undeclared dependency" in x for x in r.blockers))

    def test_missing_transformation_blocks(self):
        ts = (Transition("t", "s0", "s1", ContinuityBasis.CAUSAL, " "),)
        r = audit_architecture(model(transitions=ts))
        self.assertTrue(any("no transformation account" in x for x in r.blockers))

    def test_identity_change_is_flagged(self):
        ss = (states()[0], StateNode("s1", 1, "identity-B", "info-A", "repr-1", "identity changed"))
        ts = (Transition("t", "s0", "s1", ContinuityBasis.CAUSAL, "step"),)
        r = audit_architecture(model(states=ss, transitions=ts))
        self.assertTrue(any("changes identity reference" in x for x in r.warnings))

    def test_information_change_is_flagged(self):
        ss = (states()[0], StateNode("s1", 1, "identity-A", "info-B", "repr-1", "content changed"))
        ts = (Transition("t", "s0", "s1", ContinuityBasis.CAUSAL, "step"),)
        r = audit_architecture(model(states=ss, transitions=ts))
        self.assertTrue(any("changes information reference" in x for x in r.warnings))

    def test_no_states_blocks(self):
        r = audit_architecture(model(states=(), transitions=()))
        self.assertEqual(r.status, ArchitectureStatus.BLOCKED)

    def test_missing_evidence_is_reported(self):
        ts = (Transition("t", "s0", "s1", ContinuityBasis.CAUSAL, "step"),)
        r = audit_architecture(model(transitions=ts))
        self.assertTrue(any("no evidence reference" in x for x in r.warnings))

    def test_forked_graph_is_allowed_as_lineage_not_identity_proof(self):
        ss = states() + (StateNode("branch", 3, "identity-A", "info-A", "repr-branch", "branched successor"),)
        ts = transitions() + (Transition("fork", "s1", "branch", ContinuityBasis.CAUSAL, "fork"),)
        r = audit_architecture(model(states=ss, transitions=ts))
        self.assertEqual(r.status, ArchitectureStatus.PROCESS_DEPENDENT)
        self.assertFalse(r.fundamental_correspondence_established)

    def test_empty_dependency_list_is_not_proof_of_no_dependencies(self):
        r = audit_architecture(model(dependencies=()))
        self.assertTrue(any("not evidence of dependency-free" in x for x in r.warnings))

if __name__ == "__main__":
    unittest.main()
