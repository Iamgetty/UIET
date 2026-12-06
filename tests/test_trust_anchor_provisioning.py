import json
import unittest
from dataclasses import replace

from uiet.asymmetric_identity import generate_private_key, public_key_hex
from uiet.detached_evidence_manifest import ManifestTrustStore
from uiet.trust_root_lifecycle import (
    RootTransitionKind, TrustRootHistory, TrustRootPolicy,
    append_root_transition, create_root_transition,
)
from uiet.trust_anchor_provisioning import (
    SCHEMA, TrustExportError, TrustProvisioningStatus,
    compare_provisioned_histories, deserialize_trust_history, genesis_digest,
    manifest_trust_store_from_provisioned_history, provision_trust_history,
    serialize_trust_history,
)


def keyset(prefix, count):
    pairs = [(f"{prefix}-{i}", generate_private_key()) for i in range(count)]
    return tuple((name, public_key_hex(key)) for name, key in pairs), dict(pairs)


class TrustAnchorProvisioningTests(unittest.TestCase):
    def setUp(self):
        self.roots, self.root_private = keyset("root", 3)
        self.recovery, self.recovery_private = keyset("recovery", 3)
        self.policy = TrustRootPolicy("authority", 1, self.roots, 2,
                                      self.recovery, 2)
        self.history = TrustRootHistory(self.policy)
        self.pin = genesis_digest(self.policy)

    def rotate(self, history=None, prefix="next"):
        history = history or self.history
        roots, private = keyset(prefix, 3)
        recovery, _ = keyset(prefix + "-recovery", 3)
        transition = create_root_transition(
            history, kind=RootTransitionKind.ROTATION,
            new_root_keys=roots, new_root_threshold=2,
            new_recovery_keys=recovery, new_recovery_threshold=2,
            signers=dict(list(self.root_private.items())[:2]),
        )
        return append_root_transition(history, transition)

    def provision(self, history=None, pin=None):
        data = serialize_trust_history(history or self.history)
        return provision_trust_history(
            data, externally_pinned_genesis_sha256=self.pin if pin is None else pin
        )

    def test_genesis_export_round_trip(self):
        encoded = serialize_trust_history(self.history)
        self.assertEqual(deserialize_trust_history(encoded), self.history)

    def test_history_with_rotation_round_trips(self):
        history = self.rotate()
        self.assertEqual(deserialize_trust_history(serialize_trust_history(history)), history)

    def test_canonical_export_is_deterministic(self):
        self.assertEqual(serialize_trust_history(self.history),
                         serialize_trust_history(self.history))

    def test_provision_requires_external_pin(self):
        result = provision_trust_history(
            serialize_trust_history(self.history), externally_pinned_genesis_sha256=None
        )
        self.assertEqual(result.status, TrustProvisioningStatus.PIN_MISMATCH)
        self.assertIsNone(result.history)

    def test_wrong_genesis_pin_rejected(self):
        result = self.provision(pin="f" * 64)
        self.assertEqual(result.status, TrustProvisioningStatus.PIN_MISMATCH)
        self.assertIsNone(result.history)

    def test_valid_external_pin_accepts_genesis(self):
        result = self.provision()
        self.assertEqual(result.status, TrustProvisioningStatus.TRUSTED)
        self.assertEqual(result.genesis_sha256, self.pin)

    def test_valid_external_pin_accepts_governed_rotation(self):
        history = self.rotate()
        result = self.provision(history)
        self.assertEqual(result.status, TrustProvisioningStatus.TRUSTED)
        self.assertEqual(result.history, history)

    def test_tampered_transition_signature_fails_history_validation(self):
        history = self.rotate()
        raw = json.loads(serialize_trust_history(history))
        raw["transitions"][0]["signatures"] = raw["transitions"][0]["signatures"][:1]
        tampered = json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()
        result = provision_trust_history(
            tampered, externally_pinned_genesis_sha256=self.pin
        )
        self.assertEqual(result.status, TrustProvisioningStatus.INVALID_HISTORY)

    def test_altered_transition_payload_fails_history_validation(self):
        history = self.rotate()
        raw = json.loads(serialize_trust_history(history))
        raw["transitions"][0]["new_root_threshold"] = 1
        tampered = json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()
        result = provision_trust_history(
            tampered, externally_pinned_genesis_sha256=self.pin
        )
        self.assertEqual(result.status, TrustProvisioningStatus.INVALID_HISTORY)

    def test_manifest_store_uses_only_current_governed_root_epoch(self):
        history = self.rotate()
        result = self.provision(history)
        store = manifest_trust_store_from_provisioned_history(result)
        self.assertIsInstance(store, ManifestTrustStore)
        self.assertEqual({key.key_id for key in store.keys},
                         {key_id for key_id, _ in history.current_policy.root_keys})
        self.assertTrue(all(key.epoch == 2 for key in store.keys))
        self.assertEqual(dict(store.current_epochs)["authority"], 2)

    def test_unprovisioned_history_cannot_create_manifest_store(self):
        rejected = self.provision(pin="0" * 64)
        with self.assertRaises(ValueError):
            manifest_trust_store_from_provisioned_history(rejected)

    def test_historical_root_is_not_in_current_manifest_store(self):
        history = self.rotate()
        store = manifest_trust_store_from_provisioned_history(self.provision(history))
        self.assertNotIn("root-0", {key.key_id for key in store.keys})

    def test_duplicate_json_keys_rejected(self):
        raw = serialize_trust_history(self.history).decode()
        duplicate = raw.replace('"schema":', '"schema":"duplicate","schema":', 1)
        with self.assertRaises(TrustExportError):
            deserialize_trust_history(duplicate.encode())

    def test_noncanonical_key_order_rejected(self):
        raw = json.loads(serialize_trust_history(self.history))
        noncanonical = json.dumps(raw, indent=2).encode()
        with self.assertRaises(TrustExportError):
            deserialize_trust_history(noncanonical)

    def test_unknown_schema_rejected(self):
        raw = json.loads(serialize_trust_history(self.history))
        raw["schema"] = "uiet.unknown.v9"
        result = provision_trust_history(
            json.dumps(raw, sort_keys=True, separators=(",", ":")).encode(),
            externally_pinned_genesis_sha256=self.pin,
        )
        self.assertEqual(result.status, TrustProvisioningStatus.INVALID_SCHEMA)

    def test_invalid_utf8_rejected(self):
        result = provision_trust_history(
            b"\xff", externally_pinned_genesis_sha256=self.pin
        )
        self.assertEqual(result.status, TrustProvisioningStatus.INVALID_ENCODING)

    def test_empty_and_oversized_exports_rejected(self):
        for data in (b"", b"x" * (4 * 1024 * 1024 + 1)):
            with self.assertRaises(TrustExportError):
                deserialize_trust_history(data)

    def test_fork_comparison_does_not_choose_a_winner(self):
        left = self.rotate(prefix="left")
        # Construct a second valid rotation at the same sequence from the same genesis.
        roots, _ = keyset("right", 3)
        recovery, _ = keyset("right-recovery", 3)
        transition = create_root_transition(
            self.history, kind=RootTransitionKind.ROTATION,
            new_root_keys=roots, new_root_threshold=2,
            new_recovery_keys=recovery, new_recovery_threshold=2,
            signers=dict(list(self.root_private.items())[:2]),
        )
        right = append_root_transition(self.history, transition)
        comparison = compare_provisioned_histories(self.provision(left), self.provision(right))
        self.assertEqual(comparison.status.value, "FORK_CONFIRMED")
        self.assertFalse(comparison.winner_selected)

    def test_different_genesis_pin_cannot_be_substituted(self):
        other_roots, _ = keyset("other-root", 3)
        other_recovery, _ = keyset("other-recovery", 3)
        other = TrustRootPolicy("authority", 1, other_roots, 2, other_recovery, 2)
        result = provision_trust_history(
            serialize_trust_history(TrustRootHistory(other)),
            externally_pinned_genesis_sha256=self.pin,
        )
        self.assertEqual(result.status, TrustProvisioningStatus.PIN_MISMATCH)


if __name__ == "__main__":
    unittest.main()
