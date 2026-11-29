"""Configure live-file encryption with an OS-wrapped random key before creating state."""
import os
from pathlib import Path

from tools import keystore
from t4.persistence import register


def configure(root, *, create=False):
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
    from t4.node.state import atomic_write
    root = Path(root).resolve()
    key_file = root / "live-key.wrapped"
    if not keystore.available():
        raise OSError("live encryption needs an OS keystore")
    if key_file.exists():
        key = keystore.unwrap(key_file.read_bytes())
    elif create:
        key = os.urandom(32)
        atomic_write(key_file, keystore.wrap(key))
    else:
        raise OSError("live encryption key is missing")
    cipher = ChaCha20Poly1305(key)
    def encrypt(data, name):
        nonce = os.urandom(12)
        return nonce + cipher.encrypt(nonce, data, name)
    def decrypt(data, name):
        return cipher.decrypt(data[:12], data[12:], name)
    register(root, encrypt, decrypt)
