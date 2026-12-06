"""Separate-process query protocol prototype for UIET experiments.

This module demonstrates narrow JSON Lines IPC. It is NOT a security boundary:
the child process still runs on the same host and under the invoking user's
administrative control. Do not use it for the primary experiment.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from dataclasses import dataclass
from typing import Iterable, Sequence

VALID_RESPONSES = frozenset({"BLUE", "RED", "ABSTAIN"})


@dataclass(frozen=True, slots=True)
class QueryRecord:
    trial_id: int
    response: str


@dataclass(frozen=True, slots=True)
class QueryArtifact:
    canonical_json: str
    sha256: str
    records: tuple[QueryRecord, ...]


def _canonical_json(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def run_separate_process(
    command: Sequence[str],
    identity_tokens: Iterable[str],
    *,
    timeout_seconds: float = 10.0,
) -> list[str]:
    """Send only opaque identity tokens to a child process over stdin.

    Each request is one JSON object with exactly one field: identity_token.
    Each response must be one JSON object with exactly one field: response.
    Any launch error, timeout, malformed line, or protocol mismatch fails
    closed as ABSTAIN. The child must not receive evaluator assignments.
    """
    tokens = list(identity_tokens)
    if not command:
        raise ValueError("command must not be empty")
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")
    if len(set(tokens)) != len(tokens):
        raise ValueError("identity tokens must be unique")
    if any(not isinstance(token, str) or not token for token in tokens):
        raise ValueError("identity tokens must be non-empty strings")
    if not tokens:
        return []

    payload = "".join(
        _canonical_json({"identity_token": token}) + "\n"
        for token in tokens
    )
    try:
        completed = subprocess.run(
            list(command),
            input=payload,
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
            check=False,
            shell=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ["ABSTAIN"] * len(tokens)

    if completed.returncode != 0:
        return ["ABSTAIN"] * len(tokens)

    lines = completed.stdout.splitlines()
    if len(lines) != len(tokens):
        return ["ABSTAIN"] * len(tokens)

    responses: list[str] = []
    for line in lines:
        try:
            item = json.loads(line)
        except (json.JSONDecodeError, TypeError):
            responses.append("ABSTAIN")
            continue
        if (
            not isinstance(item, dict)
            or set(item) != {"response"}
            or item["response"] not in VALID_RESPONSES
        ):
            responses.append("ABSTAIN")
        else:
            responses.append(item["response"])
    return responses


def build_query_artifact(
    trial_ids: Sequence[int],
    responses: Sequence[str],
) -> QueryArtifact:
    """Create deterministic output evidence without embedding tokens or keys."""
    if len(trial_ids) != len(responses):
        raise ValueError("trial_ids and responses must have equal lengths")
    if len(set(trial_ids)) != len(trial_ids):
        raise ValueError("trial_ids must be unique")
    normalized = [
        response if response in VALID_RESPONSES else "ABSTAIN"
        for response in responses
    ]
    body = {
        "schema": "uiet-query-output-v1",
        "records": [
            {"trial_id": trial_id, "response": response}
            for trial_id, response in zip(trial_ids, normalized, strict=True)
        ],
    }
    canonical = _canonical_json(body) + "\n"
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    records = tuple(
        QueryRecord(trial_id=trial_id, response=response)
        for trial_id, response in zip(trial_ids, normalized, strict=True)
    )
    return QueryArtifact(canonical_json=canonical, sha256=digest, records=records)
