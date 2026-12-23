"""A4 practice sheets: several ladder diagrams per page."""

from xml.sax.saxutils import escape

from .render import ladder_group
from .siteswap import SiteswapError, parse, problems
from .state import initial_state, is_prime, state_text

PAGE_W, PAGE_H = 210.0, 297.0
MARGIN = 12.0
GAP = 5.0
HEAD = 14.0


def read_patterns(text):
    """Parse a patterns file.

    One pattern per line, optionally `531 | name`. `#` starts a comment.
    Returns (entries, warnings) where entries is a list of (Pattern, name).
    """
    entries = []
    warnings = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if "|" in line:
            left, name = (s.strip() for s in line.split("|", 1))
        else:
            left, name = line, ""
        try:
            p = parse(left)
        except SiteswapError as e:
            warnings.append(f"line {lineno}: {left!r}: {e}")
            continue
        probs = problems(p)
        if probs:
            warnings.append(f"line {lineno}: {p.text}: {probs[0]}")
            continue
        entries.append((p, name))
    return entries, warnings


def _cell(p, name, x, y, w, h, uid, mono=False):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="none" '
           'stroke="#ccc" stroke-width="0.3"/>']
    out.append(f'<text x="{x + 4}" y="{y + 8}" font-size="7" font-weight="bold">'
               f'{escape(p.text)}</text>')
    if name:
        # FIXME: long names run into the siteswap text, should truncate or shrink
        out.append(f'<text x="{x + w - 4}" y="{y + 7.5}" font-size="3.6" text-anchor="end" '
                   f'fill="#444">{escape(name)}</text>')
    kind = "prime" if is_prime(p) else "composite"
    info = f"{p.balls()} balls, period {p.period}, {kind}, start {state_text(initial_state(p))}"
    out.append(f'<text x="{x + 4}" y="{y + 12.5}" font-size="2.8" fill="#666">{escape(info)}</text>')
    body, _ = ladder_group(p, x, y + 13, w, h - 14, uid=uid, mono=mono)
    out.append(body)
    return "\n".join(out)


def build_sheets(entries, title="Siteswap practice", cols=2, rows=3, mono=False):
    """Return a list of SVG documents, one per A4 page."""
    per_page = cols * rows
    cell_w = (PAGE_W - 2 * MARGIN - (cols - 1) * GAP) / cols
    cell_h = (PAGE_H - 2 * MARGIN - HEAD - (rows - 1) * GAP) / rows
    pages = []
    npages = max(1, -(-len(entries) // per_page))
    for pg in range(npages):
        chunk = entries[pg * per_page:(pg + 1) * per_page]
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE_W:g}mm" '
                 f'height="{PAGE_H:g}mm" viewBox="0 0 {PAGE_W:g} {PAGE_H:g}" '
                 'font-family="Helvetica, Arial, sans-serif">',
                 '<rect width="100%" height="100%" fill="white"/>',
                 f'<text x="{MARGIN}" y="{MARGIN + 6}" font-size="6" font-weight="bold">'
                 f'{escape(title)}</text>',
                 f'<text x="{PAGE_W - MARGIN}" y="{MARGIN + 6}" font-size="3" text-anchor="end" '
                 f'fill="#777">page {pg + 1} of {npages}</text>']
        for i, (p, name) in enumerate(chunk):
            r, c = divmod(i, cols)
            x = MARGIN + c * (cell_w + GAP)
            y = MARGIN + HEAD + r * (cell_h + GAP)
            parts.append(_cell(p, name, round(x, 2), round(y, 2), round(cell_w, 2),
                               round(cell_h, 2), uid=pg * per_page + i, mono=mono))
        parts.append("</svg>")
        pages.append("\n".join(parts) + "\n")
    return pages
