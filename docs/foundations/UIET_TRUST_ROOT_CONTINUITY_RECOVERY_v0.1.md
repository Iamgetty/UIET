# UIET STEP-050 — Trust-root continuity, rotation, and recovery (v0.1)

## Research objective
Model changes to the authority that provisions peer credentials without silently replacing the authority's historical identity. Distinguish normal root rotation from emergency recovery when the active root threshold may be compromised.

## Protocol model
A genesis `TrustRootPolicy` is provisioned out of band and binds an authority namespace, epoch, active root public keys and threshold, plus a distinct recovery-key set and recovery threshold. Root and recovery keys are required to be distinct in the policy; this is a configuration constraint, not proof of separate ownership or custody.

A canonical transition binds authority ID, sequence, predecessor digest, old/new epochs, successor root set and threshold, and successor recovery set and threshold. Normal rotation requires a threshold of signatures from the current root set. Recovery requires a threshold from the separately provisioned recovery set and does not require signatures from the old root set. Both transition types advance exactly one epoch and append to the same history chain. New recovery keys can be installed only through an authorized transition.

History validation replays every transition from the out-of-band genesis policy. Reconciliation validates both complete histories and classifies identical histories, prefix relationships, valid forks, invalid histories, different authorities, and different genesis policies. Forks are preserved; no branch is chosen based on arrival order or larger epoch.

## Security interpretation
Ed25519 signatures establish possession of configured private keys for the signed transition. Thresholds are policy rules. They do not prove that signers are independent, that the authority is legitimate, or that the recovery keys are safe. Recovery is only as trustworthy as the initial recovery-key provisioning and its ongoing custody. If both root and recovery thresholds are compromised, this model cannot recover authority securely.

## Limitations
The model is in-memory; it does not provide durable rollback-resistant storage, external transparency anchoring, trusted timestamps, network propagation, peer discovery, automatic fork resolution, hardware-backed key custody, or proof of organizational independence. Genesis policy must be distributed through a trusted out-of-band process. This step does not update STEP-048's `TrustStore` automatically; an integration adapter and credential revalidation policy remain future work. No legal identity, scientific truth, exhaustive channel absence, or storage-independent information existence is established.

## Tests
19 tests cover threshold authorization, wrong signer set, emergency recovery, tampering, epoch and predecessor enforcement, duplicate signer handling, distinct root/recovery keysets, history validation, prefix/fork reconciliation, and genesis conflicts.


## Verification addendum

GitHub Actions run [47645727185](https://github.com/Iamgetty/UIET/actions/runs/47645727185), job `146070092846`, completed successfully. The job log explicitly reported **478 tests run; OK**. This includes 19 STEP-050 tests. The first CI pass exposed two defects in the implementation/test fixture: Ed25519 signatures were checked using the 32-byte public-key hex length rather than the 64-byte signature length, and the fork fixture generated two signatures over identical transition content. Both were corrected; the final fork test now creates two different, independently threshold-authorized policy transitions.
