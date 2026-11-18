# Plan (18–19 Nov 2026)

> Living document: change it as we go.

## Day 1: build

| # | Step | Who | Done when |
| --- | --- | --- | --- |
| 1 | **Channel**: a basic connection between two points, exchange one message | Yossi | A sends "hello", B receives it |
| 1b | **Basic Eve** (in parallel): listens and records everything; list what Eve should be able to do at each later step | Simon | Eve prints A→B messages; short list of her future tools |
| — | **Swap**: each explains their part to the other | both | each can explain the channel and Eve |
| 2 | **Thin encryption layer**: simple XOR with a key A and B share; Eve tries to break it. The goal is to understand the flow, not a sophisticated attack | both | Eve no longer sees plaintext, and we understand how she tries |
| 3 | **Classic RSA**: public/private keys (primes, modulus…), encrypt/decrypt; RSA carries the XOR key | both | B receives the XOR key encrypted with RSA, decrypts it, chat works |
| 4 | **Bring it up to date** (if time): understand what that means (signature, Diffie-Hellman, padding), pick what matters most in relation to Shor, implement if possible | tbd | at least we can explain it |

Take stock after step 3: how far to push RSA, what to start with in step 4.

## Day 2: break

| # | Step | Done when |
| --- | --- | --- |
| 5 | **Understand Shor**: classical part, then the quantum part | each can explain it |
| 6 | **Shor inside Eve**: she breaks yesterday's RSA (toy keys) | Eve recovers the private key and reads the chat |

## Open questions

1. Make Eve more capable today, or keep it for Shor?
2. How far to push breaking the XOR?
3. How far to go with RSA before taking stock?
4. What "bring it up to date" means for us (signature? Diffie-Hellman?).

## Decisions log

- 18 Nov: AES / S-AES set aside (too much for 2 days); a thin XOR layer instead. Real AES from a library later if needed.
- 18 Nov: Eve as a proxy (A connects to Eve, who relays to B), so she can also modify messages.
- 18 Nov: start on one machine (`localhost`, two terminals), then two laptops on the same Wi-Fi.
