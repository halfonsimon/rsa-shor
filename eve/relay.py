"""
Eve - the relay (layer 1: the pipe). Run this file.

A connects to Eve thinking it is B. Eve connects to the real B and relays
every line in both directions. The relay knows nothing about the content:
it just calls handle() (in watcher.py) on each line and obeys the answer.

Usage:
    python eve/relay.py <B-ip> [listen-port] [B-port]     (ports default to 5050)

Two laptops (no change to chat.py):
    Yossi's Mac:  python chat/chat.py server
    Simon's Mac:  python eve/relay.py <Yossi-ip>
    Simon's Mac:  python chat/chat.py client 127.0.0.1
"""

import socket
import sys
import threading

from watcher import handle

B_HOST = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
LISTEN_PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 5050
B_PORT = int(sys.argv[3]) if len(sys.argv) > 3 else 5050


def relay(src: socket.socket, dst: socket.socket, direction: str) -> None:
    """Read from src, cut into lines like chat.py, pass to handle(), forward."""
    # like the receive_loop() in chat.py, but we also forward the line to dst.
    buffer = b""
    try:
        while data := src.recv(4096):       # b"" = src closed -> leave the loop
            buffer += data
            while b"\n" in buffer:          # same framing as chat.py
                line, buffer = buffer.split(b"\n", 1)
                out = handle(direction, line)  ### we call the watcher.py code here, which may log, modify, or drop the line
                if out is not None:         # None = dropped by handle()
                    dst.sendall(out + b"\n")
        if buffer:                          # leftover without newline: stay transparent
            dst.sendall(buffer)
    except OSError:                         # connection reset, already closed...
        pass
    finally:
        try:
            dst.shutdown(socket.SHUT_WR)    # pass the FIN on: the other chat gets b"" and quits
        except OSError:
            pass


def main() -> None:
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind(("0.0.0.0", LISTEN_PORT))
    listener.listen(1)
    print(f"[eve] waiting for A on port {LISTEN_PORT}, will relay to {B_HOST}:{B_PORT}")

    conn_a, addr = listener.accept()        # 1. A calls us, thinking we are B
    listener.close()
    print(f"[eve] A connected from {addr[0]}:{addr[1]}")

    try:                                    # 2. we call the real B, pretending to be A
        conn_b = socket.create_connection((B_HOST, B_PORT), timeout=10)
    except OSError as e:
        print(f"[eve] cannot reach B: {e}")
        conn_a.close()                      # A gets b"" and quits cleanly
        return
    conn_b.settimeout(None)
    print("[eve] connected to B - relaying")

    # 3. one thread per direction, because recv() blocks
    t = threading.Thread(target=relay, args=(conn_a, conn_b, "A→B"), daemon=True)
    t.start()
    try:
        relay(conn_b, conn_a, "B→A")        # main thread handles B→A
        t.join(timeout=2)                   # let A→B finish too
    except KeyboardInterrupt:
        pass
    conn_a.close()
    conn_b.close()
    print("[eve] both sides closed")


if __name__ == "__main__":
    main()