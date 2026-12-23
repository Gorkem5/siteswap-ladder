"""List every vanilla siteswap with a given number of balls, period and max height."""

from .siteswap import Pattern
from .state import is_prime


def _primitive(seq):
    n = len(seq)
    for d in range(1, n):
        if n % d == 0 and seq == seq[:d] * (n // d):
            return False
    return True


def generate(balls, period, max_height, min_height=0, primes_only=False):
    """Yield Patterns, one per rotation class, written starting from the largest rotation."""
    if balls < 1 or period < 1:
        raise ValueError("need at least one ball and a period of at least 1")
    found = []
    seq = []
    taken = [False] * period
    target = balls * period

    def rec(i, total):
        if i == period:
            if total == target:
                found.append(tuple(seq))
            return
        left = period - i
        for t in range(min_height, max_height + 1):
            if total + t + (left - 1) * max_height < target:
                continue
            if total + t > target:
                break
            slot = (i + t) % period
            if taken[slot]:
                continue
            taken[slot] = True
            seq.append(t)
            rec(i + 1, total + t)
            seq.pop()
            taken[slot] = False

    rec(0, 0)

    out = []
    for s in found:
        rotations = [s[k:] + s[:k] for k in range(period)]
        if s != max(rotations):
            continue
        if not _primitive(s):
            continue
        p = Pattern(tuple((t,) for t in s))
        if primes_only and not is_prime(p):
            continue
        out.append(p)
    out.sort(key=lambda p: p.text, reverse=True)
    return out
