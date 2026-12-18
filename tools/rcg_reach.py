#!/usr/bin/env python3
"""Where does the ball actually go? max x reached, plus time spent past midfield."""
import re
import sys

RE_SHOW = re.compile(r'^\(show (\d+) ')
RE_BALL = re.compile(r'\(\(b\) ([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)')

for path in sys.argv[1:]:
    max_x = -99.0
    min_x = 99.0
    past = 0
    deep = 0
    n = 0
    for line in open(path, errors='ignore'):
        if not RE_SHOW.match(line):
            continue
        mb = RE_BALL.search(line)
        if not mb:
            continue
        x = float(mb.group(1))
        n += 1
        max_x = max(max_x, x)
        min_x = min(min_x, x)
        if x > 0:
            past += 1
        if x > 25:
            deep += 1
    if not n:
        continue
    print(f"{path.split('/')[-1]:14s} ball x range [{min_x:6.1f}, {max_x:6.1f}]  "
          f"past-midfield {100*past/n:5.1f}%  deep-in-Cyrus-half {100*deep/n:5.1f}%")
