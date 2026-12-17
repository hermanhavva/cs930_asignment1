from dataclasses import replace

import pytest

from champ_experiment.attack import class_label, half_word_length, search
from champ_experiment.champ import BitMessage, Champ, multiply
from champ_experiment.verify import Certificate, verify


def test_teaching_fixture_and_class():
    model = Champ(101)
    p, q = "00001100110000", "00000111100000"
    x, y = model.matrix(BitMessage.from_bits(p)), model.matrix(BitMessage.from_bits(q))
    assert x == (36, 88, 9, 17) and y == (65, 63, 3, 25)
    assert class_label(x, 101) == class_label(y, 101) == (1, 89, 86)
    assert multiply(x, y, 101) == multiply(y, x, 101) == (79, 24, 30, 83)


@pytest.mark.parametrize("prime", [3, 5, 13, 101, 1009])
def test_class_search_and_replay(prime):
    model = Champ(prime)
    # A repeated class must occur by p+3 distinct candidates.
    result = search(model, seed=42, max_samples=prime + 3, timeout_seconds=10)
    assert result.status == "complete"
    assert result.unique_samples <= prime + 3
    assert result.stored_records == result.unique_samples - 1
    certificate = Certificate.from_dict(result.certificate.to_dict())
    replay = verify(certificate)
    assert replay.bit_length == 4 * half_word_length(prime)
    again = search(model, seed=42, max_samples=prime + 3, timeout_seconds=10)
    assert again.certificate == certificate
    assert again.unique_samples == result.unique_samples
    assert again.duplicate_draws == result.duplicate_draws


def test_scalar_and_normalized_labels():
    assert class_label((4, 0, 0, 4), 101) == (0, 0, 0)
    x = (7, 2, 6, 3)
    assert class_label(x, 101) == class_label(tuple(3 * v for v in x), 101)
    assert class_label((0, 3, 4, 0), 101) == (0, 1, 35)


def test_budget_outcomes_and_validation():
    model = Champ(101)
    result = search(model, seed=1, max_samples=1, timeout_seconds=10)
    assert result.status == "exhausted" and result.unique_samples == 1
    assert result.certificate is None
    assert search(model, seed=1, max_samples=10, timeout_seconds=0).unique_samples == 0
    for kwargs in [
        {"max_samples": 0},
        {"timeout_seconds": -1},
        {"timeout_seconds": float("nan")},
    ]:
        options = dict(seed=1, max_samples=10, timeout_seconds=1) | kwargs
        with pytest.raises(ValueError):
            search(model, **options)


def test_reject_forged_certificates():
    good = search(Champ(101), seed=0, max_samples=104, timeout_seconds=10).certificate
    assert good is not None
    with pytest.raises(ValueError, match="distinct"):
        verify(replace(good, second=good.first))
    with pytest.raises(ValueError, match="digest"):
        verify(replace(good, digest_hex="00"))
    # This particular changed first bit is explicitly checked, not a claim that
    # every one-bit modification universally destroys every collision.
    bits = good.first.to_bits()
    bad_message = BitMessage.from_bits(str(1 - int(bits[0])) + bits[1:])
    with pytest.raises(ValueError, match="do not collide"):
        verify(replace(good, first=bad_message))
    with pytest.raises(ValueError):
        Certificate.from_dict({"schema": 9})
    bad = good.to_dict()
    bad["first"]["bit_length"] = -1
    with pytest.raises(ValueError):
        Certificate.from_dict(bad)
    # Labels explain the search but are not used as verification evidence.
    assert verify(replace(good, class_label=(7, 8, 9))) == verify(good)


def test_duplicate_draws_do_not_count_as_unique_samples(monkeypatch):
    import champ_experiment.attack as attack

    draws = iter([0, 0, 1])

    class ControlledRandom:
        def __init__(self, seed):
            pass

        def getrandbits(self, length):
            return next(draws)

    monkeypatch.setattr(attack.random, "Random", ControlledRandom)
    result = search(Champ(101), seed=0, max_samples=2, timeout_seconds=10)
    assert result.unique_samples == 2
    assert result.duplicate_draws == 1


def test_timeout_after_one_sample_preserves_counters(monkeypatch):
    import champ_experiment.attack as attack

    clock = iter([0.0, 0.0, 2.0, 2.0])
    monkeypatch.setattr(attack, "perf_counter", lambda: next(clock))
    result = search(Champ(101), seed=0, max_samples=100, timeout_seconds=1)
    assert result.status == "exhausted"
    assert result.unique_samples == result.stored_records == 1
    assert result.certificate is None
