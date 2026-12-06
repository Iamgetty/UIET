import hashlib
import unittest

from uiet.evidence_ingestion import (
    EvidenceArtifact,
    IngestionStatus,
    ReviewDecision,
    ReviewRecord,
    ingest_evidence,
    sign_hmac_sha256,
)


CONTENT = b'{"observation":"synthetic external measurement","value":17}'
SECRET = b"trusted-signer-secret-for-tests"


def artifact(**changes):
    values = dict(
        artifact_id="artifact-001",
        content=CONTENT,
        claimed_sha256=hashlib.sha256(CONTENT).hexdigest(),
        collector_id="collector-A",
        operator_id="operator-B",
        evaluator_id="evaluator-C",
        custody_ref="custody://external/lab-01",
        collected_at_utc="2026-12-06T10:00:00Z",
        media_type="application/json",
    )
    values.update(changes)
    return EvidenceArtifact(**values)


def review(decision=ReviewDecision.ACCEPT_FOR_RESEARCH, **changes):
    values = dict(
        reviewer_id="reviewer-independent",
        decision=decision,
        rationale="Reviewed provenance, protocol alignment, and limitations.",
        reviewed_at_utc="2026-12-06T11:00:00Z",
    )
    values.update(changes)
    return ReviewRecord(**values)


class EvidenceIngestionTests(unittest.TestCase):
    def test_valid_artifact_is_integrity_verified_but_not_scientifically_accepted(self):
        result = ingest_evidence(artifact())
        self.assertEqual(result.status, IngestionStatus.INTEGRITY_VERIFIED)
        self.assertTrue(result.integrity_verified)
        self.assertFalse(result.scientific_truth_established)

    def test_valid_hmac_authenticates_registered_shared_secret(self):
        item = artifact(signer_id="lab-signer", hmac_sha256=sign_hmac_sha256(CONTENT, SECRET))
        result = ingest_evidence(item, trusted_signers={"lab-signer": SECRET})
        self.assertEqual(result.status, IngestionStatus.AUTHENTICATED)
        self.assertTrue(result.signer_authenticated)

    def test_wrong_digest_is_quarantined(self):
        result = ingest_evidence(artifact(claimed_sha256="0" * 64))
        self.assertEqual(result.status, IngestionStatus.QUARANTINED)
        self.assertFalse(result.integrity_verified)

    def test_unknown_signer_is_quarantined(self):
        item = artifact(signer_id="unknown", hmac_sha256=sign_hmac_sha256(CONTENT, SECRET))
        result = ingest_evidence(item, trusted_signers={})
        self.assertEqual(result.status, IngestionStatus.QUARANTINED)

    def test_bad_signature_is_quarantined(self):
        item = artifact(signer_id="lab", hmac_sha256="a" * 64)
        result = ingest_evidence(item, trusted_signers={"lab": SECRET})
        self.assertEqual(result.status, IngestionStatus.QUARANTINED)

    def test_independent_review_accepts_for_research_only(self):
        result = ingest_evidence(artifact(), review=review())
        self.assertEqual(result.status, IngestionStatus.REVIEW_ACCEPTED)
        self.assertTrue(result.reviewer_independent)
        self.assertFalse(result.scientific_truth_established)
        self.assertFalse(result.primary_trial_authorized)

    def test_reviewer_cannot_be_collector_operator_or_evaluator(self):
        for identity in ("collector-A", "operator-B", "evaluator-C"):
            with self.subTest(identity=identity):
                result = ingest_evidence(artifact(), review=review(reviewer_id=identity))
                self.assertEqual(result.status, IngestionStatus.QUARANTINED)

    def test_reject_and_abstain_are_distinct_review_outcomes(self):
        rejected = ingest_evidence(artifact(), review=review(ReviewDecision.REJECT))
        abstained = ingest_evidence(artifact(), review=review(ReviewDecision.ABSTAIN))
        self.assertEqual(rejected.status, IngestionStatus.REVIEW_REJECTED)
        self.assertEqual(abstained.status, IngestionStatus.REVIEW_ABSTAINED)

    def test_duplicate_artifact_id_is_quarantined(self):
        result = ingest_evidence(artifact(), previously_seen_ids=frozenset({"artifact-001"}))
        self.assertEqual(result.status, IngestionStatus.QUARANTINED)

    def test_missing_provenance_is_quarantined(self):
        result = ingest_evidence(artifact(custody_ref=""))
        self.assertEqual(result.status, IngestionStatus.QUARANTINED)
        self.assertFalse(result.provenance_complete)

    def test_oversized_artifact_is_quarantined(self):
        large = b"x" * (10 * 1024 * 1024 + 1)
        result = ingest_evidence(artifact(content=large, claimed_sha256=hashlib.sha256(large).hexdigest()))
        self.assertEqual(result.status, IngestionStatus.QUARANTINED)

    def test_review_requires_rationale_and_timestamp(self):
        result = ingest_evidence(artifact(), review=review(rationale="", reviewed_at_utc=""))
        self.assertEqual(result.status, IngestionStatus.QUARANTINED)

    def test_hmac_requires_both_signer_fields(self):
        result = ingest_evidence(artifact(signer_id="lab", hmac_sha256=None))
        self.assertEqual(result.status, IngestionStatus.QUARANTINED)

    def test_primary_trial_is_never_authorized(self):
        result = ingest_evidence(artifact(), review=review())
        self.assertFalse(result.primary_trial_authorized)


if __name__ == "__main__":
    unittest.main()
