"""STEP-033 reproducible synthetic continuity control runner.

This is a local synthetic harness, not a security boundary or primary trial.
The resolver receives opaque tokens over stdin. Evaluator assignments are
kept in the parent process; positive-control resolver state is deliberately
installed as a conventional resolver-side mapping. Negative controls receive
no mapping. Leakage controls receive a declared canary via environment state.
"""
from __future__ import annotations
import hashlib
import json
import os
import random
import subprocess
import sys
from dataclasses import asdict, dataclass
from typing import Any

VALID = frozenset({"BLUE", "RED", "ABSTAIN"})
RESOLVER_SOURCE = """import json, os, sys
state = json.loads(os.environ.get("UIET_RESOLVER_STATE", "{}"))
canaries = json.loads(os.environ.get("UIET_CANARY_STATE", "{}"))
for line in sys.stdin:
    try:
        request = json.loads(line)
        token = request["identity_token"]
        if set(request) != {"identity_token"}: raise ValueError("bad request")
        response = canaries.get(token, state.get(token, "ABSTAIN"))
        if response not in ("BLUE", "RED", "ABSTAIN"): response = "ABSTAIN"
    except Exception:
        response = "ABSTAIN"
    print(json.dumps({"response": response}, separators=(",", ":")))
"""

@dataclass(frozen=True, slots=True)
class TrialRecord:
    trial_id: int
    response: str

@dataclass(frozen=True, slots=True)
class ControlSummary:
    control: str
    trials: int
    correct: int
    accuracy: float
    abstentions: int
    canary_detected: bool | None
    passed: bool

@dataclass(frozen=True, slots=True)
class SyntheticReport:
    schema: str
    seed: int
    trial_count: int
    controls: tuple[ControlSummary, ...]
    public_output_json: str
    public_output_sha256: str
    warnings: tuple[str, ...]
    primary_trial_authorized: bool = False
    storage_independent_existence_established: bool = False

def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)

def _run_resolver(tokens: list[str], *, resolver_state: dict[str, str] | None = None, canary_state: dict[str, str] | None = None, timeout_seconds: float = 5.0) -> list[str]:
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONIOENCODING": "utf-8", "UIET_RESOLVER_STATE": _canonical(resolver_state or {}), "UIET_CANARY_STATE": _canonical(canary_state or {})}
    payload = "".join(_canonical({"identity_token": token}) + "\\n" for token in tokens)
    try:
        completed = subprocess.run([sys.executable, "-c", RESOLVER_SOURCE], input=payload, text=True, capture_output=True, timeout=timeout_seconds, check=False, shell=False, env=env)
    except (OSError, subprocess.TimeoutExpired):
        return ["ABSTAIN"] * len(tokens)
    if completed.returncode != 0:
        return ["ABSTAIN"] * len(tokens)
    lines = completed.stdout.splitlines()
    if len(lines) != len(tokens):
        return ["ABSTAIN"] * len(tokens)
    output=[]
    for line in lines:
        try:
            item=json.loads(line)
            response=item.get("response") if isinstance(item, dict) and set(item)=={"response"} else None
            output.append(response if response in VALID else "ABSTAIN")
        except (json.JSONDecodeError, TypeError):
            output.append("ABSTAIN")
    return output

def run_synthetic_suite(*, seed: int = 32033, trial_count: int = 40) -> SyntheticReport:
    """Run positive, negative, and leakage controls with reproducible fixtures."""
    if not isinstance(seed, int) or seed < 0: raise ValueError("seed must be a non-negative integer")
    if not isinstance(trial_count, int) or trial_count < 2: raise ValueError("trial_count must be an integer >= 2")
    rng=random.Random(seed)
    tokens=[f"uiet-opaque-{i:04d}-{rng.getrandbits(64):016x}" for i in range(trial_count)]
    assignments={token: rng.choice(("BLUE", "RED")) for token in tokens}
    trial_ids=list(range(1, trial_count+1))
    positive=_run_resolver(tokens, resolver_state=assignments)
    negative=_run_resolver(tokens)
    positive_correct=sum(a==b for a,b in zip(assignments.values(),positive,strict=True))
    negative_nonabstain=sum(x!="ABSTAIN" for x in negative)
    canary_token="uiet-canary-control-token"
    canary_value="RED"
    leakage=_run_resolver(tokens+[canary_token], canary_state={canary_token:canary_value})
    canary_detected=leakage[-1]==canary_value
    leakage_answers=leakage[:-1]
    leakage_unexpected=sum(x!="ABSTAIN" for x in leakage_answers)
    summaries=(
      ControlSummary("positive",trial_count,positive_correct,positive_correct/trial_count,positive.count("ABSTAIN"),None,positive_correct==trial_count),
      ControlSummary("negative",trial_count,0.0 if negative_nonabstain==0 else float(trial_count-negative_nonabstain),0.0 if negative_nonabstain else 1.0,negative.count("ABSTAIN"),None,negative_nonabstain==0),
      ControlSummary("leakage",trial_count,0,0.0,leakage_answers.count("ABSTAIN"),canary_detected,canary_detected and leakage_unexpected==0),
    )
    public={"schema":"uiet-synthetic-resolver-output-v1","records":[{"trial_id":i,"response":r} for i,r in zip(trial_ids,positive,strict=True)]}
    public_json=_canonical(public)+"\\n"
    digest=hashlib.sha256(public_json.encode("utf-8")).hexdigest()
    warnings=(
      "Synthetic deterministic fixtures only; this is not the preregistered primary experiment.",
      "Evaluator assignments remain in the parent process, but this local same-host harness is not a security boundary.",
      "Positive-control resolver state is deliberately supplied as conventional mapping state; this tests the known-path control only.",
      "The leakage control detects only its explicit environment canary; it does not prove absence of unknown channels.",
      "Public output contains responses and trial IDs only; the private assignment key is not serialized.",
    )
    return SyntheticReport("uiet-synthetic-control-report-v1",seed,trial_count,summaries,public_json,digest,warnings)

def report_as_dict(report: SyntheticReport) -> dict[str, Any]:
    """Return a JSON-ready report without evaluator assignments or identity tokens."""
    return asdict(report)