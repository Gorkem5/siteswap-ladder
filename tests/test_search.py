import pytest

from siteladder.search import generate
from siteladder.siteswap import is_valid


def texts(**kw):
    return [p.text for p in generate(**kw)]


def test_three_balls_period_three():
    assert texts(balls=3, period=3, max_height=5) == ["531", "522", "504", "441", "423"]


def test_all_valid_and_right_ball_count():
    for p in generate(4, 4, 7):
        assert is_valid(p)
        assert p.balls() == 4


def test_no_repeated_rotations():
    got = texts(balls=3, period=4, max_height=6)
    seen = set()
    for t in got:
        key = min(t[i:] + t[:i] for i in range(len(t)))
        assert key not in seen
        seen.add(key)


def test_primes_only():
    primes = texts(balls=3, period=3, max_height=5, primes_only=True)
    assert "423" not in primes
    assert "531" in primes


def test_period_one():
    assert texts(balls=4, period=1, max_height=6) == ["4"]


def test_limit():
    assert len(generate(5, 8, 10, limit=7)) == 7
    # the huge one returns quickly now
    assert len(generate(7, 10, 14, limit=3)) == 3


def test_bad_arguments():
    with pytest.raises(ValueError):
        generate(3, 3, 40)
    with pytest.raises(ValueError):
        generate(3, 3, 5, min_height=6)
    with pytest.raises(ValueError):
        generate(0, 3, 5)


def test_min_height_drops_zeros():
    got = texts(balls=3, period=3, max_height=5, min_height=1)
    assert got == ["531", "522", "441", "423"]
