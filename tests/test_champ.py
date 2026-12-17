import random

import pytest

from champ_experiment.champ import (
    CHAMP512_PRIME,
    CHAMP1024_PRIME,
    IDENTITY,
    REVERSAL_FORM,
    BitMessage,
    Champ,
    inverse,
    multiply,
    transpose,
)


@pytest.mark.parametrize("prime", [3, 13, 101, CHAMP512_PRIME, CHAMP1024_PRIME])
def test_algebraic_invariants(prime):
    model = Champ(prime)
    rng = random.Random(810)
    s = REVERSAL_FORM
    si = inverse(s, prime)
    for length in [0, 1, 7, 8, 9, 36]:
        bits = "".join(str(rng.randrange(2)) for _ in range(length))
        message = BitMessage.from_bits(bits)
        x = model.matrix(message)
        assert (x[0] * x[3] - x[1] * x[2]) % prime == pow(2, length, prime)
        reversed_x = model.matrix(BitMessage.from_bits(bits[::-1]))
        assert reversed_x == multiply(multiply(si, transpose(x), prime), s, prime)
        palindrome = model.matrix(BitMessage.from_bits(bits + bits[::-1]))
        assert palindrome == multiply(x, reversed_x, prime)
        other = BitMessage.from_bits("001")
        assert model.matrix(message + other) == multiply(x, model.matrix(other), prime)
    assert model.matrix(BitMessage.from_bits("")) == IDENTITY


@pytest.mark.parametrize("bits", ["", "0", "1", "0000101", "10101010", "000000001"])
def test_bit_roundtrip(bits):
    message = BitMessage.from_bits(bits)
    assert message.to_bits() == bits
    assert message.bit_length == len(bits)


@pytest.mark.parametrize(
    "data,length", [(b"", 1), (b"\x80", 0), (b"\x81", 1), (b"", -1), (b"", True)]
)
def test_invalid_storage(data, length):
    with pytest.raises(ValueError):
        BitMessage(data, length)


@pytest.mark.parametrize("prime", [2, 0, -3, 9, 341, 3215031751, 2**64 + 13, True])
def test_invalid_modulus(prime):
    with pytest.raises(ValueError):
        Champ(prime)


def test_encoding_and_zero_finalization():
    prime = 65537
    matrix = (1, 0, 2, 3)
    little = Champ(prime, "little").finalize(matrix)
    big = Champ(prime, "big").finalize(matrix)
    assert len(little) == 12
    assert little[:3] == b"\x01\x00\x00"
    assert little[6:9] == b"\x00" * 3
    assert big == b"".join(little[i : i + 3][::-1] for i in range(0, 12, 3))
    assert Champ(CHAMP512_PRIME).digest(BitMessage.from_bits("0")).__len__() == 64
    assert len(Champ(CHAMP1024_PRIME).digest(BitMessage.from_bits("0"))) == 128
    with pytest.raises(ValueError):
        Champ(101, "middle")


def test_paper_fixture():
    # Slaughter, CHAMPing at the Bit, Section 5; external fixture, not our search.
    prime = 54214950071
    a = "010110111001001110001101100110100101"
    b = "011101110001101111011101110110100000"
    p, q = a + a[::-1], b + b[::-1]
    first, second = BitMessage.from_bits(p + q), BitMessage.from_bits(q + p)
    model = Champ(prime)
    expected = (37275322184, 41540854233, 46507229653, 22313848993)
    assert first != second and first.bit_length == second.bit_length == 144
    assert model.matrix(first) == model.matrix(second) == expected
    digest = model.digest(first)
    assert digest == model.digest(second)
    entries = tuple(
        int.from_bytes(digest[i : i + 5], "little") for i in range(0, 20, 5)
    )
    assert entries == (26517283122, 34482230083, 27118424653, 30530760360)
