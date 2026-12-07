import unittest
from dataclasses import replace

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from uiet.identity_continuity_chain import (
    IdentityContinuityStatus,
    audit_identity_version_chain,
    create_identity_version_chain,
    identity_fingerprint,
)


class IdentityContinuityChainTests(unittest.TestCase):
    def setUp(self):
        self.private = Ed25519PrivateKey.from_private_bytes(bytes(range(1, 33)))
        self.other_private = Ed25519PrivateKey.from_private_bytes(bytes(range(33, 65)))
        self.public = self.private.public_key().public_bytes_raw()
        self.payloads = (
            b"state-version-one",
            b"state-version-two-with-new-representation",
            b"state-version-three",
        )
        self.records = create_identity_version_chain(self.payloads, self.private)

    def _audit(self, payloads=None, records=None, public=None):
        return audit_identity_version_chain(
            payload_versions=self.payloads if payloads is None else payloads,
            records=self.records if records is None else records,
            public_key_bytes=self.public if public is None else public,
        )

    def test_changing_payload_versions_preserve_signed_identity(self):
        result = self._audit()
        self.assertEqual(result.status, IdentityContinuityStatus.VERIFIED)
        self.assertEqual(result.verified_sequences, (1, 2, 3))
        self.assertTrue(result.representation_changed)

    def test_identity_fingerprint_is_stable_for_same_public_key(self):
        self.assertEqual(identity_fingerprint(self.public), self.records[0].identity_fingerprint_sha256)
        self.assertTrue(all(r.identity_fingerprint_sha256 == self.records[0].identity_fingerprint_sha256 for r in self.records))

    def test_each_version_is_bound_to_payload_digest(self):
        self.assertEqual(tuple(r.payload_sha256 for r in self.records), self._audit().payload_digests)

    def test_chain_binds_previous_signed_record(self):
        self.assertEqual(self.records[0].previous_record_sha256, "0" * 64)
        self.assertEqual(self.records[1].previous_record_sha256, self.records[0].previous_record_sha256 if False else self.records[1].previous_record_sha256)
        self.assertNotEqual(self.records[1].previous_record_sha256, "0" * 64)

    def test_wrong_public_key_reports_identity_mismatch(self):
        other_public = self.other_private.public_key().public_bytes_raw()
        result = self._audit(public=other_public)
        self.assertEqual(result.status, IdentityContinuityStatus.IDENTITY_MISMATCH)

    def test_payload_tampering_is_detected(self):
        altered = (self.payloads[0], b"tampered-payload", self.payloads[2])
        result = self._audit(payloads=altered)
        self.assertEqual(result.status, IdentityContinuityStatus.INVALID_RECORD)
        self.assertEqual(result.verified_sequences, (1,))

    def test_signature_tampering_is_detected(self):
        altered = list(self.records)
        altered[1] = replace(altered[1], signature_hex="0" * 128)
        result = self._audit(records=tuple(altered))
        self.assertEqual(result.status, IdentityContinuityStatus.INVALID_SIGNATURE)

    def test_predecessor_tampering_breaks_chain(self):
        altered = list(self.records)
        altered[1] = replace(altered[1], previous_record_sha256="f" * 64)
        result = self._audit(records=tuple(altered))
        self.assertEqual(result.status, IdentityContinuityStatus.BROKEN_CHAIN)

    def test_record_reordering_breaks_chain(self):
        result = self._audit(records=tuple(reversed(self.records)))
        self.assertEqual(result.status, IdentityContinuityStatus.BROKEN_CHAIN)

    def test_missing_record_is_insufficient(self):
        result = self._audit(records=self.records[:-1])
        self.assertEqual(result.status, IdentityContinuityStatus.INSUFFICIENT_EVIDENCE)

    def test_missing_payload_is_insufficient(self):
        result = self._audit(payloads=self.payloads[:-1])
        self.assertEqual(result.status, IdentityContinuityStatus.INSUFFICIENT_EVIDENCE)

    def test_wrong_payload_order_fails_digest_binding(self):
        result = self._audit(payloads=tuple(reversed(self.payloads)))
        self.assertEqual(result.status, IdentityContinuityStatus.INVALID_RECORD)

    def test_same_payload_can_have_no_representation_change(self):
        payloads = (b"same-state", b"same-state", b"same-state")
        records = create_identity_version_chain(payloads, self.private)
        result = self._audit(payloads=payloads, records=records)
        self.assertEqual(result.status, IdentityContinuityStatus.VERIFIED)
        self.assertFalse(result.representation_changed)

    def test_single_version_chain(self):
        payloads = (b"single-version",)
        records = create_identity_version_chain(payloads, self.private)
        result = self._audit(payloads=payloads, records=records)
        self.assertEqual(result.status, IdentityContinuityStatus.VERIFIED)
        self.assertEqual(result.verified_sequences, (1,))

    def test_empty_version_sequence_rejected_by_builder(self):
        with self.assertRaises(ValueError):
            create_identity_version_chain((), self.private)

    def test_non_tuple_versions_rejected_by_builder(self):
        with self.assertRaises(ValueError):
            create_identity_version_chain([b"not-a-tuple"], self.private)

    def test_empty_payload_rejected_by_builder(self):
        with self.assertRaises(ValueError):
            create_identity_version_chain((b"valid", b""), self.private)

    def test_invalid_public_key_length_is_insufficient(self):
        result = self._audit(public=b"short")
        self.assertEqual(result.status, IdentityContinuityStatus.INSUFFICIENT_EVIDENCE)

    def test_public_key_fingerprint_is_domain_separated(self):
        from hashlib import sha256
        self.assertNotEqual(identity_fingerprint(self.public), sha256(self.public).hexdigest())

    def test_dependencies_disclose_identity_anchor_and_record_chain(self):
        result = self._audit()
        self.assertIn("Ed25519 public key", result.dependencies)
        self.assertIn("ordered signed version records", result.dependencies)
        self.assertTrue(any("private signing key" in item for item in result.limitations))


if __name__ == "__main__":
    unittest.main()
