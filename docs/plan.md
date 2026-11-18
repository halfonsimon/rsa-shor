# Rough direction

> An idea of where we're going, not a fixed plan: change or delete freely.

**Day 1: build**
1. Basic channel between A and B (sockets), plus a basic Eve (proxy) that reads everything.
2. Thin XOR encryption layer; Eve tries to break it.
3. Classic RSA to send the XOR key.
4. If time: bring it up to date (signature, Diffie-Hellman…).

**Day 2: break**
5. Understand Shor.
6. Eve breaks our RSA with a simulated Shor.

Whoever builds a part inspects it line by line and explains it to the other.
