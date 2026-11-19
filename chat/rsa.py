"""
Textbook RSA with small keys (learning project, NOT secure).

    n = p * q                 p, q two different primes
    phi = (p - 1) * (q - 1)
    e = 65537                 needs gcd(e, phi) == 1
    d = e^-1 mod phi          i.e. (e * d) % phi == 1

    public key  (n, e)   ->  encrypt: c = m^e mod n
    private key (n, d)   ->  decrypt: m = c^d mod n

The XOR key is sent byte by byte: each byte (0..255) is one RSA block,
so n must be > 255. Small n on purpose: Eve will factor it with Shor.
"""

from __future__ import annotations  # lets "list[int]" work on Python 3.8 too

import math
import secrets

E = 65537  # the usual public exponent: a prime, and 65537 = 2^16 + 1 (fast pow)

_rng = secrets.SystemRandom()  # cryptographic randomness (not the predictable "random")


def is_prime(x: int) -> bool:
    """Trial division: try every divisor from 2 up to sqrt(x).

    Example: 91 -> try 2..9 -> 91 = 7 * 13 -> False.   97 -> nothing divides -> True.
    """
    if x < 2:
        return False
    i = 2
    while i * i <= x:  # same as i <= sqrt(x), without floats
        if x % i == 0:
            return False
        i += 1
    return True


def random_prime(low: int, high: int) -> int:
    """A random prime between low and high."""
    while True:
        x = _rng.randint(low, high)
        if is_prime(x):
            return x


def generate_keypair() -> tuple[tuple[int, int], tuple[int, int]]:
    """Return (public, private) = ((n, e), (n, d)).

    p and q are between 17 and 251, so n = p * q is always > 255.
    Example: p = 29, q = 31 -> n = 899, phi = 840, d = 593.
    """
    while True:
        p = random_prime(17, 251)
        q = random_prime(17, 251)
        if p == q:                     # n = p^2 would be trivial to factor
            continue
        n = p * q
        if not (255 < n < 4096):       # This is for experimental purposes and not to exceed > ~1GB RAM
            continue
        phi = (p - 1) * (q - 1)
        if math.gcd(E, phi) != 1:      # no inverse d exists
            continue
        d = pow(E, -1, phi)            # extended Euclid: (E * d) % phi == 1
        return (n, E), (n, d)


def encrypt(m: int, n: int, e: int) -> int:
    """c = m^e mod n.   Example: encrypt(4, 33, 3) = 64 mod 33 = 31."""
    return pow(m, e, n)


def decrypt(c: int, n: int, d: int) -> int:
    """m = c^d mod n.   Example: decrypt(31, 33, 7) = 31^7 mod 33 = 4."""
    return pow(c, d, n)


def encrypt_key(key: bytes, n: int, e: int) -> list[int]:
    """Encrypt the XOR key byte by byte: b"\\x41\\xc8" -> [65^e mod n, 200^e mod n]."""
    return [encrypt(b, n, e) for b in key]  # iterating over bytes gives ints 0..255


def decrypt_key(blocks: list[int], n: int, d: int) -> bytes:
    """Decrypt each number back to one byte, then glue the bytes together."""
    return bytes(decrypt(c, n, d) for c in blocks)


if __name__ == "__main__":
    # B runs this ONCE:  python chat/rsa.py
    # It writes the two keys next to this file (chat/), whatever folder you run it from.
    from pathlib import Path

    folder = Path(__file__).parent
    (n, e), (_, d) = generate_keypair()
    (folder / "public.txt").write_text(f"{n} {e}\n")   # give this file to A
    (folder / "private.txt").write_text(f"{n} {d}\n")  # never leaves B, never on GitHub
    print(f"public key  (n, e) = ({n}, {e})  -> chat/public.txt")
    print(f"private key (n, d) = ({n}, {d})  -> chat/private.txt")