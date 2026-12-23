"""Juggling state and ball tracking for a valid pattern."""

from dataclasses import dataclass

from .siteswap import SiteswapError, problems


def _check(p):
    probs = problems(p)
    if probs:
        raise SiteswapError("; ".join(probs))


def initial_state(p):
    """State just before beat 0 in steady state.

    state[k] = number of balls that will land on beat k (k = 0 is "now").
    """
    _check(p)
    n = p.period
    size = p.max_height
    state = [0] * size
    for s in range(-size, 0):
        for t in p.beats[s % n]:
            if t and s + t >= 0:
                state[s + t] += 1
    return tuple(state)


def next_state(state, throws):
    """Advance one beat. `throws` is the tuple of heights thrown on this beat."""
    thrown = [t for t in throws if t]
    if state[0] != len(thrown):
        raise SiteswapError(f"{state[0]} ball(s) arrive but {len(thrown)} thrown")
    new = list(state[1:]) + [0]
    for t in thrown:
        while len(new) < t:
            new.append(0)
        new[t - 1] += 1
    return tuple(new)


def state_text(state):
    """x for one ball, digit for several, - for none. 'xxx' is the 3 ball ground state."""
    out = []
    for c in state:
        out.append("-" if c == 0 else ("x" if c == 1 else str(c)))
    return "".join(out)


def state_sequence(p):
    """States before each beat of one period (the state before beat 0 is first)."""
    st = initial_state(p)
    seq = []
    for i in range(p.period):
        seq.append(st)
        st = next_state(st, p.beats[i])
    return seq


def _trim(state):
    state = list(state)
    while state and state[-1] == 0:
        state.pop()
    return tuple(state)


def is_prime(p):
    seq = [_trim(s) for s in state_sequence(p)]
    return len(set(seq)) == len(seq)


def is_ground(p):
    st = _trim(initial_state(p))
    return st == (1,) * len(st)


@dataclass(frozen=True)
class Throw:
    beat: int      # beat the ball leaves the hand (can be negative for lead-in throws)
    height: int
    ball: int

    @property
    def land(self):
        return self.beat + self.height

    @property
    def hand(self):
        # 0 = right, 1 = left
        return self.beat % 2


def track(p, nbeats):
    """Follow every ball.

    Returns (lead_in, throws). `throws` are the throws on beats 0..nbeats-1,
    `lead_in` are the throws made before beat 0 whose balls are still in the
    air at beat 0. Balls are numbered by the order they land in the initial state.
    When several balls land on the same beat (multiplex) which one gets thrown
    first is arbitrary but stable: first in, first out.
    """
    n = p.period
    state = initial_state(p)
    landing = {}
    nid = 0
    for k, c in enumerate(state):
        for _ in range(c):
            landing.setdefault(k, []).append(nid)
            nid += 1

    # throws that were made before beat 0
    pending = {}
    for s in range(-len(state), 0):
        for t in p.beats[s % n]:
            if t and s + t >= 0:
                pending.setdefault(s + t, []).append((s, t))
    lead_in = []
    for k, items in pending.items():
        for (s, t), ball in zip(items, landing[k]):
            lead_in.append(Throw(s, t, ball))
    lead_in.sort(key=lambda th: (th.beat, th.ball))

    throws = []
    for b in range(nbeats):
        balls = landing.pop(b, [])
        real = [t for t in p.beats[b % n] if t]
        if len(real) != len(balls):
            raise SiteswapError(f"beat {b}: {len(balls)} ball(s) in hand, {len(real)} throws")
        for t, ball in zip(real, balls):
            throws.append(Throw(b, t, ball))
            landing.setdefault(b + t, []).append(ball)
    return lead_in, throws
