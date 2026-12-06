import unittest
from dataclasses import replace
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from uiet.asymmetric_identity import *

class AsymmetricIdentityTests(unittest.TestCase):
    def setUp(self):
        self.root=generate_private_key()
        self.store=trust_root(TrustStore(()),issuer_id="root",issuer_public_key_hex=public_key_hex(self.root))
        self.peer_key=generate_private_key()
        self.issued=issue_credential(peer_id="peer-a",key_id="key-1",public_key_hex_value=public_key_hex(self.peer_key),epoch=1,issuer_id="root",issuer_private_key=self.root)
        self.store=register_credential(self.store,self.issued)
    def test_registered_credential_trusted(self):
        self.assertEqual(verify_issued_credential(self.store,self.issued).status,CredentialStatus.TRUSTED)
    def test_unknown_issuer_rejected(self):
        issued=replace(self.issued,credential=replace(self.issued.credential,issuer_id="unknown"))
        self.assertEqual(verify_issued_credential(self.store,issued).status,CredentialStatus.UNKNOWN_ISSUER)
    def test_issuer_signature_tamper_rejected(self):
        issued=replace(self.issued,issuer_signature_hex="0"*128)
        self.assertEqual(verify_issued_credential(self.store,issued).status,CredentialStatus.INVALID_ISSUER_SIGNATURE)
    def test_credential_content_tamper_rejected(self):
        issued=replace(self.issued,credential=replace(self.issued.credential,peer_id="peer-b"))
        self.assertEqual(verify_issued_credential(self.store,issued).status,CredentialStatus.INVALID_ISSUER_SIGNATURE)
    def test_public_key_format_enforced(self):
        with self.assertRaises(ValueError):
            issue_credential(peer_id="p",key_id="k",public_key_hex_value="abc",epoch=1,issuer_id="root",issuer_private_key=self.root)
    def test_epoch_must_be_positive(self):
        with self.assertRaises(ValueError):
            issue_credential(peer_id="p",key_id="k",public_key_hex_value=public_key_hex(self.peer_key),epoch=0,issuer_id="root",issuer_private_key=self.root)
    def test_valid_ed25519_message_signature(self):
        msg=b"uiet peer proof"; sig=self.peer_key.sign(msg).hex()
        self.assertEqual(verify_peer_signature(self.store,peer_id="peer-a",key_id="key-1",message=msg,signature_hex=sig),CredentialStatus.TRUSTED)
    def test_message_tampering_rejected(self):
        sig=self.peer_key.sign(b"original").hex()
        self.assertEqual(verify_peer_signature(self.store,peer_id="peer-a",key_id="key-1",message=b"altered",signature_hex=sig),CredentialStatus.INVALID_CREDENTIAL)
    def test_unknown_peer_key_rejected(self):
        self.assertEqual(verify_peer_signature(self.store,peer_id="other",key_id="key-1",message=b"x",signature_hex=self.peer_key.sign(b"x").hex()),CredentialStatus.INVALID_CREDENTIAL)
    def test_revoked_key_rejected(self):
        revoked=revoke_key(self.store,key_id="key-1")
        self.assertEqual(verify_peer_signature(revoked,peer_id="peer-a",key_id="key-1",message=b"x",signature_hex=self.peer_key.sign(b"x").hex()),CredentialStatus.KEY_REVOKED)
    def test_rotation_requires_old_new_and_issuer_signatures(self):
        new=generate_private_key()
        rotated,statement=rotate_credential(self.store,old_credential=self.issued.credential,old_private_key=self.peer_key,new_key_id="key-2",new_private_key=new,issuer_private_key=self.root)
        self.assertTrue(verify_rotation(statement,old_credential=self.issued.credential,trust_store=self.store))
        self.assertEqual(dict(rotated.current_epochs)["peer-a"],2)
    def test_rotation_tamper_rejected(self):
        new=generate_private_key()
        _,statement=rotate_credential(self.store,old_credential=self.issued.credential,old_private_key=self.peer_key,new_key_id="key-2",new_private_key=new,issuer_private_key=self.root)
        self.assertFalse(verify_rotation(replace(statement,new_key_id="evil"),old_credential=self.issued.credential,trust_store=self.store))
    def test_rotation_wrong_old_private_key_rejected(self):
        with self.assertRaises(ValueError):
            rotate_credential(self.store,old_credential=self.issued.credential,old_private_key=generate_private_key(),new_key_id="key-2",new_private_key=generate_private_key(),issuer_private_key=self.root)
    def test_stale_epoch_credential_rejected(self):
        new=generate_private_key()
        rotated,_=rotate_credential(self.store,old_credential=self.issued.credential,old_private_key=self.peer_key,new_key_id="key-2",new_private_key=new,issuer_private_key=self.root)
        self.assertEqual(verify_issued_credential(rotated,self.issued).status,CredentialStatus.STALE_EPOCH)
    def test_trust_root_cannot_be_silently_replaced(self):
        with self.assertRaises(ValueError):
            trust_root(self.store,issuer_id="root",issuer_public_key_hex=public_key_hex(generate_private_key()))

    def test_rotation_rejects_unprovisioned_issuer_private_key(self):
        with self.assertRaises(ValueError):
            rotate_credential(self.store,old_credential=self.issued.credential,old_private_key=self.peer_key,new_key_id="key-x",new_private_key=generate_private_key(),issuer_private_key=generate_private_key())
    def test_rotation_rejects_existing_key_id(self):
        with self.assertRaises(ValueError):
            rotate_credential(self.store,old_credential=self.issued.credential,old_private_key=self.peer_key,new_key_id="key-1",new_private_key=generate_private_key(),issuer_private_key=self.root)

if __name__=="__main__": unittest.main()
