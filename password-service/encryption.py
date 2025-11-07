import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class EncryptionManager:
    def __init__(self, master_password: str = "default-master-password"):
        self.master_password = master_password.encode()
        self.salt = b"fixed-salt-for-demo"

    def _get_key(self) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.master_password))
        return key

    def encrypt_password(self, password: str) -> str:
        fernet = Fernet(self._get_key())
        encrypted = fernet.encrypt(password.encode())
        return encrypted.decode()

    def decrypt_password(self, encrypted_password: str) -> str:
        fernet = Fernet(self._get_key())
        decrypted = fernet.decrypt(encrypted_password.encode())
        return decrypted.decode()