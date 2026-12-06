# UIET Research Protocol

## Purpose

Ensure that every step in UIET remains traceable, reproducible where possible, and honest about the strength of its evidence.

## Mandatory workflow

1. State the question. Write one research question and a falsifiable hypothesis where possible.
2. Classify the claim. Mark it as conceptual proposal, formal definition, computational behavior, experimental observation, replicated observation, or established result.
3. Define the boundary. List relevant hardware, software, memory, storage, networks, external services, keys, logs, backups, seeds, and human inputs.
4. Define the null model. Identify conventional explanations that could produce the same observation.
5. Specify the procedure before execution. Record inputs, randomization, controls, expected outcomes, failure conditions, and repeat count.
6. Implement in an isolated branch. Do not silently alter main; keep experiments reproducible.
7. Run and record tests. Preserve command, environment, output, failures, and artifacts.
8. Interpret conservatively. A passing software test proves only the tested software behavior.
9. Append the research log. Every meaningful step receives a unique UIET-STEP-NNN entry.
10. Update the paper. Promote claims only when evidence justifies it. Preserve prior versions and explain material changes.
11. Review before merging. Do not merge to main or publish a stronger scientific claim without explicit review and approval.

## Evidence hierarchy

| Level | Label | Minimum support |
|---|---|---|
| 0 | Idea | Clearly described proposal |
| 1 | Defined | Terms and assumptions specified |
| 2 | Implemented | Code exists and can be inspected |
| 3 | Tested | Tests executed and outputs recorded |
| 4 | Experimentally observed | Controlled procedure and data |
| 5 | Independently replicated | Independent reproduction |
| 6 | Established | Appropriate broader scientific support |

Levels are not automatic promotions. An experiment can fail, remain ambiguous, or require a revised hypothesis.

## Research integrity rules

- Do not call an in-memory object storage-free.
- Do not call a database-free implementation storage-independent if another representation remains.
- Do not confuse encryption, hashing, compression, distribution, or reconstruction with absence of information-bearing state.
- Do not claim a result before tests have actually run.
- Record negative and inconclusive outcomes.
- Keep synthetic data in early experiments.
- Do not use scientific references as proof of UIET unless the source directly supports the claim.
- Every paper version must state its scope, limitations, date, and status.
