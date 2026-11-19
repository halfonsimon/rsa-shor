"""
Eve - Shor's algorithm (step S1: the classical frame).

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

In S1 the period is found by brute force (period_bruteforce). In S2 it is
replaced by a simulation of the quantum circuit; nothing else changes,
because factor() takes the period finder as a parameter.

Usage (from the repo root):
    python3 eve/shor.py      # factor n from chat/public.txt, then decrypt eve_log.jsonl
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path
from typing import Callable

# Eve reuses the PUBLIC algorithms from chat/ (only the keys are secret).
ROOT = Path(__file__).resolve().parent.parent       # the repo root
sys.path.insert(0, str(ROOT / "chat"))
from rsa import decrypt_key            # noqa: E402  (import after the path tweak)
from xor_cipher import decrypt         # noqa: E402

PeriodFinder = Callable[[int, int], int]  # (a, n) -> r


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

        r = find_period(a, n)                                          # step 3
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


def main() -> None:
    n, e = map(int, (ROOT / "chat" / "public.txt").read_text().split())
    print(f"public key (n, e) = ({n}, {e})")
    print("factoring n with period finding (S1: brute-force period):")
    d = recover_private_key(n, e, period_bruteforce)

    log_path = ROOT / "eve_log.jsonl"
    if log_path.exists():
        attack_log(log_path, n, d)
    else:
        print(f"no log at {log_path}: run the chat through eve/relay.py first")


if __name__ == "__main__":
    main()
