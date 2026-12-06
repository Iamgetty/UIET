import unittest
from uiet.dependency_intervention import Dependency, Dimension, DimensionClaim, Intervention, InterventionModel, Outcome, evaluate_interventions

def claims():
    return (DimensionClaim(Dimension.RECOVERABILITY, ("representation","decoder"), "e:r", "recover bytes"), DimensionClaim(Dimension.ADDRESSABILITY, ("identity-index",), "e:a", "resolve identity"), DimensionClaim(Dimension.LINEAGE, ("history","process"), "e:l", "verify successor path"))
def deps():
    return tuple(Dependency(x,x) for x in ("representation","decoder","identity-index","history","process"))
def model(interventions=None, **kw):
    v=dict(dependencies=deps(), claims=claims(), interventions=interventions if interventions is not None else (Intervention("intact",()), Intervention("remove-representation",("representation",)), Intervention("remove-index-history",("identity-index","history"))))
    v.update(kw); return InterventionModel(**v)
class DependencyInterventionTests(unittest.TestCase):
    def test_intact_is_only_model_level(self):
        r=evaluate_interventions(model()); self.assertTrue(all(x.outcome is Outcome.ESTABLISHED_WITHIN_MODEL for x in r.results[0].dimensions)); self.assertFalse(r.storage_independent_existence_established)
    def test_representation_removal_only_affects_recovery(self):
        r=evaluate_interventions(model()); d={x.dimension:x.outcome for x in r.results[1].dimensions}; self.assertEqual(d[Dimension.RECOVERABILITY],Outcome.NOT_ESTABLISHED); self.assertEqual(d[Dimension.ADDRESSABILITY],Outcome.ESTABLISHED_WITHIN_MODEL); self.assertEqual(d[Dimension.LINEAGE],Outcome.ESTABLISHED_WITHIN_MODEL)
    def test_combined_intervention_affects_addressability_and_lineage(self):
        r=evaluate_interventions(model()); d={x.dimension:x.outcome for x in r.results[2].dimensions}; self.assertEqual(d[Dimension.ADDRESSABILITY],Outcome.NOT_ESTABLISHED); self.assertEqual(d[Dimension.LINEAGE],Outcome.NOT_ESTABLISHED)
    def test_empty_dependency_claim_abstains(self):
        c=(DimensionClaim(Dimension.RECOVERABILITY,(),"e","recover"),); self.assertEqual(evaluate_interventions(model(claims=c)).results[0].dimensions[0].outcome,Outcome.ABSTAIN)
    def test_unknown_claim_dependency_abstains(self):
        c=(DimensionClaim(Dimension.RECOVERABILITY,("ghost",),"e","recover"),); self.assertEqual(evaluate_interventions(model(claims=c)).results[0].dimensions[0].outcome,Outcome.ABSTAIN)
    def test_missing_evidence_abstains(self):
        c=(DimensionClaim(Dimension.RECOVERABILITY,("representation",),None,"recover"),); self.assertEqual(evaluate_interventions(model(claims=c)).results[0].dimensions[0].outcome,Outcome.ABSTAIN)
    def test_missing_criterion_abstains(self):
        c=(DimensionClaim(Dimension.RECOVERABILITY,("representation",),"e"," "),); self.assertEqual(evaluate_interventions(model(claims=c)).results[0].dimensions[0].outcome,Outcome.ABSTAIN)
    def test_undeclared_intervention_dependency_blocks(self):
        r=evaluate_interventions(model(interventions=(Intervention("bad",("ghost",)),))); self.assertTrue(r.blockers); self.assertEqual(r.results,())
    def test_duplicate_dependencies_block(self):
        r=evaluate_interventions(model(dependencies=deps()+(deps()[0],))); self.assertTrue(r.blockers)
    def test_duplicate_dimension_claims_block(self):
        r=evaluate_interventions(model(claims=claims()+(claims()[0],))); self.assertTrue(r.blockers)
    def test_missing_dimension_is_not_inferred(self):
        r=evaluate_interventions(model(claims=claims()[:2])); self.assertTrue(r.warnings)
    def test_duplicate_intervention_names_block(self):
        r=evaluate_interventions(model(interventions=(Intervention("x",()),Intervention("x",())))); self.assertTrue(r.blockers)
    def test_empty_inventory_blocks(self):
        r=evaluate_interventions(model(dependencies=())); self.assertTrue(r.blockers)
    def test_unknown_channel_risk_never_clears(self):
        r=evaluate_interventions(model()); self.assertTrue(r.unknown_channel_risk); self.assertTrue(any("Unknown-channel" in x for x in r.warnings))
    def test_missing_evidence_is_reported(self):
        c=(DimensionClaim(Dimension.RECOVERABILITY,("representation",),None,"recover"),); self.assertTrue(evaluate_interventions(model(claims=c)).warnings)
    def test_dimension_specific_removed_requirement(self):
        r=evaluate_interventions(model(interventions=(Intervention("remove-decoder",("decoder",)),))); d={x.dimension:x for x in r.results[0].dimensions}; self.assertEqual(d[Dimension.RECOVERABILITY].removed_requirements,("decoder",)); self.assertEqual(d[Dimension.ADDRESSABILITY].outcome,Outcome.ESTABLISHED_WITHIN_MODEL)
if __name__ == "__main__": unittest.main()