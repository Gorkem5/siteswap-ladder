import argparse
import sys

from . import __version__
from .render import ladder_svg
from .search import generate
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
        print(f"{i:>4}  {p.beat_text(i):>5}  {state_text(st)}")
    return 0


def cmd_ladder(args):
    try:
        p = parse(args.pattern)
        svg = ladder_svg(p, title=args.title)
    except SiteswapError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    if args.output in (None, "-"):
        sys.stdout.write(svg)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(svg)
    return 0


def cmd_list(args):
    try:
        found = generate(args.balls, args.period, args.max, args.min, args.primes, args.limit)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    for p in found:
        if args.info:
            kind = "prime" if is_prime(p) else "composite"
            print(f"{p.text:<{args.period + 2}} {kind:<9} {state_text(initial_state(p))}")
        else:
            print(p.text)
    if not found:
        print("nothing found", file=sys.stderr)
        return 1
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

    l = sub.add_parser("ladder", help="draw a ladder diagram as SVG")
    l.add_argument("pattern")
    l.add_argument("-o", "--output", help="output file (default: stdout)")
    l.add_argument("--title", help="heading instead of the siteswap")
    l.set_defaults(func=cmd_ladder)

    g = sub.add_parser("list", help="list all siteswaps for b balls, period n, max height h")
    g.add_argument("-b", "--balls", type=int, required=True)
    g.add_argument("-n", "--period", type=int, required=True)
    g.add_argument("-m", "--max", type=int, required=True, help="highest throw")
    g.add_argument("--min", type=int, default=0, help="lowest throw (1 drops patterns with 0s)")
    g.add_argument("--primes", action="store_true", help="only prime patterns")
    g.add_argument("--limit", type=int, help="stop after this many patterns")
    g.add_argument("--info", action="store_true", help="add prime/composite and start state")
    g.set_defaults(func=cmd_list)
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
