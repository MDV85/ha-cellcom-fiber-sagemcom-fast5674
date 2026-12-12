"""Login hashing used by the Sagemcom REST web interface.

Re-implementation of the router's own JavaScript (createSession):
    crypted  = sha512_crypt(password, salt)          # "$6$<salt>$<hash>"
    ha1      = sha512_hex(f"{login}:{nonce}:{crypted[3:]}")
    auth_key = sha512_hex(f"{ha1}:0:{cnonce}")
"""

from __future__ import annotations

import hashlib
import secrets

_ITOA64 = "./0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
_PERM = (
    42, 21, 0, 1, 43, 22, 23, 2, 44, 45, 24, 3, 4, 46, 25, 26,
    5, 47, 48, 27, 6, 7, 49, 28, 29, 8, 50, 51, 30, 9, 10, 52,
    31, 32, 11, 53, 54, 33, 12, 13, 55, 34, 35, 14, 56, 57, 36, 15,
    16, 58, 37, 38, 17, 59, 60, 39, 18, 19, 61, 40, 41, 20, 62, 63,
)


def _sha(data: bytes) -> bytes:
    return hashlib.sha512(data).digest()


def _repeat(digest: bytes, length: int) -> bytes:
    return digest * (length // 64) + digest[: length % 64]


def sha512_crypt(password: bytes, salt: str, rounds: int = 5000) -> str:
    """Standard SHA-512 crypt ($6$), as used by the router web UI."""
    salt_b = salt.encode("utf-8")[:16]
    pwd = password

    digest_b = _sha(pwd + salt_b + pwd)
    ctx = pwd + salt_b + _repeat(digest_b, len(pwd))
    i = len(pwd)
    while i > 0:
        ctx += digest_b if i & 1 else pwd
        i >>= 1
    digest_a = _sha(ctx)

    dp = _repeat(_sha(pwd * len(pwd)), len(pwd))
    ds = _repeat(_sha(salt_b * (16 + digest_a[0])), len(salt_b))

    c = digest_a
    for r in range(rounds):
        x = dp if r & 1 else c
        if r % 3:
            x += ds
        if r % 7:
            x += dp
        x += c if r & 1 else dp
        c = _sha(x)

    out = []
    for k in range(0, 63, 3):
        v = c[_PERM[k]] | (c[_PERM[k + 1]] << 8) | (c[_PERM[k + 2]] << 16)
        for _ in range(4):
            out.append(_ITOA64[v & 63])
            v >>= 6
    v = c[_PERM[63]]
    out.append(_ITOA64[v & 63])
    out.append(_ITOA64[(v >> 6) & 63])
    return f"$6${salt}${''.join(out)}"


def _sha512_hex(text: str) -> str:
    return hashlib.sha512(text.encode("utf-8")).hexdigest()


def make_cnonce() -> str:
    """19-digit client nonce, like the web UI."""
    return f"{secrets.randbelow(10**19):019d}"


def make_auth_key(login: str, password: str, nonce: str, salt: str, cnonce: str) -> str:
    """Compute the auth_key sent to /api/v1/login."""
    crypted = sha512_crypt(password.encode("utf-8"), salt)
    ha1 = _sha512_hex(f"{login}:{nonce}:{crypted[3:]}")
    return _sha512_hex(f"{ha1}:0:{cnonce}")
