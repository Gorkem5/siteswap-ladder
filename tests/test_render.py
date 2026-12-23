import xml.etree.ElementTree as ET

from siteladder.render import display_beats, ladder_svg
from siteladder.siteswap import parse
from siteladder.state import track

NS = {"s": "http://www.w3.org/2000/svg"}


def paths(svg):
    root = ET.fromstring(svg)
    return root.findall(".//s:path", NS)


def test_display_beats():
    assert display_beats(parse("3")) == 2
    assert display_beats(parse("531")) == 6
    assert display_beats(parse("51")) == 2
    assert display_beats(parse("97531")) == 10


def test_one_arc_per_throw():
    p = parse("531")
    lead, throws = track(p, display_beats(p))
    svg = ladder_svg(p)
    assert len(paths(svg)) == len(lead) + len(throws)


def test_arc_ends_on_landing_row():
    # 441: every arc should end at a row centre (y0 + (beat + .5) * dy)
    p = parse("441")
    svg = ladder_svg(p)
    ys = set()
    for el in paths(svg):
        last = el.get("d").split()[-1]
        ys.add(float(last))
    # y0 = 16 + 7 = 23, dy = 9; 6 rows -> centres at 27.5, 36.5, ...
    for y in ys:
        k = (y - 23) / 9 - 0.5
        assert abs(k - round(k)) < 0.01


def test_equal_multiplex_arcs_dont_overlap():
    p = parse("[33]")
    ds = [el.get("d") for el in paths(ladder_svg(p))]
    assert len(ds) == len(set(ds))


def test_mono_has_no_colours_and_uses_dashes():
    svg = ladder_svg(parse("531"), mono=True)
    assert "#d55e00" not in svg
    assert "stroke-dasharray" in svg
    # the colour version has no dashes on arcs
    assert "stroke-dasharray" not in ladder_svg(parse("531"))
    ET.fromstring(svg)


def test_well_formed_and_title_escaped():
    svg = ladder_svg(parse("441"), title="a <b> & c")
    root = ET.fromstring(svg)
    assert root.tag.endswith("svg")
    assert "a &lt;b&gt; &amp; c" in svg


def test_zeros_have_no_arcs():
    p = parse("50505")
    lead, throws = track(p, display_beats(p))
    assert len(paths(ladder_svg(p))) == len(lead) + len(throws)
