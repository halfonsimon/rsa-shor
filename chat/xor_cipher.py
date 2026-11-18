"""
Step 2 - repeating-key XOR (learning only: this cipher is easy to break).

    c[i] = m[i] XOR key[i mod len(key)]

XOR undoes itself ((m ^ k) ^ k == m), so the same function encrypts and decrypts.
"""


def xor_bytes(data: bytes, key: bytes) -> bytes:
    """XOR each byte of data with the key, cycling through the key.

    Example: xor_bytes(b"hello", b"abc") == bytes([9, 7, 15, 13, 13])

    TODO: implement this. Check it with: python3 chat/xor_cipher.py
    (expected first line: encrypt(b'hello', b'abc') = b'09070f0d0d')
    """
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def encrypt(plaintext: bytes, key: bytes) -> bytes:
    """plaintext bytes -> XOR -> hex text (as bytes).

    The XOR output can contain any byte, including b"\\n", which would break
    our newline framing. Hex only uses 0-9 and a-f, so it is always safe to send.
    """
    return xor_bytes(plaintext, key).hex().encode("ascii")


def decrypt(hex_ciphertext: bytes, key: bytes) -> bytes:
    """hex text (as bytes) -> raw bytes -> XOR -> plaintext bytes."""
    return xor_bytes(bytes.fromhex(hex_ciphertext.decode("ascii")), key)


if __name__ == "__main__":
    # Quick self-check: python3 chat/xor_cipher.py
    c = encrypt(b"hello", b"abc")
    print("encrypt(b'hello', b'abc') =", c)          # b'09070f0d0d'
    print("decrypt back              =", decrypt(c, b"abc"))
    print("decrypt with wrong key    =", decrypt(c, b"abd"))
