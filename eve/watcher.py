"""
Eve - the watcher (layer 2: what Eve does with each line).

handle() is called on every intercepted line, BEFORE it is forwarded.
It returns the line to forward (modified or not), or None to drop it.

v0 = watch: copy the line to screen + log, then forward it unchanged.
Later versions (tamper, drop, MITM) only change THIS file, never relay.py.
"""

import json
import threading
import time

log_file = open("eve_log.jsonl", "a", encoding="utf-8")
log_lock = threading.Lock()  # both relay threads share the screen and the file


def handle(direction: str, line: bytes) -> bytes | None:
    """Copy the line, then forward it unchanged. Return None to drop it."""
    entry = {
        "t": time.strftime("%H:%M:%S"),
        "dir": direction,
        "len": len(line),
        "hex": line.hex(),                               # exact bytes, works for ciphertext later
        "text": line.decode("utf-8", errors="replace"),  # readable, never crashes
    }
    with log_lock:
        print(f"[{direction}] {entry['text']}")
        log_file.write(json.dumps(entry, ensure_ascii=False) + "\n")
        log_file.flush()
    return line  # forward unchanged -> Eve is invisible in the stream