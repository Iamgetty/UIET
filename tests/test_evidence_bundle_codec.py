import json
import unittest
from hashlib import sha256

from uiet.evidence_bundle_codec import (
    SCHEMA, EvidenceBundleFormatError, deserialize_evidence_bundle,
    serialize_evidence_bundle, verify_evidence_bundle,
)
from test_experiment_evidence import valid_bundle


class EvidenceBundleCodecTests(unittest.TestCase):
    def setUp(self):
        self.bundle = valid_bundle()
        self.payload = serialize_evidence_bundle(self.bundle)

    def test_round_trip_preserves_bundle(self):
        self.assertEqual(deserialize_evidence_bundle(self.payload), self.bundle)

    def test_serialization_is_deterministic(self):
        self.assertEqual(self.payload, serialize_evidence_bundle(self.bundle))

    def test_envelope_has_versioned_schema(self):
        envelope = json.loads(self.payload)
        self.assertEqual(envelope["schema"], SCHEMA)

    def test_verifier_recomputes_exact_payload_digest(self):
        result = verify_evidence_bundle(self.payload)
        self.assertTrue(result.valid)
        self.assertEqual(result.payload_sha256, sha256(self.payload).hexdigest())

    def test_valid_bundle_never_authorizes_primary_trial(self):
        result = verify_evidence_bundle(self.payload)
        self.assertFalse(result.primary_trial_authorized)
        self.assertFalse(result.scientific_truth_established)

    def test_tampered_payload_digest_is_recomputed_and_audit_flags_bad_response(self):
        altered = self.payload.replace(b"BLUE", b"BLUX", 1)
        result = verify_evidence_bundle(altered)
        self.assertTrue(result.valid)  # Canonical/schema-valid, but not evidence-valid.
        self.assertNotEqual(result.payload_sha256, sha256(self.payload).hexdigest())
        self.assertTrue(any("Response must be BLUE, RED, or ABSTAIN" in item for item in result.blockers))

    def test_noncanonical_whitespace_is_rejected(self):
        spaced = json.dumps(json.loads(self.payload), indent=2).encode()
        self.assertFalse(verify_evidence_bundle(spaced).valid)

    def test_noncanonical_key_order_is_rejected(self):
        envelope = json.loads(self.payload)
        noncanonical = (
            b'{"schema":' + json.dumps(envelope["schema"]).encode()
            + b',"bundle":' + json.dumps(envelope["bundle"], ensure_ascii=False, separators=(",", ":")).encode()
            + b'}'
        )
        self.assertFalse(verify_evidence_bundle(noncanonical).valid)

    def test_duplicate_json_keys_are_rejected(self):
        duplicate = b'{"schema":"' + SCHEMA.encode() + b'","schema":"' + SCHEMA.encode() + b'","bundle":{}}'
        with self.assertRaises(EvidenceBundleFormatError):
            deserialize_evidence_bundle(duplicate)

    def test_unknown_schema_is_rejected(self):
        bad = self.payload.replace(SCHEMA.encode(), b"uiet.unknown.v9", 1)
        self.assertFalse(verify_evidence_bundle(bad).valid)

    def test_unknown_bundle_field_is_rejected(self):
        envelope = json.loads(self.payload)
        envelope["bundle"]["unexpected"] = "value"
        self.assertFalse(verify_evidence_bundle(json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode()).valid)

    def test_missing_bundle_field_is_rejected(self):
        envelope = json.loads(self.payload)
        del envelope["bundle"]["trials"]
        self.assertFalse(verify_evidence_bundle(json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode()).valid)

    def test_unknown_enum_value_is_rejected(self):
        envelope = json.loads(self.payload)
        envelope["bundle"]["artifacts"][0]["kind"] = "MAGIC"
        bad = json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode()
        self.assertFalse(verify_evidence_bundle(bad).valid)

    def test_boolean_is_not_accepted_as_sequence_integer(self):
        envelope = json.loads(self.payload)
        envelope["bundle"]["artifacts"][0]["created_sequence"] = True
        bad = json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode()
        self.assertFalse(verify_evidence_bundle(bad).valid)

    def test_timezone_and_evidence_semantics_survive_round_trip(self):
        decoded = deserialize_evidence_bundle(self.payload)
        self.assertEqual(decoded.trials[0].response, "BLUE")
        self.assertEqual(decoded.key_reveal_at_utc, self.bundle.key_reveal_at_utc)

    def test_invalid_utf8_is_rejected(self):
        self.assertFalse(verify_evidence_bundle(b"\xff").valid)

    def test_non_bytes_input_is_rejected(self):
        with self.assertRaises(EvidenceBundleFormatError):
            deserialize_evidence_bundle("not bytes")

    def test_empty_payload_is_rejected(self):
        self.assertFalse(verify_evidence_bundle(b"").valid)

    def test_duplicate_identity_remains_audit_blocker_after_round_trip(self):
        from dataclasses import replace
        second = replace(self.bundle.trials[0], trial_ref="trial-2", query_ref="query-2")
        duplicated = replace(self.bundle, trials=self.bundle.trials + (second,))
        result = verify_evidence_bundle(serialize_evidence_bundle(duplicated))
        self.assertTrue(result.valid)
        self.assertTrue(any("Identity token reused" in item for item in result.blockers))

    def test_untrusted_external_anchor_is_not_promoted_to_authenticity(self):
        result = verify_evidence_bundle(self.payload)
        self.assertTrue(any("External anchor" in item for item in result.warnings))
        self.assertFalse(result.scientific_truth_established)

    def test_bundle_size_limit_is_enforced(self):
        with self.assertRaises(EvidenceBundleFormatError):
            deserialize_evidence_bundle(b" " * (16 * 1024 * 1024 + 1))


if __name__ == "__main__":
    unittest.main()
