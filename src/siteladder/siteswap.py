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

    def beat_text(self, i):
        beat = self.beats[i % self.period]
        if len(beat) == 1:
            return throw_char(beat[0])
        return "[" + "".join(throw_char(t) for t in beat) + "]"

    @property
    def text(self):
        return "".join(self.beat_text(i) for i in range(self.period))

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
    group = None  # throws of the multiplex we're inside, or None
    for pos, ch in enumerate(text):
        if ch == "[":
            if group is not None:
                raise SiteswapError(f"nested '[' at position {pos}")
            group = []
        elif ch == "]":
            if group is None:
                raise SiteswapError(f"']' without '[' at position {pos}")
            if not group:
                raise SiteswapError(f"empty [] at position {pos}")
            if 0 in group:
                raise SiteswapError(f"0 inside [] makes no sense (position {pos})")
            beats.append(tuple(sorted(group, reverse=True)))
            group = None
        elif ch in ALPHABET:
            h = ALPHABET.index(ch)
            if group is None:
                beats.append((h,))
            else:
                group.append(h)
        else:
            raise SiteswapError(f"unexpected character {ch!r} at position {pos}")
    if group is not None:
        raise SiteswapError("missing ']'")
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
