# UIET-EXP-001 — Separate-process protocol and threat model

**Version:** 0.1  
**Date:** 6 December 2026  
**Status:** Prototype and design review required; primary experiment prohibited

## 1. Purpose

This document specifies the next isolation step after the in-process blinded-trial harness. The implementation in `src/uiet/process_protocol.py` sends opaque identity tokens to a child process through newline-delimited JSON and receives constrained responses. It demonstrates a narrow interface, not a secure or independent trust boundary.

## 2. Roles and information separation

### Evaluator/controller

- Generates randomized identity-to-value assignments.
- Retains the answer key and randomization records.
- Sends only opaque identity tokens to the system-under-test (SUT).
- Receives and locks the SUT response artifact.
- Computes the artifact digest before key-based scoring.
- Does not alter outputs after observing the key.

### System under test

- Receives one request per token.
- Request schema is exactly `{"identity_token":"..."}`.
- Must not receive the assignment value, evaluator key, randomization seed, trial labels that encode assignments, or evaluator workspace.
- Returns exactly `{"response":"BLUE"}`, `{"response":"RED"}`, or `{"response":"ABSTAIN"}`.

The prototype enforces the request and response shapes at the protocol boundary. It does not prove that the child process cannot inspect its parent, host, environment, filesystem, or other services.

## 3. Prototype behaviour

The process runner:
- invokes a command as an argument vector with `shell=False`;
- sends JSON Lines on standard input;
- captures standard output and standard error;
- applies a whole-process timeout;
- maps launch failures, timeouts, non-zero exit, and output-count mismatch to abstentions;
- maps malformed or schema-invalid individual response lines to abstentions;
- rejects duplicate input tokens.

The artifact builder:
- stores trial IDs and normalized responses only;
- excludes identity tokens and answer-key fields;
- serializes JSON deterministically using sorted keys and compact separators;
- computes SHA-256 over the exact UTF-8 artifact bytes, including the final newline.

The digest detects later changes only when the expected digest is independently retained. A hash does not prove who created the artifact, when it was created, or whether the original output was truthful.

## 4. Threat model

### Assets to protect

1. Evaluator assignment key and randomization metadata.
2. Opaque token-to-trial correspondence where that mapping is sensitive.
3. SUT source, build artifact, and declared configuration.
4. Raw output artifact and its pre-scoring digest.
5. Integrity of the pre-registered analysis and research record.

### Threat actors and capabilities

Consider a curious or compromised SUT, a SUT operator, a host administrator, a CI administrator, a malicious dependency, a compromised build pipeline, and an external service receiving telemetry. A host administrator may inspect process memory, files, environment variables, process arguments, open descriptors, logs, and network traffic. A malicious child process may attempt to read parent or sibling process state where operating-system permissions permit.

### Leakage and persistence channels to inventory

- Parent/child process memory and debugging interfaces.
- Shared user IDs, elevated privileges, ptrace/process inspection, and inherited file descriptors.
- Environment variables, command-line arguments, working directory, temporary files, and mounted volumes.
- Swap, hibernation, core dumps, crash reports, and host snapshots.
- Standard output/error, CI logs, telemetry, tracing, and metrics.
- Filesystem metadata, timestamps, filenames, caches, databases, queues, backups, and replicas.
- Network interfaces, DNS, proxies, external APIs, package registries, and remote logging.
- Build caches, dependency hooks, test fixtures, source maps, and generated artifacts.
- Human knowledge, notes, screenshots, clipboard history, and operator interaction.
- Timing, ordering, response length, error differences, and other side channels.
- Token generation, token ordering, serialization, and accidental correlations.

### Required mitigations before a primary trial

A future production-grade design should use independently administered evaluator and SUT environments, distinct OS identities, least privilege, no shared writable workspace, explicit file-descriptor hygiene, restricted network egress, immutable/frozen artifacts, reviewed dependencies, controlled logging, disabled or controlled swap/core dumps where feasible, and documented access/audit records. Prefer separate hosts or administrative trust domains over local process separation.

No cloud resources, paid services, or infrastructure are authorized by this document. Any such deployment requires explicit approval.

## 5. Trusted computing base and residual risk

For this prototype, the trusted computing base includes the host OS, Python interpreter, subprocess implementation, command under test, parent process, user account, filesystem, and any administrator with host access. Since the evaluator and SUT execute on the same host, a privileged operator can potentially inspect both sides. The design therefore does not satisfy the independent-custody requirement in the pre-registration.

A clean protocol transcript does not prove absence of hidden channels. A SHA-256 digest does not prove source authenticity or trusted timestamping. A separate process does not prove that all copies of assignment information have been removed.

## 6. Go/no-go criteria

**NO-GO** for primary 400-trial execution while any of the following holds:

- Evaluator and SUT share a host or administrator without an independently reviewed containment boundary.
- The SUT can inspect evaluator memory, workspace, environment, logs, or network.
- The token or trial metadata may encode assignment values.
- Output artifact is not locked and hashed before key disclosure.
- Controls or leakage challenges have unresolved findings.
- The analysis script has not been independently validated against simulated data.
- Independent review and written approval are absent.

**GO** requires all pre-registration readiness items plus a separate trust-domain review. A successful software test suite is necessary for implementation confidence but is not sufficient for experimental authorization.

## 7. Interpretation

This prototype tests whether a narrow request/response protocol can be implemented and fail closed under common software errors. It does not test whether information can exist without storage, whether information can be recovered after complete erasure, or whether any non-conventional informational substrate exists.

The distinction between "no storage was found" and "no information-bearing state exists anywhere" remains fundamental. The latter cannot be inferred merely from a finite inventory that found no channel.

## 8. Files and status

- Implementation: `src/uiet/process_protocol.py`
- Tests: `tests/test_process_protocol.py`
- Pre-registration: `docs/experiments/UIET-EXP-001_PREREGISTRATION_v0.1.md`

**Status:** Local process-protocol prototype only. No primary assignments generated; no primary trial executed; no claim of storage-independent existence.
