"""Unkeyed, byte-aligned MD6-512 in parallel tree mode."""
from math import isqrt

MASK = (1 << 64) - 1
Q_NUMBER = isqrt(6 << 1920) - (2 << 960)
Q = [(Q_NUMBER >> shift) & MASK for shift in range(896, -1, -64)]
RIGHT = (10, 5, 13, 10, 11, 12, 2, 7, 14, 15, 7, 13, 11, 7, 6, 12)
LEFT = (11, 24, 9, 16, 15, 9, 27, 15, 6, 2, 29, 8, 15, 5, 31, 9)


def compress(chunk, level, index, final):
    node = (level << 56) | index
    pad_bits = (512 - len(chunk)) * 8
    control = (168 << 48) | (64 << 40) | (int(final) << 36) | (pad_bits << 20) | 512
    payload = chunk.ljust(512, b"\0")
    words = Q + [0] * 8 + [node, control]
    words += [int.from_bytes(payload[i:i+8], "big") for i in range(0, 512, 8)]
    constant = 0x0123456789ABCDEF
    for _ in range(168):
        for right, left in zip(RIGHT, LEFT):
            x = (constant ^ words[-89] ^ words[-17]
                 ^ (words[-18] & words[-21]) ^ (words[-31] & words[-67]))
            x ^= x >> right
            words.append((x ^ (x << left)) & MASK)
        constant = ((constant << 1) ^ (constant >> 63) ^ (constant & Q[0])) & MASK
    return b"".join(word.to_bytes(8, "big") for word in words[-16:])


def md6_512(message):
    level = 1
    while True:
        chunks = [message[i:i+512] for i in range(0, len(message), 512)] or [b""]
        if len(chunks) == 1:
            return compress(chunks[0], level, 0, True)[-64:]
        message = b"".join(compress(chunk, level, i, False)
                           for i, chunk in enumerate(chunks))
        level += 1
