"""List every vanilla siteswap with a given number of balls, period and max height."""

from .siteswap import ALPHABET, Pattern
from .state import is_prime


def _primitive(seq):
    n = len(seq)
    for d in range(1, n):
        if n % d == 0 and seq == seq[:d] * (n // d):
            return False
    return True


def generate(balls, period, max_height, min_height=0, primes_only=False, limit=None):
    """Return Patterns, one per rotation class, written starting from the largest rotation.

    With `limit` the search stops once that many patterns were found (which ones
    you get then depends on search order, not on size).
    """
    if balls < 1 or period < 1:
        raise ValueError("need at least one ball and a period of at least 1")
    if max_height >= len(ALPHABET):
        raise ValueError(f"throws above {len(ALPHABET) - 1} can't be written down")
    if min_height < 0 or min_height > max_height:
        raise ValueError("--min must be between 0 and the max height")

    out = []
    seq = []
    taken = [False] * period
    target = balls * period

    def accept(s):
        rotations = [s[k:] + s[:k] for k in range(period)]
        if s != max(rotations) or not _primitive(s):
            return False
        p = Pattern(tuple((t,) for t in s))
        if primes_only and not is_prime(p):
            return False
        out.append(p)
        return True

    def rec(i, total):
        """Returns True when the limit was hit."""
        if i == period:
            if total == target:
                accept(tuple(seq))
                return limit is not None and len(out) >= limit
            return False
        left = period - i
        # canonical form starts with the highest throw, so nothing may exceed seq[0]
        cap = seq[0] if seq else max_height
        for t in range(cap, min_height - 1, -1):
            if total + t + (left - 1) * cap < target:
                break
            if total + t > target:
                continue
            slot = (i + t) % period
            if taken[slot]:
                continue
            taken[slot] = True
            seq.append(t)
            stop = rec(i + 1, total + t)
            seq.pop()
            taken[slot] = False
            if stop:
                return True
        return False

    rec(0, 0)
    out.sort(key=lambda p: p.text, reverse=True)
    return out
