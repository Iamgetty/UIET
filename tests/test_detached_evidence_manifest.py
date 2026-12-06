import json
import unittest
from dataclasses import replace

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from uiet.detached_evidence_manifest import (
    ManifestFormatError, ManifestStatus, ManifestTrustStore,
    deserialize_signed_manifest, serialize_signed_manifest,
    sign_evidence_bundle, trusted_signing_key, verify_signed_manifest,
)


class DetachedEvidenceManifestTests(unittest.TestCase):
    def setUp(self):
        self.bundle = b'{"schema":"uiet.experiment-evidence.v1","bundle":{}}'
        self.private = Ed25519PrivateKey.generate()
        self.pin = trusted_signing_key(
            signer_id="independent-evaluator", key_id="eval-key-1",
            private_key=self.private, epoch=1,
        )
        self.store = ManifestTrustStore((self.pin,), current_epochs=(("independent-evaluator", 1),))
        self.signed = sign_evidence_bundle(
            self.bundle, bundle_schema="uiet.experiment-evidence.v1",
            signer_id="independent-evaluator", key_id="eval-key-1",
            key_epoch=1, created_at_claimed_utc="2026-12-06T20:00:00Z",
            protocol_ref="protocol-v1", analysis_ref="analysis-v1",
            reviewer_ref="reviewer-2", private_key=self.private,
        )
        self.encoded = serialize_signed_manifest(self.signed)

    def test_manifest_round_trip(self):
        self.assertEqual(deserialize_signed_manifest(self.encoded), self.signed)

    def test_signature_and_payload_verify(self):
        result = verify_signed_manifest(self.bundle, self.encoded, self.store)
        self.assertEqual(result.status, ManifestStatus.TRUSTED_SIGNATURE)
        self.assertTrue(result.signature_valid)
        self.assertTrue(result.signer_trusted)

    def test_private_key_not_serialized(self):
        self.assertNotIn(b"PRIVATE", self.encoded)
        self.assertNotIn(self.private.private_bytes_raw() if hasattr(self.private, "private_bytes_raw") else b"\x00"*32, self.encoded)

    def test_bundle_tampering_detected(self):
        result = verify_signed_manifest(self.bundle + b"x", self.encoded, self.store)
        self.assertEqual(result.status, ManifestStatus.PAYLOAD_DIGEST_MISMATCH)

    def test_manifest_metadata_tampering_breaks_signature(self):
        changed = replace(self.signed.manifest, protocol_ref="other-protocol")
        altered = serialize_signed_manifest(replace(self.signed, manifest=changed))
        result = verify_signed_manifest(self.bundle, altered, self.store)
        self.assertEqual(result.status, ManifestStatus.INVALID_SIGNATURE)

    def test_unknown_key_rejected(self):
        result = verify_signed_manifest(self.bundle, self.encoded, ManifestTrustStore(()))
        self.assertEqual(result.status, ManifestStatus.UNKNOWN_KEY)

    def test_revoked_key_rejected(self):
        store = ManifestTrustStore((self.pin,), frozenset({"eval-key-1"}), (("independent-evaluator", 1),))
        self.assertEqual(verify_signed_manifest(self.bundle, self.encoded, store).status, ManifestStatus.REVOKED_KEY)

    def test_stale_epoch_rejected(self):
        store = ManifestTrustStore((self.pin,), current_epochs=(("independent-evaluator", 2),))
        self.assertEqual(verify_signed_manifest(self.bundle, self.encoded, store).status, ManifestStatus.STALE_EPOCH)

    def test_signer_binding_mismatch_rejected(self):
        wrong = replace(self.pin, signer_id="different-actor")
        store = ManifestTrustStore((wrong,), current_epochs=(("different-actor", 1),))
        self.assertEqual(verify_signed_manifest(self.bundle, self.encoded, store).status, ManifestStatus.SIGNER_BINDING_MISMATCH)

    def test_wrong_public_key_fails_signature(self):
        wrong = trusted_signing_key(signer_id="independent-evaluator", key_id="eval-key-1",
                                    private_key=Ed25519PrivateKey.generate())
        store = ManifestTrustStore((wrong,), current_epochs=(("independent-evaluator", 1),))
        self.assertEqual(verify_signed_manifest(self.bundle, self.encoded, store).status, ManifestStatus.INVALID_SIGNATURE)

    def test_duplicate_json_keys_rejected(self):
        bad = b'{"manifest":{},"manifest":{},"signature_hex":"' + b"0"*128 + b'"}'
        with self.assertRaises(ManifestFormatError):
            deserialize_signed_manifest(bad)

    def test_noncanonical_json_rejected(self):
        pretty = json.dumps(json.loads(self.encoded), indent=2).encode()
        with self.assertRaises(ManifestFormatError):
            deserialize_signed_manifest(pretty)

    def test_unknown_manifest_field_rejected(self):
        raw = json.loads(self.encoded)
        raw["manifest"]["unmodeled"] = True
        bad = json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()
        with self.assertRaises(ManifestFormatError):
            deserialize_signed_manifest(bad)

    def test_bad_signature_encoding_rejected(self):
        raw = json.loads(self.encoded)
        raw["signature_hex"] = "z" * 128
        bad = json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()
        with self.assertRaises(ManifestFormatError):
            deserialize_signed_manifest(bad)

    def test_invalid_manifest_returns_invalid_status(self):
        result = verify_signed_manifest(self.bundle, b"not-json", self.store)
        self.assertEqual(result.status, ManifestStatus.INVALID_MANIFEST)

    def test_claimed_timestamp_is_not_trusted_time(self):
        result = verify_signed_manifest(self.bundle, self.encoded, self.store)
        self.assertFalse(result.trusted_timestamp_established)

    def test_signature_does_not_establish_scientific_truth(self):
        result = verify_signed_manifest(self.bundle, self.encoded, self.store)
        self.assertFalse(result.scientific_truth_established)

    def test_signature_does_not_establish_signer_independence(self):
        result = verify_signed_manifest(self.bundle, self.encoded, self.store)
        self.assertFalse(result.signer_independence_established)

    def test_non_timezone_timestamp_rejected(self):
        with self.assertRaises(ManifestFormatError):
            sign_evidence_bundle(
                self.bundle, bundle_schema="schema", signer_id="s", key_id="k",
                key_epoch=1, created_at_claimed_utc="2026-12-06T20:00:00",
                protocol_ref="p", analysis_ref="a", reviewer_ref="r",
                private_key=self.private,
            )

    def test_empty_bundle_rejected(self):
        with self.assertRaises(ValueError):
            sign_evidence_bundle(
                b"", bundle_schema="schema", signer_id="s", key_id="k",
                key_epoch=1, created_at_claimed_utc="2026-12-06T20:00:00Z",
                protocol_ref="p", analysis_ref="a", reviewer_ref="r",
                private_key=self.private,
            )


if __name__ == "__main__":
    unittest.main()
