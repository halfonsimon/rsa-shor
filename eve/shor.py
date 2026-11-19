"""
Eve - Shor's algorithm: factor n, rebuild the private key, read the chat.

Only ONE step of Shor's algorithm is quantum: finding the period r of
a, a^2, a^3, ... (mod n). Everything around it is ordinary number theory:

    1. pick a random a                       2 <= a <= n-2
    2. gcd(a, n) > 1 ?                       lucky: that gcd is already a factor
    3. r = period of a                       smallest r > 0 with a^r = 1 (mod n)
    4. r odd, or a^(r/2) = -1 (mod n) ?      this a is useless, try another one
    5. p = gcd(a^(r/2) - 1, n), q = n // p   done

Why step 5 works: a^r = 1 (mod n) means n divides
    a^r - 1 = (a^(r/2) - 1) * (a^(r/2) + 1)
Step 4 guarantees n divides neither factor alone, so p sits in one factor
and q in the other, and each gcd pulls one of them out.

Two ways to find the period (step 3):
    period_classical   multiply by a until we get back to 1 (slow for big n)
    period_quantum     simulate the quantum circuit with numpy, measure y,
                       then turn y / 2^m into r with continued fractions

Usage (from the repo root):
    python3 eve/shor.py            # quantum (simulated) period finding
    python3 eve/shor.py --brute    # classical period finding, to compare
"""

import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

# Eve reuses the PUBLIC algorithms from chat/ (only the keys are secret).
ROOT = Path(__file__).resolve().parent.parent     # the repo root
sys.path.insert(0, str(ROOT / "chat"))
from rsa import decrypt_key           # noqa: E402  (import after the path tweak)
from xor_cipher import decrypt        # noqa: E402

rng = np.random.default_rng()         # randomness of the simulated measurements


def period_classical(a, n):
    """Smallest r > 0 with a^r = 1 (mod n): multiply by a until we get back to 1.

    Example: a = 7, n = 15 -> 7, 4, 13, 1 -> r = 4.
    Takes r steps, and r can be almost as big as n: hopeless for a 2048-bit n.
    """
    x, r = a % n, 1
    while x != 1:
        x = x * a % n
        r += 1
    return r


def period_quantum(a, n):
    """One run of the (simulated) quantum circuit, then read r from the measured y.

    We do not simulate gates: we compute the state the circuit produces at each
    stage of the whiteboard (YouTube from Elucyda), then draw the measurement with the right probabilities.
    Returns r, or None if this measurement was useless (then try another a).
    """
    m = 2 * n.bit_length()                        # counting qubits (top register)

    # (2)+(3) Hadamards, then controlled-U^k: f[k] = a^k mod n for every k.
    # Built one counting qubit at a time: qubit j multiplies by a^(2^j).
    f = np.ones(1, dtype=np.int64)                # k = 0: a^0 = 1, the |1> we start from
    a_2j = a % n                                  # a^(2^j) mod n
    for _ in range(m):
        f = np.concatenate([f, f * a_2j % n])     # the new half: k with bit j set
        a_2j = a_2j * a_2j % n

    # Measure the bottom register: only the k with a^k = v survive (a comb, r apart).
    v = f[rng.integers(len(f))]
    amps = (f == v) / np.sqrt(np.count_nonzero(f == v))

    # (4) Inverse QFT (= the discrete Fourier transform), then measure the top register.
    probs = np.abs(np.fft.fft(amps)) ** 2 / len(amps)
    y = int(rng.choice(len(probs), p=probs / probs.sum()))

    # Classical: y / 2^m ~ s / r. Continued fractions give the denominator q;
    # if s and r shared a factor, r is a multiple of q, so try q, 2q, 3q, ...
    q = Fraction(y, 2 ** m).limit_denominator(n).denominator
    for r in range(q, 12 * q + 1, q):
        if pow(a, r, n) == 1:
            print(f"    measured y = {y}  ->  y/2^{m} ~ s/{q}  ->  r = {r}")
            return r
    print(f"    measured y = {y}  ->  y/2^{m} ~ s/{q}  ->  no valid r")
    return None


def factor(n, find_period, max_tries=50):
    """Split n = p * q using the period of random numbers a (steps 1-5 above)."""
    for attempt in range(1, max_tries + 1):
        a = random.randint(2, n - 2)                              # step 1
        print(f"  try {attempt}: a = {a}")

        if math.gcd(a, n) > 1:                                    # step 2
            p = math.gcd(a, n)
            print(f"    a shares a factor with n: {p}")
            return p, n // p

        r = find_period(a, n)                                     # step 3
        if r is None:
            continue
        if r % 2 == 1:                                            # step 4
            print(f"    r = {r} is odd -> next a")
            continue
        x = pow(a, r // 2, n)
        if x == n - 1:
            print(f"    a^(r/2) = -1 mod n -> next a")
            continue

        p = math.gcd(x - 1, n)                                    # step 5
        print(f"    a^(r/2) mod n = {x}  ->  gcd({x} - 1, n) = {p}, gcd({x} + 1, n) = {math.gcd(x + 1, n)}")
        return p, n // p

    raise RuntimeError(f"no factor found after {max_tries} tries")


def private_key(n, e, find_period):
    """Rebuild B's private exponent d from the PUBLIC key (n, e) alone."""
    p, q = factor(n, find_period)
    phi = (p - 1) * (q - 1)          # same formulas as generate_keypair() in chat/rsa.py
    d = pow(e, -1, phi)
    print(f"  n = {n} = {p} x {q},  phi = {phi},  d = e^-1 mod phi = {d}")
    return d


def attack_log(log_path, n, d):
    """Read Eve's log in order: each KEY line gives a new XOR key, the lines after it are decrypted."""
    key = None
    for line in log_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entry = json.loads(line)
        text = entry["text"]
        if text.startswith("KEY "):
            blocks = [int(c) for c in text[4:].split(",")]
            key = decrypt_key(blocks, n, d)                   # c^d mod n, byte by byte
            print(f"\n[{entry['t']}] {entry['dir']}  KEY line -> XOR key = {key.hex()}")
        elif key is not None:
            try:
                plain = decrypt(text.encode("ascii"), key).decode("utf-8", errors="replace")
            except ValueError:                                # not hex: not an encrypted line
                plain = f"(not encrypted) {text}"
            print(f"[{entry['t']}] {entry['dir']}  {text}  ->  {plain}")
    if key is None:
        print("no KEY line found in the log")


def main():
    find_period = period_classical if "--brute" in sys.argv else period_quantum
    n, e = map(int, (ROOT / "chat" / "public.txt").read_text().split())
    print(f"public key (n, e) = ({n}, {e})")
    print(f"factoring n, period finding: {find_period.__name__}")
    d = private_key(n, e, find_period)

    log_path = ROOT / "eve_log.jsonl"
    if log_path.exists():
        attack_log(log_path, n, d)
    else:
        print(f"no log at {log_path}: run the chat through eve/relay.py first")


if __name__ == "__main__":
    main()
