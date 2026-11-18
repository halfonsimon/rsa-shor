"""
A minimal two-way chat over TCP, with optional repeating-key XOR encryption.

Usage:
    python chat/chat.py server [key]              # run on one laptop (waits for a connection)
    python chat/chat.py client <server-ip> [key]  # run on the other laptop

Without a key, messages travel as plain text. With a key (the same on both
sides), every message is XOR-encrypted and sent as hex.

Both sides can type at any time; messages appear on the other side.
Press Ctrl+C (or Ctrl+D / Ctrl+Z+Enter on Windows) to quit.
"""

from __future__ import annotations  # lets "bytes | None" work on Python 3.7-3.9 too

import os
import socket
import sys
import threading

from xor_cipher import decrypt, encrypt

PORT = 5050  # any free port above 1024 works; both sides must agree on it


def receive_loop(sock: socket.socket, key: bytes | None) -> None:
    """Runs in a background thread: read bytes, split into lines, print them."""
    buffer = b""
    while True:
        data = sock.recv(4096)  # blocks until some bytes arrive
        if not data:            # empty bytes = the other side closed the connection
            print("\n[connection closed by the other side]")
            os._exit(0)         # stop the whole program (input() is still waiting)
        buffer += data
        # TCP is a byte STREAM, not a sequence of messages: one recv() may hold
        # half a message or three messages. We mark the end of each message
        # with a newline and split on it ("framing").
        while b"\n" in buffer:
            line, buffer = buffer.split(b"\n", 1)
            # The newline is removed BEFORE decrypting (mirror image of sending).
            if key:
                try:
                    line = decrypt(line, key)  # hex -> raw bytes -> XOR -> plaintext
                except ValueError:
                    # Not valid hex: the other side is probably not encrypting.
                    print(f"\n[them, not valid hex] {line!r}")
                    continue
            # errors="replace": a wrong key shows garbage instead of crashing.
            print(f"\n[them] {line.decode('utf-8', errors='replace')}")


def send_loop(sock: socket.socket, key: bytes | None) -> None:
    """Runs in the main thread: read what you type and send it."""
    try:
        while True:
            text = input()
            data = text.encode("utf-8")      # str -> bytes (UTF-8)
            if key:
                data = encrypt(data, key)    # bytes -> XOR -> hex
            # The newline that marks "end of message" is added AFTER encrypting,
            # so the framing wraps the encryption, never the other way round.
            sock.sendall(data + b"\n")
    except (EOFError, KeyboardInterrupt):
        pass
    finally:
        sock.close()
        print("[you left]")


def run_server() -> socket.socket:
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # IPv4 + TCP
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # allow quick restarts
    listener.bind(("0.0.0.0", PORT))  # 0.0.0.0 = accept on every network interface
    listener.listen(1)                # start listening; queue at most 1 waiting client
    print(f"[waiting for a connection on port {PORT}...]")
    conn, addr = listener.accept()    # blocks until a client connects
    listener.close()                  # we only want one partner, stop listening
    print(f"[connected to {addr[0]}:{addr[1]}] - start typing")
    print(conn)
    return conn


def run_client(server_ip: str) -> socket.socket:
    print(f"[connecting to {server_ip}:{PORT}...]")
    conn = socket.create_connection((server_ip, PORT), timeout=10)  # TCP handshake
    conn.settimeout(None)  # back to blocking mode after connecting
    print("[connected] - start typing")
    print(conn)
    return conn


def main() -> None:
    args = sys.argv[1:]
    if len(args) >= 1 and args[0] == "server":
        key_arg = args[1] if len(args) >= 2 else None
        conn = run_server()
    elif len(args) >= 2 and args[0] == "client":
        key_arg = args[2] if len(args) >= 3 else None
        conn = run_client(args[1])
    else:
        print(__doc__)
        sys.exit(1)

    key = key_arg.encode("utf-8") if key_arg else None
    print("[encryption: XOR]" if key else "[encryption: none - plain text]")

    # One thread listens while the main thread waits for your typing,
    # so both people can send at any time.
    threading.Thread(target=receive_loop, args=(conn, key), daemon=True).start()
    send_loop(conn, key)


if __name__ == "__main__":
    main()
