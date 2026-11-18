# Rough direction

> An idea of where we're going, not a fixed plan: change or delete freely.

```
A (client)  ⇄  Eve (proxy, port 5001)  ⇄  B (server, port 5000)
```

## Shared conventions (agree early)

- **Ports**: B listens on `5000`, Eve on `5001`. A connects to Eve (or straight to B when testing without Eve).
- **Messages**: UTF-8 text, one message per line (`\n`). Later, when we need several fields (nonce, ciphertext, key…), switch to one JSON object per line.
- **Folders**: `chat/` for A and B, `eve/` for Eve.
- Test on one machine first (`localhost`, several terminals), then on two laptops on the same Wi-Fi: same code, different IP.

## Day 1: build

### 1. Channel (Yossi · `feat/channel`)
- B starts a server and waits; A connects and sends a message; B prints it, then replies.
- **Done when**: A and B exchange messages both ways, on `localhost` then between two laptops.

### 1b. Basic Eve (Simon · `feat/eve-proxy`)
- Eve listens on `5001`, opens her own connection to B on `5000`, and relays everything in both directions.
- She prints and logs every message she sees (passive mode).
- Also: a short list of what Eve could do at each later step (read, decrypt, modify, impersonate).
- **Done when**: A ⇄ Eve ⇄ B works, and A and B don't notice Eve.

**Then swap**: each explains their part to the other, and we plug the two together.

### 2. Thin encryption layer (XOR)
- A and B share a key (hard-coded for now); encrypt before sending, decrypt after receiving.
- Eve now sees unreadable bytes. She tries: guess a known message ("hello") to recover the key, or XOR two ciphertexts to cancel a reused key.
- The goal is to understand the flow (what Eve sees, how she tries), not a sophisticated attack.
- **Done when**: Eve no longer sees plaintext, and we understand how she attacks.

### 3. Classic RSA
- Our own building blocks: modular exponentiation, extended Euclid (to get `d`), Miller-Rabin (to find primes). Compare with Python's `pow` in tests.
- B generates a key pair and sends his public key `(n, e)` when A connects.
- A generates the XOR key, encrypts it with B's public key and sends it; then the chat continues with XOR.
- Eve sees `(n, e)` and the encrypted key. With small keys she factors `n` by trial division, finds `d`, and reads everything. Measure how her time grows with key size.
- **Done when**: the XOR key travels with RSA, the chat works, and Eve can (or can't) break it depending on key size.

**Take stock**: how far to push RSA, and what to do in step 4.

### 4. Bring it up to date (if time)
- First understand what it means, then pick what matters most (in relation to Shor) and implement if possible:
  - **signature**: B proves his public key is really his (otherwise Eve can swap it: man-in-the-middle);
  - **Diffie-Hellman**: the key is built by both sides and never sent;
  - **padding**: why textbook RSA is deterministic and malleable.
- **Done when**: at least we can explain it.

## Day 2: break

### 5. Understand Shor
- Classical part: factoring `n` ⇔ finding the period `r` of `a^x mod n`, then `gcd(a^(r/2) ± 1, n)`.
- Quantum part: why the quantum Fourier transform reveals the period (intuition).
- **Done when**: each of us can explain it.

### 6. Shor inside Eve
- From the `n` she captured, Eve finds `p` and `q` with a simulated Shor (toy keys only), computes `d`, decrypts the XOR key and reads the chat.
- **Done when**: Eve reads a conversation she should not be able to read.

## Open questions

1. Make Eve active today (modify messages), or keep it for later?
2. How far to push breaking the XOR?
3. How far to go with RSA before taking stock?
4. Step 4: signature, Diffie-Hellman, or both?
