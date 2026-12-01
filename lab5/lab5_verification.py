"""Lab 5: RSA, ElGamal and Diffie-Hellman"""

import hashlib
import json
from pathlib import Path

# primes and secret numbers already chosen for the report
file_path = Path(__file__).with_name("recorded_values.json")
with open(file_path, encoding="utf-8") as file:
    values = json.load(file)


# 1. Convert the message: text -> ASCII bytes -> hex -> decimal
message = values["message"]
message_bytes = message.encode("ascii")
message_length = len(message_bytes)
message_hex = message_bytes.hex().upper()
m = int(message_hex, 16)

print("\n1. Message Conversion")
print("Message:", message)
print("ASCII codes:", list(message_bytes))
print("Hexadecimal:", message_hex)
print("Decimal number m:", m)

# 2. RSA: calculate the keys, encrypt, then decrypt
rsa_p = values["pR"]
rsa_q = values["qR"]
e = values["e"]

n = rsa_p * rsa_q
phi = (rsa_p - 1) * (rsa_q - 1)
d = pow(e, -1, phi)

rsa_ciphertext = pow(m, e, n)
rsa_decrypted = pow(rsa_ciphertext, d, n)
rsa_bytes = rsa_decrypted.to_bytes(message_length, "big")
rsa_text = rsa_bytes.decode("ascii")

print("\n2. RSA")
print("Prime p:", rsa_p)
print("Prime q:", rsa_q)
print("Modulus n = p * q:", n)
print("Modulus length in bits:", n.bit_length())
print("phi = (p - 1) * (q - 1):", phi)
print("Public exponent e:", e)
print("Private exponent d:", d)
print("Ciphertext = m ** e mod n:", rsa_ciphertext)
print("Decrypted number = ciphertext ** d mod n:", rsa_decrypted)
print("Recovered text:", rsa_text)

# 3. ElGamal: use the given p and g, a private key x and a random k
p = values["p"]
g = values["g"]
x = values["x"]
k = values["k"]

# Key generation
y = pow(g, x, p)

# Encryption, send the pair (c1, c2)
c1 = pow(g, k, p)
encryption_mask = pow(y, k, p)
c2 = (m * encryption_mask) % p

# Decryption, recreate the mask and multiply by its modular inverse
decryption_mask = pow(c1, x, p)
inverse_mask = pow(decryption_mask, -1, p)
elgamal_decrypted = (c2 * inverse_mask) % p
elgamal_bytes = elgamal_decrypted.to_bytes(message_length, "big")
elgamal_text = elgamal_bytes.decode("ascii")

print("\n3. ElGamal")
print("Given prime p:", p)
print("Generator g:", g)
print("Private exponent x:", x)
print("Encryption exponent k:", k)
print("Public value y = g ** x mod p:", y)
print("c1 = g ** k mod p:", c1)
print("Encryption mask = y ** k mod p:", encryption_mask)
print("c2 = m * mask mod p:", c2)
print("Decryption mask = c1 ** x mod p:", decryption_mask)
print("Inverse of the mask:", inverse_mask)
print("Decrypted number = c2 * inverse_mask mod p:", elgamal_decrypted)
print("Recovered text:", elgamal_text)

# 4. Diffie-Hellman: Alice and Bob calculate the same shared secret
alice_secret = values["a"]
bob_secret = values["b"]

alice_public = pow(g, alice_secret, p)
bob_public = pow(g, bob_secret, p)

alice_shared = pow(bob_public, alice_secret, p)
bob_shared = pow(alice_public, bob_secret, p)

# Encode each shared secret as 256 big-endian bytes then hash it
alice_shared_bytes = alice_shared.to_bytes(256, "big")
bob_shared_bytes = bob_shared.to_bytes(256, "big")
alice_aes_key = hashlib.sha256(alice_shared_bytes).digest()
bob_aes_key = hashlib.sha256(bob_shared_bytes).digest()

print("\n4. Diffie-Hellman")
print("Alice's private exponent a:", alice_secret)
print("Bob's private exponent b:", bob_secret)
print("Alice's public value A:", alice_public)
print("Bob's public value B:", bob_public)
print("Alice's shared secret = B ** a mod p:", alice_shared)
print("Bob's shared secret = A ** b mod p:", bob_shared)
print("Same shared secret:", alice_shared == bob_shared)
print("Alice's AES key:", alice_aes_key.hex().upper())
print("Bob's AES key:", bob_aes_key.hex().upper())
print("Same AES key:", alice_aes_key == bob_aes_key)
print("AES key length in bits:", len(alice_aes_key) * 8)
