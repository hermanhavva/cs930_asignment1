"""Exact CHAMP arithmetic. Matrices are row-major four-tuples.

Messages have canonical MSB-first storage: exact byte count and zero unused
trailing bits. Field elements are serialized column-first, with explicit endian.
"""

from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

Matrix = tuple[int, int, int, int]
Encoding = Literal["little", "big"]
IDENTITY: Matrix = (1, 0, 0, 1)
A: Matrix = (-2, 1, 4, -3)
B: Matrix = (-5, 2, -6, 2)
REVERSAL_FORM: Matrix = (22, -14, -14, 9)
CHAMP512_PRIME = 2**128 - 15449
CHAMP1024_PRIME = 2**256 - 36113


@lru_cache(maxsize=128)
def validate_prime(prime: int) -> None:
    """Accept odd primes below 2**64 or either submitted CHAMP prime.

    Miller-Rabin bases below are deterministic on the unsigned 64-bit range.
    Larger arbitrary parameters are rejected rather than called proven primes.
    """
    if type(prime) is not int or prime < 3 or prime % 2 == 0:
        raise ValueError("prime must be an odd prime")
    if prime in (CHAMP512_PRIME, CHAMP1024_PRIME):
        return
    if prime >= 2**64:
        raise ValueError("unsupported prime: use <2**64 or a submitted CHAMP prime")
    d, s = prime - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for base in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if base % prime == 0:
            continue
        x = pow(base, d, prime)
        if x in (1, prime - 1):
            continue
        for _ in range(s - 1):
            x = x * x % prime
            if x == prime - 1:
                break
        else:
            raise ValueError("modulus is composite")


@dataclass(frozen=True)
class BitMessage:
    data: bytes
    bit_length: int

    def __post_init__(self) -> None:
        if not isinstance(self.data, bytes) or type(self.bit_length) is not int:
            raise ValueError("message requires bytes and an integer bit length")
        if self.bit_length < 0 or len(self.data) != (self.bit_length + 7) // 8:
            raise ValueError("byte count does not match bit length")
        unused = (-self.bit_length) % 8
        if unused and self.data[-1] & ((1 << unused) - 1):
            raise ValueError("unused trailing bits must be zero")

    @classmethod
    def from_bits(cls, bits: str) -> "BitMessage":
        if not isinstance(bits, str) or any(bit not in "01" for bit in bits):
            raise ValueError("expected a binary string")
        padding = (-len(bits)) % 8
        data = int(bits + "0" * padding, 2) if bits else 0
        return cls(data.to_bytes((len(bits) + 7) // 8, "big"), len(bits))

    def bits(self):
        for index in range(self.bit_length):
            yield (self.data[index // 8] >> (7 - index % 8)) & 1

    def to_bits(self) -> str:
        return "".join(str(bit) for bit in self.bits())

    def __add__(self, other: "BitMessage") -> "BitMessage":
        return BitMessage.from_bits(self.to_bits() + other.to_bits())


def multiply(left: Matrix, right: Matrix, prime: int) -> Matrix:
    a, b, c, d = left
    e, f, g, h = right
    return (
        (a * e + b * g) % prime,
        (a * f + b * h) % prime,
        (c * e + d * g) % prime,
        (c * f + d * h) % prime,
    )


def transpose(matrix: Matrix) -> Matrix:
    a, b, c, d = matrix
    return a, c, b, d


def inverse(matrix: Matrix, prime: int) -> Matrix:
    a, b, c, d = matrix
    scale = pow((a * d - b * c) % prime, -1, prime)
    return tuple(x * scale % prime for x in (d, -b, -c, a))


@dataclass(frozen=True)
class Champ:
    prime: int
    encoding: Encoding = "little"

    def __post_init__(self) -> None:
        validate_prime(self.prime)
        if self.encoding not in ("little", "big"):
            raise ValueError("encoding must be little or big")

    def matrix(self, message: BitMessage) -> Matrix:
        result = IDENTITY
        for bit in message.bits():
            result = multiply(result, B if bit else A, self.prime)
        return result

    def finalize(self, matrix: Matrix) -> bytes:
        width = (self.prime.bit_length() + 7) // 8
        entries = (matrix[0], matrix[2], matrix[1], matrix[3])
        return b"".join(
            (pow(x % self.prime, -1, self.prime) if x % self.prime else 0).to_bytes(
                width, self.encoding
            )
            for x in entries
        )

    def digest(self, message: BitMessage) -> bytes:
        return self.finalize(self.matrix(message))
