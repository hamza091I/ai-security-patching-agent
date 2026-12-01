"""Encrypt secrets we must store (OAuth tokens, 2FA secrets).

Set FIELD_ENCRYPTION_KEYS to one or more Fernet keys, newest first:
    python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
Old keys keep decrypting while new data uses the first key, so keys can be
rotated without downtime. Without it we derive a key from SECRET_KEY (dev only).
"""
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken, MultiFernet
from django.conf import settings

from core_project.env import env_list


def _fernet():
    keys = [Fernet(key.encode()) for key in env_list("FIELD_ENCRYPTION_KEYS")]
    if not keys:
        keys = [Fernet(base64.urlsafe_b64encode(hashlib.sha256(settings.SECRET_KEY.encode("utf-8")).digest()))]
    return MultiFernet(keys)


def encrypt_token(value):
    if not value:
        return ""
    return _fernet().encrypt(value.encode("utf-8")).decode("ascii")


def decrypt_token(value):
    if not value:
        return ""
    try:
        return _fernet().decrypt(value.encode("ascii")).decode("utf-8")
    except (InvalidToken, ValueError, UnicodeError):
        return ""
