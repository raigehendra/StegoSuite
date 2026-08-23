"""
AES-256-GCM encryption for the message payload before it gets embedded.
Password -> key via PBKDF2. GCM gives us confidentiality + integrity
(wrong password -> decrypt fails loudly instead of returning garbage).
"""
import os
import struct
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

_SALT = b"stego-app-fixed-salt-v1"  # fixed salt: fine here since key is per-password, not per-user-db
_KDF_ITERATIONS = 200_000
_NONCE_LEN = 12
_HEADER_LEN = 4  # uint32 payload length prefix


def _derive_key(password: str) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=_SALT,
        iterations=_KDF_ITERATIONS,
    )
    return kdf.derive(password.encode("utf-8"))


def aes_encrypt(message: str, password: str) -> bytes:
    """Returns: 4-byte big-endian length prefix + nonce(12) + ciphertext+tag."""
    key = _derive_key(password)
    aesgcm = AESGCM(key)
    nonce = os.urandom(_NONCE_LEN)
    ciphertext = aesgcm.encrypt(nonce, message.encode("utf-8"), None)
    payload = nonce + ciphertext
    return struct.pack(">I", len(payload)) + payload


def header_length() -> int:
    return _HEADER_LEN


def parse_header(header_bytes: bytes) -> int:
    """Given the first 4 bytes, return the payload length that follows."""
    (length,) = struct.unpack(">I", header_bytes)
    return length


def aes_decrypt(blob: bytes, password: str) -> str:
    """blob = payload only (nonce + ciphertext+tag), WITHOUT the 4-byte header."""
    if len(blob) < _NONCE_LEN:
        raise ValueError("Corrupt or truncated data.")
    nonce, ciphertext = blob[:_NONCE_LEN], blob[_NONCE_LEN:]
    key = _derive_key(password)
    aesgcm = AESGCM(key)
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)  # raises InvalidTag on wrong password
    return plaintext.decode("utf-8")