import pytest
from security.encryption import EncryptionManager

def test_encryption_decryption():
    manager = EncryptionManager()
    original_text = "Secret Financial Data"
    encrypted_text = manager.encrypt(original_text)
    assert encrypted_text != original_text
    
    decrypted_text = manager.decrypt(encrypted_text)
    assert decrypted_text == original_text

def test_empty_encryption():
    manager = EncryptionManager()
    original_text = ""
    encrypted_text = manager.encrypt(original_text)
    decrypted_text = manager.decrypt(encrypted_text)
    assert decrypted_text == original_text
