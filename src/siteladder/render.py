"""SVG output. All units are millimetres so it prints at the size you expect."""

from xml.sax.saxutils import escape

from .state import initial_state, state_text, track

# Okabe-Ito-ish, no yellow because it vanishes on paper
COLORS = ["#d55e00", "#0072b2", "#009e73", "#cc79a7", "#e69f00", "#56b4e9",
          "#7a5195", "#444444"]


# stroke-dasharray per ball for --mono, solid first
DASHES = ["", "2.4 1.2", "0.6 1", "3 1 0.6 1", "5 1.5", "1.2 1.2", "4 1 1 1 1 1", "0.4 0.8"]


def arc_style(ball, mono):
    if mono:
        dash = DASHES[ball % len(DASHES)]
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        return f'stroke="#111"{extra}'
    return f'stroke="{COLORS[ball % len(COLORS)]}"'


# TODO: sync patterns would need a different hand model (see issue #9)
def display_beats(p):
    """How many beats to draw: odd periods swap hands each time round so need two."""
    return p.period if p.period % 2 == 0 else p.period * 2


def _f(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def ladder_group(p, x, y, w, h, uid=0, title=True, mono=False):
    """Return (svg fragment, rows) for a ladder drawn in the box x,y,w,h.

    uid just has to be different for every ladder on one page (clip path id).
    """
    L = display_beats(p)
    lead_in, throws = track(p, L)
    clip_id = f"clip{uid}"

    top = 7 if title else 4
    foot = 3
    dy = min(9.0, (h - top - foot) / L)
    xl = x + w * 0.34
    xr = x + w * 0.66
    y0 = y + top

    def hand_x(beat):
        return xr if beat % 2 == 0 else xl

    def row_y(beat):
        return y0 + (beat + 0.5) * dy

    out = []
    out.append(f'<clipPath id="{clip_id}"><rect x="{_f(x)}" y="{_f(y0)}" '
               f'width="{_f(w)}" height="{_f(L * dy)}"/></clipPath>')
    # column guides + labels
    for cx, lab in ((xl, "L"), (xr, "R")):
        out.append(f'<line x1="{_f(cx)}" y1="{_f(y0)}" x2="{_f(cx)}" y2="{_f(y0 + L * dy)}" '
                   f'stroke="#bbb" stroke-width="0.3"/>')
        out.append(f'<text x="{_f(cx)}" y="{_f(y0 - 1.2)}" font-size="3" text-anchor="middle" '
                   f'fill="#777">{lab}</text>')

    out.append(f'<g clip-path="url(#{clip_id})" fill="none" stroke-width="0.6" '
               'stroke-linecap="round">')
    seen = {}
    for th in lead_in + throws:
        # same height twice from one hand (e.g. [44]): nudge the later arcs sideways
        nth = seen.get((th.beat, th.height), 0)
        seen[(th.beat, th.height)] = nth + 1
        xa, ya = hand_x(th.beat) + nth * 1.4, row_y(th.beat)
        xb, yb = hand_x(th.land) + nth * 1.4, row_y(th.land)
        if th.height % 2:
            ym = (ya + yb) / 2
            d = f"M{_f(xa)} {_f(ya)} C{_f(xa)} {_f(ym)} {_f(xb)} {_f(ym)} {_f(xb)} {_f(yb)}"
        else:
            side = 1 if th.hand == 0 else -1
            bulge = side * (4 + min(th.height, 12) * 0.9)
            k = (yb - ya) * 0.12
            d = (f"M{_f(xa)} {_f(ya)} C{_f(xa + bulge)} {_f(ya + k)} "
                 f"{_f(xb + bulge)} {_f(yb - k)} {_f(xb)} {_f(yb)}")
        out.append(f'<path d="{d}" {arc_style(th.ball, mono)}/>')
    out.append("</g>")

    # dots, beat numbers and throw labels
    thrown_at = {t.beat for t in throws}
    for b in range(L):
        cx, cy = hand_x(b), row_y(b)
        if b in thrown_at:
            out.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="0.9" fill="#222"/>')
        else:
            out.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="0.7" fill="none" '
                       'stroke="#888" stroke-width="0.3"/>')
        small = min(2.6, dy * 0.8)
        big = min(3.6, dy * 0.9)
        out.append(f'<text x="{_f(x + 1)}" y="{_f(cy + small * 0.35)}" font-size="{_f(small)}" '
                   f'fill="#999">{b}</text>')
        label = p.beat_text(b)
        out.append(f'<text x="{_f(x + w - 1)}" y="{_f(cy + big * 0.38)}" font-size="{_f(big)}" '
                   f'text-anchor="end" font-weight="bold" fill="#222">{escape(label)}</text>')
    return "\n".join(out), L


def ladder_svg(p, title=None, width=100.0, mono=False):
    """A standalone SVG document for one pattern."""
    L = display_beats(p)
    head = 16
    dy = 9.0
    height = head + 7 + L * dy + 3
    heading = escape(title or p.text)
    sub = f"{p.balls()} balls, period {p.period}, start {state_text(initial_state(p))}"
    body, _ = ladder_group(p, 0, head, width, height - head, mono=mono)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{_f(width)}mm" '
            f'height="{_f(height)}mm" viewBox="0 0 {_f(width)} {_f(height)}" '
            'font-family="Helvetica, Arial, sans-serif">\n'
            f'<rect width="100%" height="100%" fill="white"/>\n'
            f'<text x="{_f(width / 2)}" y="8" font-size="7" text-anchor="middle" '
            f'font-weight="bold">{heading}</text>\n'
            f'<text x="{_f(width / 2)}" y="13" font-size="3" text-anchor="middle" '
            f'fill="#555">{escape(sub)}</text>\n'
            f'{body}\n</svg>\n')
