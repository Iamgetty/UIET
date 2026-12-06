# UIET STEP-057 — Adversarial Channel Inventory and Intervention Matrix v0.1

**Status:** Implemented as a deterministic evidence-auditing model. No physical channel intervention or primary experiment has been performed.

## Research question
When an information-retrieval system appears to have been cleared, what declared or overlooked channels could still carry assignment information, identity correspondence, decoder state, or a causal influence on its readout? How should removal, isolation, reset, reintroduction, and absence verification be represented without conflating them?

## Channel families
The model defines twelve audit families:
1. Process memory — heap, stack, globals, runtime state, shared memory, child processes.
2. Filesystem — files, temporary directories, metadata, deleted-but-recoverable blocks, journals.
3. Swap and hibernation — swap files/partitions and hibernation snapshots.
4. OS/runtime — environment variables, arguments, descriptors, kernel buffers, page cache, logs, crash dumps.
5. Application state — caches, queues, local databases, indexes, journals, event logs, temporary artifacts.
6. Network — sockets, DNS, TLS sessions, proxy caches, brokers, remote APIs.
7. Credentials and cryptography — keys, seeds, salts, nonces, generation counters, token stores, HSM/KMS state.
8. External services — cloud object stores, databases, identity providers, telemetry, backups, replicas.
9. Human/operator context — terminal history, clipboard, screenshots, notes, memory, manual intervention.
10. Timing and nondeterminism — clocks, scheduler state, randomness, retries, environmental variation.
11. Physical/virtual infrastructure — snapshots, host memory, hypervisor state, replicas, device caches.
12. Dynamic/unclassified — newly discovered, undocumented, or not-yet-classifiable channels.

These are audit prompts, not an assertion that the list is exhaustive.

## Status semantics
- PRESENT: declared channel is available in the stated boundary.
- REMOVED: a named channel is claimed removed and must have a VERIFY_ABSENCE event with evidence.
- ISOLATED: a named channel's access path is claimed blocked and must have an ISOLATE event. Isolation is not destruction.
- NOT_TESTED: no valid absence conclusion can be drawn.
- UNKNOWN: channel state is unresolved.
- NOT_APPLICABLE: the channel is claimed irrelevant to the declared environment; an observation record is recommended.
- REINTRODUCED: a channel is known to have reappeared and must have a REINTRODUCE event.

Intervention transitions are explicit. A removal action alone does not verify absence. A later reintroduction invalidates any simple narrative that the channel remained absent. Final channel status must agree with the final intervention record.

## Implementation
src/uiet/channel_intervention_matrix.py provides ChannelFamily, ChannelStatus, and InterventionKind; immutable channel, intervention, and audit records; and assess_channel_audit. The evaluator checks identifiers, descriptions, evidence references, dependency closure, intervention transitions, status/history consistency, family coverage, unknown and untested entries, and dependency cycles. It reports removed, isolated, reintroduced, unknown, and untested channels separately.

The evaluator does not inspect a machine, erase a resource, block a network, authenticate evidence, or prove the truth of an inventory claim. ELIGIBLE_WITHIN_DECLARED_BOUNDARY means only that supplied records meet the model's checklist. It does not mean all real-world channels are absent.

## Findings and constraints
1. Removal is scoped to a named channel, environment, time, and evidence.
2. Isolation is not removal; a blocked route may leave the underlying representation intact.
3. Unknown channels prevent an eligible-within-boundary conclusion.
4. Untested is not absent.
5. Undeclared dependencies block the audit; dependency cycles are surfaced for review.
6. Reintroduction must be recorded.
7. Even full coverage of every enumerated family cannot prove the finite inventory has discovered every possible channel.
8. A successful readout after a named channel is removed supports only a statement about that tested boundary until alternate channels, dependencies, leakage, and stochastic effects are addressed.

## Research interpretation
This step strengthens the operational audit boundary for UIET-EXP-001. It does not demonstrate information existing without storage, a non-conventional substrate, or identity-associated correspondence independent of information-bearing state. It also does not establish that conventional storage is the only possible substrate. The correct conclusion from an incomplete inventory is unresolved, not confirmation or disproof.

## Next step
STEP-058 should define an intervention-sequence evaluator that models order, time, reset/reintroduction windows, and observations across repeated retrieval attempts. It should test whether apparent disappearance/reappearance is explained by delayed replication, cache refill, asynchronous recovery, retry behavior, or other known channels before treating it as a novel continuity phenomenon.

## Reproducibility
Run the repository test suite with python -m unittest discover -s tests -v. The module uses only the Python standard library and synthetic fixtures.
