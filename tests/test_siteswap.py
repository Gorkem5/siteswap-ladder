import pytest

from siteladder.siteswap import SiteswapError, parse, problems, is_valid


def test_parse_digits():
    p = parse("531")
    assert p.beats == ((5,), (3,), (1,))
    assert p.period == 3
    assert p.text == "531"


def test_parse_letters():
    p = parse("b97")
    assert p.beats == ((11,), (9,), (7,))
    assert p.balls() == 9


def test_parse_rejects_junk():
    with pytest.raises(SiteswapError):
        parse("5-3")
    with pytest.raises(SiteswapError):
        parse("")


def test_balls():
    assert parse("3").balls() == 3
    assert parse("441").balls() == 3
    assert parse("52").balls() is None


def test_valid_patterns():
    for s in ["3", "441", "531", "51", "423", "97531", "50505"]:
        assert is_valid(parse(s)), s


def test_zero_pattern_is_not_juggleable():
    assert not is_valid(parse("0"))
    assert not is_valid(parse("000"))


def test_multiplex_parse():
    p = parse("[34]1")
    assert p.beats == ((4, 3), (1,))
    assert p.period == 2
    assert p.balls() == 4
    assert p.text == "[43]1"
    assert is_valid(p)
    assert parse("[3]").text == "3"


def test_multiplex_errors():
    for bad in ["[]", "[30]", "[[3]]", "3]", "[3", "[34"]:
        with pytest.raises(SiteswapError):
            parse(bad)


def test_multiplex_collision():
    assert problems(parse("[34]2"))


def test_whitespace_and_case():
    assert parse(" 5 3 1 ").text == "531"
    assert parse("B97").text == "b97"


def test_collision():
    probs = problems(parse("543"))
    assert probs
    assert any("beat" in x for x in probs)


def test_bad_average():
    assert problems(parse("52"))
