# siteswap-ladder

A small command line tool for juggling siteswaps. It checks that a pattern can
actually be juggled, shows the juggling state beat by beat, lists every pattern
for a given number of balls, and prints **ladder diagrams** as SVG, either one
pattern at a time or as A4 practice sheets you can print and stick on the wall.

Pure Python 3.11+, no dependencies (pytest for the tests).

## Install / run

```
git clone https://github.com/Gorkem5/siteswap-ladder
cd siteswap-ladder
pip install -e .            # gives you the `siteladder` command
# or without installing:
PYTHONPATH=src python -m siteladder --help
```

## Commands

```
siteladder check 531 543 [43]1     # valid? how many balls, prime or not, start state
siteladder states 531              # state before every beat of one period
siteladder ladder 531 -o 531.svg   # ladder diagram (stdout if no -o)
siteladder ladder 531 --mono       # black dashes instead of colours
siteladder sheet examples/three-ball.txt -o sheet.svg   # A4 pages, 2x3 ladders each
siteladder list -b 3 -n 3 -m 5     # every 3 ball pattern of period 3, max throw 5
```

Example:

```
$ siteladder check 531 543 52
531: ok, 3 balls, period 3, prime, ground state xxx--
543: not juggleable
  - beat 0: 0 ball(s) land but 1 thrown
  - beat 1: 0 ball(s) land but 1 thrown
  - beat 2: 3 ball(s) land but 1 thrown
52: not juggleable
  - throws add up to 7, not a multiple of the period 2, so the average isn't a whole number of balls
  - beat 0: 0 ball(s) land but 1 thrown
  - beat 1: 2 ball(s) land but 1 thrown

$ siteladder list -b 3 -n 3 -m 5 --info
531   prime     xxx--
522   prime     xxx--
504   prime     x-xx-
441   prime     xxx-
423   composite xxx-
```

State strings read left to right from "now": `x` is one ball landing on that
beat, `-` nothing, a digit several balls (multiplex).

### Patterns files

`sheet` reads one pattern per line, an optional name after `|`, `#` for
comments:

```
531 | one-up two-down
441
97531 | long staircase   # trailing comment
```

Invalid lines are reported as warnings and skipped. More than `cols x rows`
patterns gives several files (`sheet-1.svg`, `sheet-2.svg`, ...). The output
of `siteladder list` can be used as a patterns file directly.

### Reading the ladder

Time goes down. The right column is the right hand (it throws on even beats),
the left column the left hand. Each arc is one throw and each ball gets its own
colour (or dash style with `--mono`). Same-hand throws (even heights) bulge
outwards, crossing throws go across. Arcs that run off the bottom come back in
from the top because the pattern repeats. Odd-period patterns are drawn for two
rounds since the hands swap each time round.

## Tests

```
pip install pytest
pytest
```

## Known limitations

- No synchronous patterns like `(4,2x)(2x,4)*` (issue #9).
- `list` only does vanilla (one throw per beat) patterns, no multiplex.
- Throws above 35 can't be written (`a`-`z` = 10-35).
- With a multiplex, which ball gets thrown first when several land together is
  an arbitrary but stable choice, so ball colours there are one valid
  interpretation, not the only one.
- Very long patterns (period > 12 or so) get cramped on sheets.
- Output is SVG only; print it from a browser or convert with Inkscape / rsvg.
  There is no PDF output.
- I couldn't render the SVGs to bitmaps on the machine this was written on, so
  the geometry has been checked by tests and by hand, not by looking at lots of
  different patterns.

## License

MIT
