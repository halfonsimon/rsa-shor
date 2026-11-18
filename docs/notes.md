# Notes

> Research notes from 18 Nov: keep, edit or delete.

- **Three jobs**: agree on a key, prove identity (signatures), encrypt the data (symmetric). Asymmetric crypto is slow and limited to messages `< n`, so it only does the first two.
- **XOR**: `c = m ⊕ k`, `m = c ⊕ k`. Never reuse a keystream. Encryption doesn't protect integrity (use a MAC, e.g. HMAC).
- **RSA**: `n = pq`, `φ(n) = (p−1)(q−1)`, `d = e⁻¹ mod φ(n)`. Encrypt `m^e mod n`, decrypt `c^d mod n`. Sign `H(m)^d mod n`. Toy: `p=5, q=11, e=3, d=27`.
- **Real world**: TLS 1.3 / SSH use Diffie-Hellman for the key plus a signature for identity; RSA key transport was old TLS.
- **Shor**: factoring reduces to finding a period; only that part is quantum.

Links: [Cryptography From First Principle](https://cocalc.com/github/duyuefeng0708/Cryptography-From-First-Principle/blob/main/README.md) · [RSA Forge](https://systemslibrarian.github.io/crypto-lab-rsa-forge) · [Shor walkthrough (IEEE Access, 2026)](https://scholarworks.sjsu.edu/faculty_rsca/7031)
