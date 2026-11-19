"""
Eve - the watcher (layer 2: what Eve does with each line).

handle() is called on every intercepted line, BEFORE it is forwarded.
It returns the line to forward (modified or not), or None to drop it.

v1 = watch + break:
    - every line is printed and logged (eve_log.jsonl in the repo root)
    - on the "KEY c1,...,c16" line, a background thread runs Shor's algorithm
      on B's public n, rebuilds d and decrypts the XOR key
    - from then on, every message is decrypted and shown to Eve
Every line is forwarded unchanged, so A and B notice nothing.
Later versions (tamper, drop, MITM) only change THIS file, never relay.py.
"""

import json
import threading
import time

from shor import ROOT, decrypt, decrypt_key, period_quantum, private_key

log_file = open(ROOT / "eve_log.jsonl", "a", encoding="utf-8")  # same place whatever the cwd
log_lock = threading.Lock()  # both relay threads (and the crack thread) share screen, file, state

# What Eve knows so far. "waiting" holds messages that arrive while Shor is still running.
state = {"key": None, "cracking": False, "waiting": []}


def read(direction: str, line: bytes) -> None:
    """Decrypt one intercepted message with the cracked XOR key and show it."""
    try:
        plain = decrypt(line, state["key"]).decode("utf-8", errors="replace")
    except ValueError:                       # not hex: not an encrypted chat line
        return
    print(f"    [eve reads {direction}] {plain}")


def crack(blocks: list[int]) -> None:
    """Background thread: public key -> Shor -> d -> XOR key, then catch up on waiting messages.

    Runs outside handle() so the relay keeps forwarding while Shor computes:
    the KEY line reaches B immediately and nobody notices a delay.
    """
    n, e = map(int, (ROOT / "chat" / "public.txt").read_text().split())
    print(f"[eve] KEY line intercepted -> running Shor's algorithm on n = {n}")
    d = private_key(n, e, period_quantum)    # the slow part: a few seconds
    key = decrypt_key(blocks, n, d)          # c^d mod n, byte by byte
    with log_lock:
        state["key"] = key
        state["cracking"] = False
        print(f"[eve] cracked the XOR key: {key.hex()}")
        for direction, line in state["waiting"]:
            read(direction, line)
        state["waiting"].clear()


def handle(direction: str, line: bytes) -> bytes | None:
    """Log the line, try to break or read it, then forward it unchanged. Return None to drop it."""
    entry = {
        "t": time.strftime("%H:%M:%S"),
        "dir": direction,
        "len": len(line),
        "hex": line.hex(),                               # exact bytes, works for ciphertext
        "text": line.decode("utf-8", errors="replace"),  # readable, never crashes
    }
    with log_lock:
        print(f"[{direction}] {entry['text']}")
        log_file.write(json.dumps(entry, ensure_ascii=False) + "\n")
        log_file.flush()

        if line.startswith(b"KEY "):                     # a new session: crack its key
            blocks = [int(c) for c in line[4:].split(b",")]
            state.update(key=None, cracking=True, waiting=[])
            threading.Thread(target=crack, args=(blocks,), daemon=True).start()
        elif state["key"] is not None:                   # key known: read the message now
            read(direction, line)
        elif state["cracking"]:                          # Shor still running: read it later
            state["waiting"].append((direction, line))

    return line  # forward unchanged -> Eve is invisible in the stream
