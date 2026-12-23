import xml.etree.ElementTree as ET
from pathlib import Path

from siteladder.sheet import build_sheets, read_patterns

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "three-ball.txt"


def test_read_patterns_names_and_comments():
    entries, warnings = read_patterns("# hi\n531 | one-up\n\n3  # trailing\n")
    assert [(p.text, n) for p, n in entries] == [("531", "one-up"), ("3", "")]
    assert warnings == []


def test_read_patterns_warns_on_bad_lines():
    entries, warnings = read_patterns("531\n543\n5-3\n441\n")
    assert [p.text for p, _ in entries] == ["531", "441"]
    assert len(warnings) == 2
    assert "line 2" in warnings[0]
    assert "line 3" in warnings[1]


def test_pagination():
    entries, _ = read_patterns("3\n" * 13)
    pages = build_sheets(entries)
    assert len(pages) == 3
    for svg in pages:
        ET.fromstring(svg)


def test_example_file_is_all_valid():
    entries, warnings = read_patterns(EXAMPLE.read_text(encoding="utf-8"))
    assert warnings == []
    assert len(entries) == 9
    pages = build_sheets(entries, title="a & b")
    assert len(pages) == 2
    assert "a &amp; b" in pages[0]


def test_cli_rejects_zero_columns(tmp_path):
    from siteladder.cli import main
    out = tmp_path / "x.svg"
    assert main(["sheet", str(EXAMPLE), "-o", str(out), "--cols", "0"]) == 1
    assert not out.exists()


def test_bom_and_crlf_file(tmp_path):
    from siteladder.cli import main
    src = tmp_path / "p.txt"
    src.write_bytes(b"\xef\xbb\xbf531 | one-up\r\n441\r\n")
    out = tmp_path / "o.svg"
    assert main(["sheet", str(src), "-o", str(out)]) == 0
    assert out.read_text(encoding="utf-8").count("<clipPath") == 2


def test_cli_writes_numbered_pages(tmp_path):
    from siteladder.cli import main
    out = tmp_path / "s.svg"
    assert main(["sheet", str(EXAMPLE), "-o", str(out)]) == 0
    assert (tmp_path / "s-1.svg").exists()
    assert (tmp_path / "s-2.svg").exists()


def test_unique_clip_ids_per_page():
    entries, _ = read_patterns("3\n441\n531\n")
    svg = build_sheets(entries)[0]
    ids = [el.get("id") for el in ET.fromstring(svg).iter() if el.get("id")]
    assert len(ids) == len(set(ids)) == 3
