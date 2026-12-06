"""STEP-031 model-level dependency intervention evaluator."""
from dataclasses import dataclass
from enum import Enum

class Dimension(str, Enum):
    RECOVERABILITY = "RECOVERABILITY"
    ADDRESSABILITY = "ADDRESSABILITY"
    LINEAGE = "LINEAGE"
class Outcome(str, Enum):
    ESTABLISHED_WITHIN_MODEL = "ESTABLISHED_WITHIN_MODEL"
    NOT_ESTABLISHED = "NOT_ESTABLISHED"
    ABSTAIN = "ABSTAIN"
@dataclass(frozen=True)
class Dependency:
    dependency_id: str
    description: str
@dataclass(frozen=True)
class DimensionClaim:
    dimension: Dimension
    required_dependency_ids: tuple[str, ...]
    evidence_ref: str | None
    criterion: str
@dataclass(frozen=True)
class Intervention:
    name: str
    removed_dependency_ids: tuple[str, ...]
@dataclass(frozen=True)
class InterventionModel:
    dependencies: tuple[Dependency, ...]
    claims: tuple[DimensionClaim, ...]
    interventions: tuple[Intervention, ...]
@dataclass(frozen=True)
class DimensionResult:
    dimension: Dimension
    outcome: Outcome
    removed_requirements: tuple[str, ...]
    explanation: str
@dataclass(frozen=True)
class InterventionResult:
    intervention: str
    dimensions: tuple[DimensionResult, ...]
@dataclass(frozen=True)
class InterventionReport:
    results: tuple[InterventionResult, ...]
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    unknown_channel_risk: bool = True
    storage_independent_existence_established: bool = False
    fundamental_correspondence_established: bool = False

def _evaluate_claim(claim, known, removed):
    missing = tuple(x for x in claim.required_dependency_ids if x not in known)
    if missing:
        return DimensionResult(claim.dimension, Outcome.ABSTAIN, missing, "Claim references undeclared dependencies.")
    if not claim.required_dependency_ids:
        return DimensionResult(claim.dimension, Outcome.ABSTAIN, (), "No dependency basis declared; empty is not evidence of independence.")
    affected = tuple(x for x in claim.required_dependency_ids if x in removed)
    if affected:
        return DimensionResult(claim.dimension, Outcome.NOT_ESTABLISHED, affected, "A required dependency was intervened on.")
    if not claim.criterion.strip() or not claim.evidence_ref:
        return DimensionResult(claim.dimension, Outcome.ABSTAIN, (), "Criterion and evidence reference are required.")
    return DimensionResult(claim.dimension, Outcome.ESTABLISHED_WITHIN_MODEL, (), "Declared requirements remain available; evidence is not externally verified.")

def evaluate_interventions(model):
    blockers, warnings = [], []
    ids = [d.dependency_id for d in model.dependencies]
    known = set(ids)
    if not ids: blockers.append("No dependencies were inventoried.")
    if len(ids) != len(known): blockers.append("Duplicate dependency identifiers were supplied.")
    if any(not x.strip() for x in ids): blockers.append("An empty dependency identifier was supplied.")
    dims = [c.dimension for c in model.claims]
    if len(dims) != len(set(dims)): blockers.append("A dimension claim is duplicated.")
    if set(dims) != set(Dimension): warnings.append("One or more continuity dimensions are missing; absent claims will not be inferred.")
    names = [i.name for i in model.interventions]
    if len(names) != len(set(names)): blockers.append("Intervention names must be unique.")
    for i in model.interventions:
        for dep in i.removed_dependency_ids:
            if dep not in known: blockers.append(f"Intervention {i.name} removes undeclared dependency {dep}.")
    for c in model.claims:
        if not c.criterion.strip(): warnings.append(f"{c.dimension.value} has no preregistered criterion.")
        if not c.evidence_ref: warnings.append(f"{c.dimension.value} has no evidence reference.")
    warnings.append("Unknown-channel residual risk remains; finite inventories cannot prove completeness.")
    if blockers: return InterventionReport((), tuple(blockers), tuple(warnings))
    results = []
    for i in model.interventions:
        removed = set(i.removed_dependency_ids)
        results.append(InterventionResult(i.name, tuple(_evaluate_claim(c, known, removed) for c in model.claims)))
    warnings.extend(["Results are conditional on declarations; this harness performs no physical removal.", "Model-level outcomes do not establish storage-independent existence or fundamental correspondence."])
    return InterventionReport(tuple(results), (), tuple(warnings))