"""Authenticator-app codes (TOTP, RFC 6238) plus one-time backup codes."""
import base64
import hashlib
import hmac
import secrets
import struct
import time
from urllib.parse import quote

import segno

STEP_SECONDS = 30
DIGITS = 6


def new_secret():
    return base64.b32encode(secrets.token_bytes(20)).decode().rstrip("=")


def _code_at(secret, step):
    key = base64.b32decode(secret + "=" * (-len(secret) % 8))
    digest = hmac.new(key, struct.pack(">Q", step), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    number = struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return str(number % (10 ** DIGITS)).zfill(DIGITS)


def current_step(now=None):
    return int((now or time.time()) // STEP_SECONDS)


def matching_step(secret, code, now=None, drift=1):
    """Return the time step the code belongs to, or None. Allows +-30s clock drift."""
    code = (code or "").strip().replace(" ", "")
    if not code.isdigit() or len(code) != DIGITS:
        return None
    step = current_step(now)
    for candidate in range(step - drift, step + drift + 1):
        if hmac.compare_digest(_code_at(secret, candidate), code):
            return candidate
    return None


def setup_link(secret, account_email, issuer="Tarmeem"):
    label = quote(f"{issuer}:{account_email}")
    return f"otpauth://totp/{label}?secret={secret}&issuer={quote(issuer)}&digits={DIGITS}&period={STEP_SECONDS}"


def qr_svg(link):
    return segno.make(link, error="m").svg_data_uri(scale=5, dark="#e6e9ef", light="#0f131a", border=2)


def new_backup_codes(count=8):
    codes = [f"{secrets.token_hex(2)}-{secrets.token_hex(2)}" for _ in range(count)]
    return codes, [hash_backup_code(code) for code in codes]


def hash_backup_code(code):
    return hashlib.sha256(code.strip().lower().encode()).hexdigest()
