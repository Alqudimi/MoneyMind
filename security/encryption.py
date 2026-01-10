import os
from cryptography.fernet import Fernet
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

class EncryptionManager:
    def __init__(self):
        self.key = os.getenv("ENCRYPTION_KEY")
        try:
            if not self.key or len(self.key) < 32:
                self.key = Fernet.generate_key().decode()
            self.cipher_suite = Fernet(self.key.encode())
        except Exception:
            self.key = Fernet.generate_key().decode()
            self.cipher_suite = Fernet(self.key.encode())

    def encrypt(self, data: str) -> str:
        return self.cipher_suite.encrypt(data.encode()).decode()

    def decrypt(self, encrypted_data: str) -> str:
        return self.cipher_suite.decrypt(encrypted_data.encode()).decode()
