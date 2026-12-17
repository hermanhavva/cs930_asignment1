"""Exhaustive small-field checks and independent replay regressions."""

from collections import defaultdict
from dataclasses import replace
from itertools import product

import pytest

from champ_experiment.attack import class_label, half_word_length
from champ_experiment.champ import BitMessage, Champ, multiply
from champ_experiment.verify import Certificate, verify


@pytest.mark.parametrize("prime", [3, 5, 7, 13, 17])
def test_every_small_field_palindrome_class_commutes(prime):
    model = Champ(prime)
    groups = defaultdict(list)
    length = half_word_length(prime)
    for half in product("01", repeat=length):
        bits = "".join(half)
        palindrome = BitMessage.from_bits(bits + bits[::-1])
        matrix = model.matrix(palindrome)
        groups[class_label(matrix, prime)].append((palindrome, matrix))
    assert len(groups) <= prime + 2
    for group in groups.values():
        first, x = group[0]
        for second, y in group[1:]:
            assert first != second
            assert multiply(x, y, prime) == multiply(y, x, prime)
            left, right = first + second, second + first
            assert left != right
            assert model.digest(left) == model.digest(right)
            verify(Certificate(prime, "little", left, right, model.digest(left).hex()))


def test_replay_does_not_use_model_or_search(monkeypatch):
    import champ_experiment.attack as attack
    import champ_experiment.champ as champ

    def forbidden(*args, **kwargs):
        raise AssertionError("replay depended on model/search implementation")

    certificate = Certificate(
        101,
        "little",
        BitMessage(bytes.fromhex("6bd6d42b"), 32),
        BitMessage(bytes.fromhex("d42b6bd6"), 32),
        "6263373c",
    )
    monkeypatch.setattr(Champ, "matrix", forbidden)
    monkeypatch.setattr(Champ, "digest", forbidden)
    monkeypatch.setattr(champ, "multiply", forbidden)
    monkeypatch.setattr(attack, "class_label", forbidden)
    assert verify(certificate).matrix == (67, 90, 50, 32)


@pytest.mark.parametrize("encoding", ["little", "big"])
def test_paper_fixture_independent_replay(encoding):
    a = "010110111001001110001101100110100101"
    b = "011101110001101111011101110110100000"
    p, q = a + a[::-1], b + b[::-1]
    entries = (26517283122, 34482230083, 27118424653, 30530760360)
    digest = b"".join(x.to_bytes(5, encoding) for x in entries).hex()
    certificate = Certificate(
        54214950071,
        encoding,
        BitMessage.from_bits(p + q),
        BitMessage.from_bits(q + p),
        digest,
    )
    assert verify(certificate).matrix == (
        37275322184,
        41540854233,
        46507229653,
        22313848993,
    )
    with pytest.raises(ValueError, match="equal bit lengths"):
        verify(replace(certificate, second=BitMessage.from_bits(q + p + "0")))
