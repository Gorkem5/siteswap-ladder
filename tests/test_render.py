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


def test_well_formed_and_title_escaped():
    svg = ladder_svg(parse("441"), title="a <b> & c")
    root = ET.fromstring(svg)
    assert root.tag.endswith("svg")
    assert "a &lt;b&gt; &amp; c" in svg


def test_zeros_have_no_arcs():
    p = parse("50505")
    lead, throws = track(p, display_beats(p))
    assert len(paths(ladder_svg(p))) == len(lead) + len(throws)
