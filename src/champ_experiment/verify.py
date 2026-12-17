"""Portable certificates and independent, direct collision replay.

Replay deliberately does not call Champ.matrix, multiply, or class-label logic.
Shared public generators, prime validation and message storage are the only
mathematical dependencies. A class label is untrusted explanatory metadata.
"""

from dataclasses import dataclass

from .champ import A, B, BitMessage, Matrix, validate_prime


@dataclass(frozen=True)
class Certificate:
    prime: int
    encoding: str
    first: BitMessage
    second: BitMessage
    digest_hex: str
    class_label: tuple[int, int, int] | None = None

    def to_dict(self) -> dict:
        def message(value):
            return {"hex": value.data.hex(), "bit_length": value.bit_length}

        return {
            "schema": 1,
            "prime": self.prime,
            "encoding": self.encoding,
            "first": message(self.first),
            "second": message(self.second),
            "digest_hex": self.digest_hex,
            "class_label": list(self.class_label) if self.class_label else None,
        }

    @classmethod
    def from_dict(cls, value: dict) -> "Certificate":
        try:
            if type(value["schema"]) is not int or value["schema"] != 1:
                raise ValueError("unsupported certificate schema")

            def message(record):
                return BitMessage(bytes.fromhex(record["hex"]), record["bit_length"])

            label = value.get("class_label")
            if label is not None:
                if len(label) != 3 or any(type(x) is not int for x in label):
                    raise ValueError("invalid class label metadata")
                label = tuple(label)
            result = cls(
                value["prime"],
                value["encoding"],
                message(value["first"]),
                message(value["second"]),
                value["digest_hex"],
                label,
            )
            if not isinstance(result.digest_hex, str):
                raise ValueError("digest_hex must be a string")
            return result
        except (KeyError, TypeError, AttributeError) as error:
            raise ValueError("malformed certificate") from error


@dataclass(frozen=True)
class Verification:
    matrix: Matrix
    digest_hex: str
    bit_length: int


def verify(certificate: Certificate) -> Verification:
    """Raise ValueError unless distinct equal-length messages fully collide."""
    prime = certificate.prime
    validate_prime(prime)
    if certificate.encoding not in ("little", "big"):
        raise ValueError("invalid certificate encoding")
    if certificate.first == certificate.second:
        raise ValueError("messages must be distinct")
    if certificate.first.bit_length != certificate.second.bit_length:
        raise ValueError("messages must have equal bit lengths")

    def replay(message):
        a, b, c, d = 1, 0, 0, 1
        for index in range(message.bit_length):
            bit = (message.data[index // 8] >> (7 - index % 8)) & 1
            e, f, g, h = B if bit else A
            a, b, c, d = (
                (a * e + b * g) % prime,
                (a * f + b * h) % prime,
                (c * e + d * g) % prime,
                (c * f + d * h) % prime,
            )
        width = (prime.bit_length() + 7) // 8
        # Fermat inversion, separately from the model's extended-Euclid inversion.
        digest = b"".join(
            (pow(x, prime - 2, prime) if x else 0).to_bytes(width, certificate.encoding)
            for x in (a, c, b, d)
        )
        return (a, b, c, d), digest

    first_matrix, first_digest = replay(certificate.first)
    second_matrix, second_digest = replay(certificate.second)
    if first_matrix != second_matrix or first_digest != second_digest:
        raise ValueError("messages do not collide")
    if first_digest.hex() != certificate.digest_hex:
        raise ValueError("recorded digest does not match replay")
    return Verification(first_matrix, first_digest.hex(), certificate.first.bit_length)
