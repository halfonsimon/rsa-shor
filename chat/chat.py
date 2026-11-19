"""
A minimal two-way chat over TCP, XOR-encrypted, with the XOR key sent by RSA.

Usage:
    python chat/rsa.py                     # once, on B's laptop: creates the RSA keys
                                           # then copy chat/public.txt to A's laptop
    python chat/chat.py server [port]             # B: waits for a connection
    python chat/chat.py client <server-ip> [port] # A: connects
    (port defaults to 5050; a different one lets A, Eve and B share one laptop)

Handshake (right after connecting):
    A picks a random 16-byte XOR key, encrypts it with B's public key (RSA)
    and sends one line "KEY c1,c2,...,c16". B decrypts it with its private key.
    Then every message is XOR-encrypted with that key and sent as hex.

Both sides can type at any time; messages appear on the other side.
Press Ctrl+C (or Ctrl+D / Ctrl+Z+Enter on Windows) to quit.
"""

from __future__ import annotations  # lets "bytes | None" work on Python 3.7-3.9 too

import os
import secrets
import socket
import sys
import threading
from pathlib import Path

from rsa import decrypt_key, encrypt_key
from xor_cipher import decrypt, encrypt

PORT = 5050  # any free port above 1024 works; both sides must agree on it
KEY_LEN = 16  # length of the XOR key in bytes (part of the protocol)
FOLDER = Path(__file__).parent  # chat/, where public.txt and private.txt live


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


def recv_line(sock: socket.socket) -> bytes:
    """Read ONE line, byte by byte, and stop right after the newline.

    Reading 4096 bytes at once could also swallow the first chat message
    sent right after the KEY line; reading byte by byte leaves it in the socket
    for receive_loop. Slow, but we only use it once.
    """
    line = b""
    while True:
        byte = sock.recv(1)
        if not byte:                     # connection closed during the handshake
            raise ConnectionError("connection closed during the handshake")
        if byte == b"\n":
            return line
        line += byte


def read_key_file(name: str) -> tuple[int, int]:
    """public.txt -> (n, e)   or   private.txt -> (n, d)."""
    a, b = (FOLDER / name).read_text().split()
    return int(a), int(b)


def handshake_client(sock: socket.socket) -> bytes:
    """A: choose the XOR key, send it encrypted with B's public key."""
    n, e = read_key_file("public.txt")
    key = secrets.token_bytes(KEY_LEN)                 # 16 random bytes
    blocks = encrypt_key(key, n, e)                    # 16 numbers c = byte^e mod n
    # build the line "KEY c1,c2,...,c16" and send it as ASCII bytes
    sock.sendall(b"KEY " + ",".join(map(str, blocks)).encode("ascii") + b"\n")
    # return the key so the main thread can use it for XOR-encrypting messages
    return key


def handshake_server(sock: socket.socket) -> bytes:
    """B: receive the KEY line, decrypt it with the private key."""
    n, d = read_key_file("private.txt")
    line = recv_line(sock).decode("ascii")             # "KEY 2790,2616,..."
    blocks = [int(c) for c in line.split(" ")[1].split(",")]
    return decrypt_key(blocks, n, d)                   # byte = c^d mod n


def run_server(port: int = PORT) -> socket.socket:
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # IPv4 + TCP
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # allow quick restarts
    listener.bind(("0.0.0.0", port))  # 0.0.0.0 = accept on every network interface
    listener.listen(1)                # start listening; queue at most 1 waiting client
    print(f"[waiting for a connection on port {port}...]")
    conn, addr = listener.accept()    # blocks until a client connects
    listener.close()                  # we only want one partner, stop listening
    print(f"[connected to {addr[0]}:{addr[1]}] - start typing")
    print(conn)
    return conn


def run_client(server_ip: str, port: int = PORT) -> socket.socket:
    print(f"[connecting to {server_ip}:{port}...]")
    conn = socket.create_connection((server_ip, port), timeout=10)  # TCP handshake
    conn.settimeout(None)  # back to blocking mode after connecting
    print("[connected] - start typing")
    print(conn)
    return conn


def main() -> None:
    args = sys.argv[1:]
    if len(args) in (1, 2) and args[0] == "server": # if server: it is B, it generate the keypair, send the public key to A
        conn = run_server(int(args[1]) if len(args) == 2 else PORT)
        key = handshake_server(conn)
    elif len(args) in (2, 3) and args[0] == "client": # if client: it is A, it receive the public key from B, send encrypted key (to decrypt the message) to B
        conn = run_client(args[1], int(args[2]) if len(args) == 3 else PORT)
        key = handshake_client(conn)
    else:
        print(__doc__)
        sys.exit(1)

    print(f"[XOR key shared via RSA: {key.hex()}]")  # for the demo only

    # One thread listens while the main thread waits for your typing,
    # so both people can send at any time.
    threading.Thread(target=receive_loop, args=(conn, key), daemon=True).start()
    send_loop(conn, key)


if __name__ == "__main__":
    main()