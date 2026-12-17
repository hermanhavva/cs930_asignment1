"""Bounded, seeded commuting-palindrome search with no filesystem effects."""

import random
from dataclasses import dataclass
from time import perf_counter

from .champ import BitMessage, Champ, Matrix
from .verify import Certificate, verify


def class_label(matrix: Matrix, prime: int) -> tuple[int, int, int]:
    """Canonical projective traceless triple; zero identifies scalar matrices."""
    a, b, c, d = matrix
    triple = ((a - d) % prime, 2 * b % prime, 2 * c % prime)
    scale = next((pow(x, -1, prime) for x in triple if x), 0)
    return tuple(x * scale % prime for x in triple)


def half_word_length(prime: int) -> int:
    return (2 * (prime + 2) - 1).bit_length()


@dataclass(frozen=True)
class SearchResult:
    status: str
    unique_samples: int
    duplicate_draws: int
    stored_records: int
    elapsed_seconds: float
    certificate: Certificate | None


def search(
    model: Champ, *, seed: int, max_samples: int, timeout_seconds: float
) -> SearchResult:
    """Draw distinct uniform half-words, returning a verified collision or budget.

    Each unique sample hashes the full palindrome directly. Storage counts
    dictionary records; it excludes the separate half-word duplicate set.
    Timeout is checked between draws (one evaluation may overrun the budget).
    """
    if type(seed) is not int or type(max_samples) is not int or max_samples < 1:
        raise ValueError("seed and positive max_samples must be integers")
    if not 0 <= timeout_seconds < float("inf"):
        raise ValueError("timeout_seconds must be finite and nonnegative")
    rng = random.Random(seed)
    length = half_word_length(model.prime)
    seen: set[int] = set()
    classes: dict[tuple[int, int, int], str] = {}
    duplicates = 0
    started = perf_counter()
    while len(seen) < min(max_samples, 1 << length):
        if perf_counter() - started >= timeout_seconds:
            break
        half = rng.getrandbits(length)
        if half in seen:
            duplicates += 1
            continue
        seen.add(half)
        bits = f"{half:0{length}b}"
        palindrome = bits + bits[::-1]
        product = model.matrix(BitMessage.from_bits(palindrome))
        label = class_label(product, model.prime)
        if label in classes:
            previous = classes[label]
            first = BitMessage.from_bits(previous + palindrome)
            second = BitMessage.from_bits(palindrome + previous)
            certificate = Certificate(
                model.prime,
                model.encoding,
                first,
                second,
                model.digest(first).hex(),
                label,
            )
            verify(certificate)
            return SearchResult(
                "complete",
                len(seen),
                duplicates,
                len(classes),
                perf_counter() - started,
                certificate,
            )
        classes[label] = palindrome
    return SearchResult(
        "exhausted", len(seen), duplicates, len(classes), perf_counter() - started, None
    )
