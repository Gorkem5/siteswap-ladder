import argparse
import sys

from . import __version__
from .siteswap import SiteswapError, parse, problems
from .state import initial_state, is_ground, is_prime, state_sequence, state_text


def cmd_check(args):
    bad = 0
    for text in args.patterns:
        try:
            p = parse(text)
        except SiteswapError as e:
            print(f"{text}: error: {e}")
            bad += 1
            continue
        probs = problems(p)
        if probs:
            print(f"{p.text}: not juggleable")
            for x in probs:
                print(f"  - {x}")
            bad += 1
            continue
        kind = "prime" if is_prime(p) else "composite"
        start = "ground" if is_ground(p) else "excited"
        print(f"{p.text}: ok, {p.balls()} balls, period {p.period}, {kind}, "
              f"{start} state {state_text(initial_state(p))}")
    return 1 if bad else 0


def cmd_states(args):
    try:
        p = parse(args.pattern)
        seq = state_sequence(p)
    except SiteswapError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"beat  throw  state")
    for i, st in enumerate(seq):
        print(f"{i:>4}  {''.join(str(t) for t in p.beats[i]):>5}  {state_text(st)}")
    return 0


def build_parser():
    ap = argparse.ArgumentParser(prog="siteladder", description="siteswap tools")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="validate one or more siteswaps")
    c.add_argument("patterns", nargs="+")
    c.set_defaults(func=cmd_check)

    s = sub.add_parser("states", help="show the juggling state before each beat")
    s.add_argument("pattern")
    s.set_defaults(func=cmd_states)
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
