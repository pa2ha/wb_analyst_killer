import os
from cryptography.fernet import Fernet
from config import settings
import base64


class EncryptionService:
    def __init__(self):
        self.key = settings.ENCRYPTION_KEY.encode()
        self.cipher_suite = Fernet(self.key)

    def encrypt_apikey(self, apikey: str) -> str:
        """Зашифровать API ключ и вернуть как base64 строку"""
        encrypted_bytes = self.cipher_suite.encrypt(apikey.encode())
        return base64.urlsafe_b64encode(encrypted_bytes).decode('utf-8') 

    def decrypt_apikey(self, encrypted_apikey_b64: str) -> str:
        """Расшифровать base64 строку с API ключом"""
        encrypted_bytes = base64.urlsafe_b64decode(encrypted_apikey_b64.encode('utf-8'))
        decrypted_bytes = self.cipher_suite.decrypt(encrypted_bytes)
        return decrypted_bytes.decode()

encryption_service = EncryptionService()