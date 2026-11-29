"""Optional deployment-provided encryption. The judged runtime imports no cipher.

Encrypted files fail closed unless their deployment has registered a provider.
Providers authenticate the relative filename as well as the bytes.
"""
from pathlib import Path

MAGIC = b"LLENC1\0"
_providers = {}


def register(root, encrypt, decrypt):
    _providers[Path(root).resolve()] = (encrypt, decrypt)


def _provider(path):
    path = Path(path).resolve()
    for root in sorted(_providers, key=lambda p: len(p.parts), reverse=True):
        if path.is_relative_to(root):
            return _providers[root], path.relative_to(root).as_posix().encode()
    return None, None


def encode(path, data):
    provider, name = _provider(path)
    return MAGIC + provider[0](data, name) if provider else data


def decode(path, data):
    if not data.startswith(MAGIC):
        provider, _ = _provider(path)
        if provider:
            raise ValueError("plaintext file in encrypted deployment")
        return data
    provider, name = _provider(path)
    if not provider:
        raise ValueError("encrypted storage requires the deployment key provider")
    try:
        return provider[1](data[len(MAGIC):], name)
    except Exception:
        raise ValueError("encrypted storage authentication failed") from None
