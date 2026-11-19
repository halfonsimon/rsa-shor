"""
Textbook RSA with small, adjustable key sizes (learning project, NOT secure).

    n = p * q                 p, q two different primes
    phi = (p - 1) * (q - 1)
    e = 65537                 needs gcd(e, phi) == 1
    d = e^-1 mod phi          i.e. (e * d) % phi == 1

    public key  (n, e)   ->  encrypt: c = m^e mod n
    private key (n, d)   ->  decrypt: m = c^d mod n

Run this file to see the self-test:  python chat/rsa.py
"""

from __future__ import annotations  # lets "tuple[int, int]" work on Python 3.8 too

import math
import secrets

E = 65537  # the usual public exponent: a prime, and 65537 = 2^16 + 1 (fast pow)

_rng = secrets.SystemRandom()  # cryptographic randomness (not the predictable "random")


def is_prime(x: int) -> bool:
    """Trial division: try every divisor from 2 up to sqrt(x).

    Example: 91 -> try 2, 3, 5, 7 -> 91 = 7 * 13 -> False.
             97 -> try 2 .. 9    -> nothing divides -> True.
    """
    if x < 2:  # 0 and 1 are not prime
        return False
    i = 2
    while i * i <= x:  # same as i <= sqrt(x), without floats
        if x % i == 0:
            return False
        i += 1
    return True


def random_prime(bits: int) -> int:
    """A random prime that is exactly `bits` bits long.

    Example: bits = 5 -> pick in [16, 31] -> one of 17, 19, 23, 29, 31.
    """
    low, high = 2 ** (bits - 1), 2 ** bits - 1
    while True:
        x = _rng.randint(low, high)
        if is_prime(x):
            return x


def generate_keypair(bits: int) -> tuple[tuple[int, int], tuple[int, int]]:
    """Return (public, private) = ((n, e), (n, d)) with n exactly `bits` bits long.

    Example (bits = 10): p = 29, q = 31 -> n = 899, phi = 840, d = 593.
    """
    if bits < 9:
        raise ValueError("bits must be >= 9 so that n > 255 (every byte < n)")
    while True:
        p = random_prime(bits // 2)          # 10 bits -> p has 5 bits
        q = random_prime(bits - bits // 2)   #         -> q has 5 bits
        if p == q:                           # case A: n = p^2, sqrt(n) gives p, and phi is wrong
            continue
        n = p * q
        if n.bit_length() != bits:           # case B: 17 * 19 = 323 is only 9 bits
            continue
        phi = (p - 1) * (q - 1)
        if math.gcd(E, phi) != 1:            # case C: no inverse d exists
            continue
        d = pow(E, -1, phi)                  # extended Euclid: (E * d) % phi == 1
        return (n, E), (n, d)


def encrypt(m: int, n: int, e: int) -> int:
    """c = m^e mod n.   Example: encrypt(4, 33, 3) = 64 mod 33 = 31."""
    return pow(m, e, n)


def decrypt(c: int, n: int, d: int) -> int:
    """m = c^d mod n.   Example: decrypt(31, 33, 7) = 31^7 mod 33 = 4."""
    return pow(c, d, n)


if __name__ == "__main__":
    # 1. is_prime on known values
    assert is_prime(97) and not is_prime(91)
    assert not is_prime(0) and not is_prime(1) and is_prime(2)
    print("is_prime(97) -> True     is_prime(91) -> False   OK")

    # 2. the hand example: p = 3, q = 11 -> n = 33, phi = 20, e = 3, d = 7
    assert encrypt(4, 33, 3) == 31
    assert decrypt(31, 33, 7) == 4
    print("n=33 : 4 -> 31 -> 4                              OK")

    # 3. modular inverse, the two examples done by hand
    assert pow(3, -1, 20) == 7       # 3 * 7   = 21    = 1 * 20  + 1
    assert pow(E, -1, 840) == 593    # 17 * 593 = 10081 = 12 * 840 + 1
    print("pow(3, -1, 20) = 7    pow(65537, -1, 840) = 593  OK")

    # 4. a real generated key: every byte survives encrypt -> decrypt
    (n, e), (_, d) = generate_keypair(10)
    for m in range(256):
        assert decrypt(encrypt(m, n, e), n, d) == m
    print(f"10-bit key n={n} d={d} : 0..255 round-trip       OK")
