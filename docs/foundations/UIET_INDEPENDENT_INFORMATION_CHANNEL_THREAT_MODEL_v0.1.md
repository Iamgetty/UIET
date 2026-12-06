# UIET STEP-029 — Independent Information Channel Threat Model v0.1

**Date:** 2026-12-06  
**Status:** Executable declaration-level threat model implemented; independent architecture review and primary experiment remain unauthorized.

## Research question

Can the system under test (SUT), evaluator, or an interacting party retain or obtain assignment-correlated information through a representation, process state, timing pattern, environmental interaction, causal dependency, distributed fragment, or identity-associated correspondence?

STEP-029 operationalizes a threat inventory. It does not assume that all information must be stored in a conventional database, nor infer independence merely because a familiar storage location is absent.

## Threat surface taxonomy

| Channel family | Examples to inspect | Key challenge |
|---|---|---|
| Binary transformation | Encoding, encryption, compression, regenerated bitstreams | Does a reversible transform or key preserve the assignment? |
| Process and execution state | RAM, registers, process memory, runtime objects, swap, caches | Does live or residual state carry the association? |
| Timing and sequence | Latency, ordering, scheduling, event cadence, retry patterns | Can timing or sequence correlate with assignment? |
| Environmental interaction | Filesystem, devices, sensors, power, thermal/acoustic/EM effects | Can the environment act as a side channel? |
| Causal relationship | Parent process, message history, event chain, ongoing computation | Does a causal chain preserve the distinction? |
| Distributed and fragmented information | Network peers, shards, backups, partial fragments, external services | Can fragments jointly reconstruct or identify the assignment? |
| Identity-associated correspondence | Tokens, indexes, names, mapping tables, identity resolver | Does an identity-to-value relation remain represented or addressable? |
| Unknown / unmodeled | Newly discovered or not yet classified pathways | What could the inventory have missed? |

Each channel declares a unique identifier, category, trust boundary, description, assignment-carrying capability, persistence/transformation account, dependencies, inventory evidence, independence test/evidence, and removal claim.

## Removal semantics

- **PRESENT:** channel is treated as present in the threat surface.
- **CLAIMED_REMOVED:** a party says it was removed. This is never accepted as verified; it blocks the audit.
- **VERIFIED_REMOVED:** the declaration includes evidence of an independent check. The validator records the claim but cannot inspect the host or certify that removal was real, complete, or durable.

An evidence reference is not itself proof. Reviewers must inspect the underlying artifact, method, scope, provenance, and whether the check covers replicas, backups, caches, derived state, and covert channels.

## Audit logic

The executable validator checks non-empty inventory and explicit trust-boundary scope; dependency on STEP-028's readout gate; unique identifiers, descriptions, persistence/transformation accounts, and inventory evidence; declared dependencies; independent testing and evidence for assignment-capable channels; distinction between claimed and independently checked removal; unresolved categories; and the permanently non-zero unknown-channel residual risk.

Statuses:
- **NOT_READY:** no inventory was supplied.
- **BLOCKED:** a material declaration defect, unresolved dependency, untested assignment-capable channel, or unverified removal claim exists.
- **INCOMPLETE:** a channel remains unclassified (UNKNOWN or OTHER).
- **REVIEW_REQUIRED:** declarations pass mechanical checks, but independent review is still required. This is the best possible status; there is no “safe,” “independent,” or “experiment approved” status.

## Three explanatory classes

1. **Representational persistence:** information remains encoded in one or more explicit or transformed representations.
2. **Causal/process continuity:** information may be carried by an ongoing process or causal chain even when a particular representation changes.
3. **Fundamental correspondence (H3):** the hypothesis that correspondence exists independently of both representation and specified causal process.

The threat model can inventory and challenge the first two classes. It cannot instantiate, demonstrate, or disprove H3 by assigning it a label. A claimed H3 result must still supply a non-circular readout and distinctive, falsifiable predictions.

## Review methodology

Independent reviewers should map the actual architecture from assignment generation to SUT response and evaluator scoring. Inspect build artifacts, source and runtime configuration, environment variables, process/host state, storage and backups, logs, network routes, DNS and external services, operator permissions, time sources, randomization custody, evaluator key custody, physical interfaces, and any mechanism that can transform, relay, infer, or reconstruct information.

The inventory should expand when a new dependency is discovered. Review both direct channels and combinations of individually incomplete channels. Evidence should be independently reproducible where possible and linked to a specific channel identifier.

## Falsification and decision rules

The protocol is blocked if a potential assignment-bearing channel is untested, an assignment key or expected value reaches the SUT, a dependency is undeclared, or a channel is called removed without independent evidence. Discovering an unmodeled assignment-correlated channel invalidates the affected independence claim and requires the audit and preregistration to be revisited.

Even a fully populated inventory cannot prove there are no unknown channels. A successful readout after declared removals is evidence requiring further leakage analysis, not proof of storage-independent existence.

## Limitations and current decision

This is a software validator of submitted declarations. It does not scan a machine, inspect physical systems, measure side channels, erase data, verify evidence authenticity, or prove inventory completeness. The independent-review flag is a declaration, not a credential or attestation.

No primary assignments were generated, no UIET-EXP-001 trial was run, no merge to main, and no deployment occurred. Primary testing remains blocked pending independent architecture review, leakage testing, and validation of the preregistered analysis.

**Next step:** produce a concrete architecture-specific inventory and evidence plan for the proposed SUT/evaluator deployment boundary, then have an independent reviewer challenge it before any primary trial.
