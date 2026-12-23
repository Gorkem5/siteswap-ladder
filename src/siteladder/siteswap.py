"""Siteswap parsing and validation."""

from dataclasses import dataclass

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"


class SiteswapError(ValueError):
    pass


def throw_char(h):
    return ALPHABET[h]


@dataclass(frozen=True)
class Pattern:
    # one tuple per beat; vanilla patterns have exactly one throw per beat
    beats: tuple

    @property
    def period(self):
        return len(self.beats)

    @property
    def text(self):
        out = []
        for beat in self.beats:
            if len(beat) == 1:
                out.append(throw_char(beat[0]))
            else:
                out.append("[" + "".join(throw_char(t) for t in beat) + "]")
        return "".join(out)

    @property
    def max_height(self):
        return max(max(b) for b in self.beats)

    def total(self):
        return sum(sum(b) for b in self.beats)

    def balls(self):
        """Number of balls, or None if the sum isn't a multiple of the period."""
        total = self.total()
        if total % self.period:
            return None
        return total // self.period


def parse(text):
    text = "".join(text.split()).lower()
    if not text:
        raise SiteswapError("empty pattern")
    beats = []
    for pos, ch in enumerate(text):
        if ch not in ALPHABET:
            raise SiteswapError(f"unexpected character {ch!r} at position {pos}")
        beats.append((ALPHABET.index(ch),))
    return Pattern(tuple(beats))


def problems(p):
    """List of human readable reasons the pattern can't be juggled (empty if fine)."""
    out = []
    n = p.period
    if p.total() == 0:
        return ["no balls at all"]
    if p.balls() is None:
        out.append(f"throws add up to {p.total()}, not a multiple of the period {n}, "
                   "so the average isn't a whole number of balls")
    landing = [0] * n
    for i, beat in enumerate(p.beats):
        for t in beat:
            if t:
                landing[(i + t) % n] += 1
    for j, beat in enumerate(p.beats):
        thrown = sum(1 for t in beat if t)
        if landing[j] != thrown:
            out.append(f"beat {j}: {landing[j]} ball(s) land but {thrown} thrown")
    return out


def is_valid(p):
    return not problems(p)
