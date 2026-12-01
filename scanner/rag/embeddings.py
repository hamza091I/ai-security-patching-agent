"""Turn text into a 256-number vector for similarity search.

This is a "hashing" embedding: words and code fragments are hashed into
buckets. It needs no model download, is fast, and works well for matching
code to known vulnerability patterns. Swap `embed` for a model later if
you need more semantic matching; the database column stays the same.
"""
import hashlib
import math
import re

from scanner.models import EMBEDDING_SIZE

_WORDS = re.compile(r"[A-Za-z_][A-Za-z0-9_]+|[(){}\[\].=+*/<>!&|]")


def _bucket(token):
    digest = hashlib.blake2b(token.encode(), digest_size=8).digest()
    number = int.from_bytes(digest, "little")
    return number % EMBEDDING_SIZE, (1.0 if number >> 63 else -1.0)


def embed(text):
    vector = [0.0] * EMBEDDING_SIZE
    tokens = [t.lower() for t in _WORDS.findall(text or "")]
    grams = tokens + [f"{a} {b}" for a, b in zip(tokens, tokens[1:])]
    for token in grams:
        index, sign = _bucket(token)
        vector[index] += sign
    length = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / length for v in vector]
