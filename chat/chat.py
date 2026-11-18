"""
Step 1 - a minimal two-way chat over TCP.

Usage:
    python chat/chat.py server              # run on one laptop (waits for a connection)
    python chat/chat.py client <server-ip>  # run on the other laptop

Both sides can type at any time; messages appear on the other side.
Press Ctrl+C (or Ctrl+D / Ctrl+Z+Enter on Windows) to quit.
"""

import os
import socket
import sys
import threading

PORT = 5050  # any free port above 1024 works; both sides must agree on it


def receive_loop(sock: socket.socket) -> None:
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
            print(f"\n[them] {line.decode('utf-8')}")


def send_loop(sock: socket.socket) -> None:
    """Runs in the main thread: read what you type and send it."""
    try:
        while True:
            text = input()
            # str -> bytes (UTF-8), plus the newline that marks "end of message"
            sock.sendall((text + "\n").encode("utf-8"))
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
    if len(sys.argv) >= 2 and sys.argv[1] == "server":
        conn = run_server()
    elif len(sys.argv) >= 3 and sys.argv[1] == "client":
        conn = run_client(sys.argv[2])
    else:
        print(__doc__)
        sys.exit(1)

    # One thread listens while the main thread waits for your typing,
    # so both people can send at any time.
    threading.Thread(target=receive_loop, args=(conn,), daemon=True).start()
    send_loop(conn)


if __name__ == "__main__":
    main()
