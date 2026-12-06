# UIET STEP-024 — Unified continuity model comparison v0.1

**Date:** 2026-12-06  
**Status:** Executable comparison harness implemented; no storage-independent mechanism demonstrated.

## 1. Research question

Under a shared input and equal logical-generation count, how do conventional re-encoding, chained binary regeneration, and an identity-associated continuity candidate compare in recovery, identity addressability, and declared dependencies?

The third candidate is intentionally not granted an undisclosed data source. It must abstain until a mechanism is specified. This is a meaningful negative control, not a failed proof of the broader UIET proposition.

## 2. Models compared

### M1 — Dynamic re-encoding (STEP-021)

At each explicit logical tick, the model decodes the current representation and re-encodes the same information. It retains a current binary representation, key, nonce, identity-to-state reference, and transformation implementation.

### M2 — Chained regeneration (STEP-022)

At each logical tick, the current binary representation is transformed directly into its successor. Recovery reverses the chain. It retains the current representation, key, nonce seed, generation count, identity label, and transformation implementation. Historical representations are not retained by the model.

### M3 — Identity-associated continuity candidate

The resolver interface accepts only an identity string and returns bytes or abstains. The interface is not a continuity mechanism. The default provider has no carrier or hidden state and always abstains. Any future provider must disclose its mechanism, state, dependencies, trust boundaries, and predicted response to interventions before its result can be treated as evidence.

## 3. Fair comparison boundary

All three receive the same identity, information, key and nonce seed as constructor inputs to the comparison harness; only M1 and M2 receive the conventional cryptographic inputs internally. The candidate provider receives only the identity. Both conventional models advance through the same number of explicit logical ticks. A tick is a software transition, not a claim of a wall-clock millisecond guarantee.

The harness checks byte-for-byte recovery against the original input and checks identity addressability separately. The expected original bytes are not passed to the candidate provider.

## 4. Declared dependency matrix

| Model | Active representation | Key | Nonce / seed | Generation count | Identity reference | Mechanism |
|---|---|---|---|---|---|---|
| M1 re-encoding | Required | Required | Current nonce required | Current generation embodied in state | Explicit object/state reference | Required |
| M2 chained | Required | Required | Required | Required for reversal | Explicit identity label | Required |
| M3 candidate | Not specified | Not specified | Not specified | Not specified | Query identity supplied | Not yet specified |

“Not specified” does not mean “not needed.” It means the candidate has no instantiated mechanism from which dependencies can honestly be inferred.

## 5. Outcome semantics

- **RECOVERED:** a provider returned a value. For M1/M2, the harness also checks exact equality with the original bytes.
- **ABSTAIN:** no value was returned.
- **exact_match:** true/false for returned values; null when there is no value.
- **identity_addressable:** the model can currently return a value for the requested identity. This is not the same as proving a unique or ontologically persistent identity.
- **declared_dependencies:** an explicit, provisional inventory, not a complete proof that no hidden dependencies exist.

A candidate provider that returns a value is not automatically evidence for UIET. Its output may come from hidden storage, a key, process memory, a lookup table, external service, learned parameters, environmental leakage, or another carrier. The result must be audited and subjected to controlled interventions.

## 6. Expected baseline observations

| Model | Expected status | Expected exact match | Interpretation |
|---|---|---|---|
| M1 | RECOVERED | True | Conventional decode and re-encode control |
| M2 | RECOVERED | True | Conventional reversible-chain control |
| M3 default | ABSTAIN | Null | No mechanism has been instantiated |

These are implementation expectations, not universal claims about all possible information systems.

## 7. Falsification and next experiments

A future candidate mechanism must make a prediction that differs from both conventional controls. It should be tested against:
1. identity-label mutation and reassignment;
2. duplicate identities and branching;
3. process restart and independent-host restart;
4. removal of current representation, keys, seeds, counters, caches, indexes, logs, backups, and external references;
5. independent evaluator assignment unknown to the system under test;
6. controlled context changes and environmental leakage checks;
7. exact recovery, identity addressability, and authorization as separate outcomes.

A positive result is interpretable only if the system boundary and all plausible information-bearing channels are independently audited. Failure to locate a channel is not proof that no channel exists. The primary blinded UIET-EXP-001 trial remains blocked pending its existing isolation, leakage, evaluator-separation, analysis-validation, and independent-review gates.

## 8. Security and scientific limitations

The STEP-021/022 HMAC-derived XOR constructions are teaching mechanisms, not vetted authenticated encryption and not suitable for real data protection. This comparison does not establish physical relocation, real-time scheduling, secure erasure, distributed trust separation, carrier-free existence, or a novel physical mechanism.

The harness can compare declared software behavior. It cannot decide the ontology of information by itself.

## 9. Reproducibility

Implementation: `src/uiet/model_comparison.py`  
Tests: `tests/test_model_comparison.py`  
Research log: `docs/RESEARCH_LOG.md`

Run:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

