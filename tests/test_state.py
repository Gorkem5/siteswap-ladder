import pytest

from siteladder.siteswap import SiteswapError, parse
from siteladder.state import (initial_state, is_ground, is_prime, next_state,
                              state_sequence, state_text, track)


def test_ground_state_three_balls():
    assert initial_state(parse("3")) == (1, 1, 1)
    assert is_ground(parse("3"))
    assert not is_ground(parse("51"))


def test_state_text():
    assert state_text(initial_state(parse("531"))) == "xxx--"
    assert state_text((1, 0, 1)) == "x-x"


def test_state_sequence_returns_to_start():
    for s in ["531", "441", "423", "3", "51"]:
        p = parse(s)
        seq = state_sequence(p)
        last = next_state(seq[-1], p.beats[-1])
        assert last == seq[0], s


def test_prime():
    assert is_prime(parse("531"))
    assert is_prime(parse("3"))
    # 51414 passes through the ground state twice? no - 441 is the simple example
    assert not is_prime(parse("5313"))  # not valid, just make sure no crash


def test_track_three_cascade():
    lead, throws = track(parse("3"), 6)
    assert len(lead) == 3
    assert [t.height for t in throws] == [3] * 6
    # each ball comes back every 3 beats
    by_ball = {}
    for t in throws:
        by_ball.setdefault(t.ball, []).append(t.beat)
    assert by_ball == {0: [0, 3], 1: [1, 4], 2: [2, 5]}


def test_track_531_balls_stay_in_orbit():
    lead, throws = track(parse("531"), 6)
    # the ball thrown as a 1 lands at the next beat and is thrown again
    for t in throws:
        again = [u for u in throws if u.ball == t.ball and u.beat == t.land]
        if t.land < 6:
            assert len(again) == 1


def test_track_with_zeros():
    lead, throws = track(parse("50505"), 10)
    assert [t.beat for t in throws] == [0, 2, 4, 5, 7, 9]
    assert len(lead) == 3
    assert all(t.land >= 0 for t in lead)


def test_multiplex_state_and_tracking():
    p = parse("[34]1")
    st = initial_state(p)
    assert st == (2, 1, 1, 0)
    lead, throws = track(p, 4)
    assert len(lead) == 4
    assert len(throws) == 6
    # every ball that lands is thrown again on that beat
    for t in throws:
        if t.land < 4:
            assert any(u.ball == t.ball and u.beat == t.land for u in throws)


def test_next_state_mismatch():
    with pytest.raises(SiteswapError):
        next_state((1, 1, 1), (3, 3))
    with pytest.raises(SiteswapError):
        next_state((0, 1, 1), (3,))


def test_hands_alternate():
    _, throws = track(parse("3"), 4)
    assert [t.hand for t in throws] == [0, 1, 0, 1]
