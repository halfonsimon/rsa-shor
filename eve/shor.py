"""
Eve - Shor's algorithm (S1: the classical frame, S2: simulated quantum period finding).

Shor's algorithm factors n. Only ONE step of it is quantum: finding the
period r of  a, a^2, a^3, ... (mod n). Everything around that step is
ordinary number theory, implemented here:

    1. pick a random a                       2 <= a <= n-2
    2. gcd(a, n) > 1 ?                       lucky: that gcd is already a factor
    3. r = find_period(a, n)                 the smallest r > 0 with a^r = 1 (mod n)
    4. r odd, or a^(r/2) = -1 (mod n) ?      this a is useless, try another one
    5. p = gcd(a^(r/2) - 1, n), q = n // p   done

Why step 5 works: a^r = 1 (mod n) means n divides
    a^r - 1 = (a^(r/2) - 1) * (a^(r/2) + 1)
Step 4 guarantees n divides neither factor alone, so p sits in one factor
and q in the other, and each gcd pulls one of them out.

The period finder is a parameter of factor(), so it can be swapped:
    period_bruteforce    S1: multiply by a until we get back to 1 (classical)
    period_quantum_sim   S2: simulate the quantum circuit with numpy, measure y,
                         then turn y / 2^m into r with continued fractions

Usage (from the repo root):
    python3 eve/shor.py            # S2: factor n from chat/public.txt, decrypt eve_log.jsonl
    python3 eve/shor.py --brute    # same attack with the S1 brute-force period
    python3 eve/shor.py demo       # show the measurement probabilities for N = 15, a = 7
    python3 eve/shor.py demo 21 2  # ... or for another N and a
"""

from __future__ import annotations

import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path
from typing import Callable, Optional

import numpy as np

# Eve reuses the PUBLIC algorithms from chat/ (only the keys are secret).
ROOT = Path(__file__).resolve().parent.parent       # the repo root
sys.path.insert(0, str(ROOT / "chat"))
from rsa import decrypt_key            # noqa: E402  (import after the path tweak)
from xor_cipher import decrypt         # noqa: E402

PeriodFinder = Callable[[int, int], Optional[int]]  # (a, n) -> r, or None if it failed
rng = np.random.default_rng()  # randomness of the simulated quantum measurements


def period_bruteforce(a: int, n: int) -> int:
    """Smallest r > 0 with a^r = 1 (mod n), by multiplying until we get back to 1.

    This is U|1> = |a mod n>, |a^2 mod n>, ... computed one step at a time.
    It takes r steps and r can be as large as phi(n): instant for n = 3473,
    hopeless for a 2048-bit n. That is the step Shor's algorithm speeds up.

    Example: a = 7, n = 15 -> 7, 4, 13, 1 -> r = 4.
    Requires gcd(a, n) == 1 (otherwise we never get back to 1).
    """
    x, r = a % n, 1
    while x != 1:
        x = (x * a) % n
        r += 1
    return r


# ---------------------------------------------------------------------------
# S2: quantum period finding, simulated with numpy ("math level")
#
# We do not simulate gates. We compute the state the circuit produces at each
# stage of the whiteboard, then draw the measurement with the right probabilities.
#   (2)+(3)  H on the top register, then controlled-U^k  ->  |k>|a^k mod n> for every k
#   measure the bottom register                           ->  keep the k with a^k = v
#   (4)      inverse QFT on the top register              ->  numpy FFT
#   measure the top register                              ->  y, with y / 2^m ~ s / r
# ---------------------------------------------------------------------------

def counting_qubits(n: int) -> int:
    """m = 2L top-register qubits, where L = number of bits of n (standard choice).

    With 2^m >= n^2, the continued-fraction step can always recover s/r from y.
    n = 3473 -> L = 12 -> m = 24 -> 2^24 = 16.7 million amplitudes (~1 GB of RAM).
    """
    return 2 * n.bit_length()


def powers_mod(a: int, n: int, m: int) -> np.ndarray:
    """f[k] = a^k mod n for every k in 0 .. 2^m - 1 (the bottom register of stage 3).

    Built the way the circuit is built: counting qubit j controls a gate
    "multiply by a^(2^j) mod n". Here: the k that have bit j set are the k of
    the previous round, shifted by 2^j, and get multiplied by a^(2^j).
    """
    f = np.ones(1, dtype=np.int64)          # k = 0: a^0 = 1  (the |1> we start from)
    factor_j = a % n                          # a^(2^j) mod n, starting with j = 0
    for _ in range(m):
        f = np.concatenate([f, (f * factor_j) % n])   # k with bit j = 0, then bit j = 1
        factor_j = (factor_j * factor_j) % n          # a^(2^(j+1)) = (a^(2^j))^2
    return f


def top_register_probabilities(a: int, n: int, m: int) -> tuple[int, np.ndarray]:
    """Measure the bottom register, apply the inverse QFT, return (v, P(y) for every y)."""
    f = powers_mod(a, n, m)                  # stage 3: |k>|a^k mod n>, equal amplitudes
    v = int(f[rng.integers(len(f))])         # measuring the bottom register gives one value v
    amps = (f == v).astype(np.complex128)    # only the k with a^k = v survive: a comb,
    del f                                    # spaced r apart (k0, k0 + r, k0 + 2r, ...)
    amps /= np.sqrt(amps.real.sum())         # renormalise: the state has length 1 again
    amps = np.fft.fft(amps) / np.sqrt(len(amps))   # stage 4: inverse QFT = discrete Fourier transform
    probs = np.abs(amps) ** 2                # Born rule: P(y) = |amplitude|^2
    return v, probs / probs.sum()


def quantum_sample(a: int, n: int, m: int) -> int:
    """One run of the (simulated) circuit: returns the measured value y of the top register."""
    _, probs = top_register_probabilities(a, n, m)
    return int(rng.choice(len(probs), p=probs))


def period_from_y(y: int, m: int, a: int, n: int, max_multiple: int = 12) -> Optional[int]:
    """Classical post-processing: y / 2^m ~ s / r  ->  r.

    Fraction.limit_denominator(n) runs the continued-fraction algorithm: the
    closest fraction to y / 2^m whose denominator is at most n.
    If s and r share a factor, the fraction is reduced (408/550 -> 204/275) and
    its denominator is only a divisor of r, so we also try small multiples.
    Every candidate is checked with a^r = 1 (mod n). Returns None if all fail.
    """
    if y == 0:                                # s = 0 tells us nothing about r
        return None
    denominator = Fraction(y, 2 ** m).limit_denominator(n).denominator
    for multiple in range(1, max_multiple + 1):
        r = denominator * multiple
        if pow(a, r, n) == 1:
            return r
    return None


def period_quantum_sim(a: int, n: int, shots: int = 4, verbose: bool = True) -> Optional[int]:
    """S2 period finder: run the simulated circuit up to `shots` times until y gives r."""
    m = counting_qubits(n)
    for shot in range(1, shots + 1):
        y = quantum_sample(a, n, m)
        r = period_from_y(y, m, a, n)
        if verbose:
            frac = Fraction(y, 2 ** m).limit_denominator(n)
            found = f"r = {r}" if r else "no valid r, measure again"
            print(f"      shot {shot}: y = {y}, y/2^{m} = {y / 2 ** m:.6f} ~ {frac}  ->  {found}")
        if r:
            return r
    return None


def factor(n: int, find_period: PeriodFinder, max_tries: int = 50,
           verbose: bool = True) -> tuple[int, int]:
    """Split n = p * q using the period of random numbers a (steps 1-5 above)."""
    for attempt in range(1, max_tries + 1):
        a = random.randint(2, n - 2)                                   # step 1

        g = math.gcd(a, n)                                             # step 2
        if g > 1:
            if verbose:
                print(f"  try {attempt}: a = {a} shares a factor with n -> {g}")
            return g, n // g

        if verbose:
            print(f"  try {attempt}: a = {a}, finding its period ...")
        r = find_period(a, n)                                          # step 3
        if r is None:                                                  # the measurement failed
            if verbose:
                print(f"  try {attempt}: a = {a}, period not found -> next a")
            continue
        if r % 2 == 1:                                                 # step 4a
            if verbose:
                print(f"  try {attempt}: a = {a}, r = {r} is odd -> next a")
            continue

        x = pow(a, r // 2, n)                                          # a^(r/2) mod n
        if x == n - 1:                                                 # step 4b: x = -1
            if verbose:
                print(f"  try {attempt}: a = {a}, r = {r}, a^(r/2) = -1 mod n -> next a")
            continue

        p = math.gcd(x - 1, n)                                         # step 5
        if verbose:
            print(f"  try {attempt}: a = {a}, r = {r}, a^(r/2) mod n = {x}"
                  f" -> gcd({x} - 1, n) = {p}, gcd({x} + 1, n) = {math.gcd(x + 1, n)}")
        return p, n // p

    raise RuntimeError(f"no factor found after {max_tries} tries")


def recover_private_key(n: int, e: int, find_period: PeriodFinder,
                        verbose: bool = True) -> int:
    """Rebuild B's private exponent d from the PUBLIC key (n, e) alone."""
    p, q = factor(n, find_period, verbose=verbose)
    phi = (p - 1) * (q - 1)        # same formulas as generate_keypair() in chat/rsa.py
    d = pow(e, -1, phi)
    if verbose:
        print(f"  n = {n} = {p} x {q},  phi = {phi},  d = e^-1 mod phi = {d}")
    return d


def attack_log(log_path: Path, n: int, d: int) -> None:
    """Offline attack: find the KEY line in Eve's log, recover the XOR key, read the chat."""
    entries = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()
               if line.strip()]
    key = None
    for entry in entries:
        text = entry["text"]
        if text.startswith("KEY "):
            blocks = [int(c) for c in text[4:].split(",")]
            key = decrypt_key(blocks, n, d)                  # c^d mod n, byte by byte
            print(f"\n[{entry['t']}] {entry['dir']}  KEY line -> XOR key = {key.hex()}")
        elif key is not None:                                # every line after the KEY line
            try:
                plain = decrypt(text.encode("ascii"), key).decode("utf-8", errors="replace")
            except ValueError:                               # not hex: not an encrypted line
                plain = f"(not encrypted) {text}"
            print(f"[{entry['t']}] {entry['dir']}  {text}  ->  {plain}")
    if key is None:
        print("no KEY line found in the log")


def demo(n: int = 15, a: int = 7) -> None:
    """Print P(y) for the simulated circuit: the peaks sit at y = s * 2^m / r."""
    m = counting_qubits(n)
    v, probs = top_register_probabilities(a, n, m)
    r = period_bruteforce(a, n)                 # only to label the peaks
    print(f"N = {n}, a = {a}, m = {m} counting qubits (2^{m} = {2 ** m} values of y)")
    print(f"bottom register measured: {v}.  True period r = {r}, so peaks near s * {2 ** m}/{r}")
    for y in np.flatnonzero(probs > 0.01):
        print(f"  y = {y:>6}   y/2^m = {y / 2 ** m:.4f}   P = {probs[y]:.3f}")


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "demo":
        demo(*(int(x) for x in args[1:3]))
        return

    brute = "--brute" in args
    n, e = map(int, (ROOT / "chat" / "public.txt").read_text().split())
    print(f"public key (n, e) = ({n}, {e})")
    if brute:
        print("factoring n with period finding (S1: brute-force period):")
        finder: PeriodFinder = period_bruteforce
    else:
        print(f"factoring n with period finding (S2: simulated quantum circuit, "
              f"m = {counting_qubits(n)} counting qubits):")
        finder = period_quantum_sim
    d = recover_private_key(n, e, finder)

    log_path = ROOT / "eve_log.jsonl"
    if log_path.exists():
        attack_log(log_path, n, d)
    else:
        print(f"no log at {log_path}: run the chat through eve/relay.py first")


if __name__ == "__main__":
    main()
