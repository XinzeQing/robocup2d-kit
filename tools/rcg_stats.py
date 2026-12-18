#!/usr/bin/env python3
"""Analyse a RoboCup 2D .rcg recording: possession, pressure, formation spread."""
import re
import sys
import math
from collections import defaultdict

RE_SHOW = re.compile(r'^\(show (\d+) ')
RE_BALL = re.compile(r'\(\(b\) ([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)')
RE_PL = re.compile(r'\(\(([lr]) (\d+)\) \d+ \S+ ([-\d.]+) ([-\d.]+) ')
RE_SCORE = re.compile(r'^\(score ([-\d]+) ([-\d]+)')
RE_GOAL = re.compile(r'\(\(b\) [^)]*\)\s*$')
RE_REF = re.compile(r'^\((referee|kick_off_[lr]|goal_[lr]|kick_in_[lr]|half_time|time_over)\b(.*)\)\s*$')


def analyse(path):
    pos = defaultdict(int)          # team -> cycles credited with possession
    near = defaultdict(int)         # team -> cycles with a player within 3m
    press15 = defaultdict(list)     # team -> players within 15m of ball
    spread = defaultdict(list)      # team -> mean pairwise radius of formation
    dist_sum = defaultdict(float)
    ball_x_sum = 0.0
    ball_third = {'left': 0, 'mid': 0, 'right': 0}
    fast_cycles = 0
    cycles = 0
    scores = []
    goals = []
    t_first = None
    t_last = None

    with open(path, 'r', errors='ignore') as fh:
        for line in fh:
            m = RE_SCORE.match(line)
            if m:
                scores.append((int(m.group(1)), int(m.group(2))))
                continue
            if not RE_SHOW.match(line):
                continue
            ms = RE_SHOW.match(line)
            t = int(ms.group(1))
            mb = RE_BALL.search(line)
            if not mb:
                continue
            bx, by, bvx, bvy = (float(g) for g in mb.groups())
            players = {'l': {}, 'r': {}}
            for pm in RE_PL.finditer(line):
                team, unum, px, py = pm.group(1), int(pm.group(2)), float(pm.group(3)), float(pm.group(4))
                players[team][unum] = (px, py)
            if not players['l'] and not players['r']:
                continue

            cycles += 1
            if t_first is None:
                t_first = t
            t_last = t

            ball_x_sum += bx
            if bx < -35:
                ball_third['left'] += 1
            elif bx > 35:
                ball_third['right'] += 1
            else:
                ball_third['mid'] += 1
            if math.hypot(bvx, bvy) > 1.5:
                fast_cycles += 1

            best = {'l': 1e9, 'r': 1e9}
            n15 = {'l': 0, 'r': 0}
            for team in ('l', 'r'):
                pts = list(players[team].values())
                if not pts:
                    continue
                dmin = min(math.hypot(px - bx, py - by) for px, py in pts)
                best[team] = dmin
                dist_sum[team] += dmin
                n15[team] = sum(1 for px, py in pts if math.hypot(px - bx, py - by) < 15)
                press15[team].append(n15[team])
                # formation radius
                cx = sum(p[0] for p in pts) / len(pts)
                cy = sum(p[1] for p in pts) / len(pts)
                r = sum(math.hypot(p[0] - cx, p[1] - cy) for p in pts) / len(pts)
                spread[team].append(r)

            if best['l'] < best['r'] and best['l'] < 3.0:
                pos['l'] += 1
                near['l'] += 1
            elif best['r'] < best['l'] and best['r'] < 3.0:
                pos['r'] += 1
                near['r'] += 1

    def avg(xs):
        return sum(xs) / len(xs) if xs else 0.0

    print(f"file      : {path}")
    print(f"cycles    : {cycles}  (t {t_first}..{t_last})")
    print(f"final score lines: {scores[-3:] if scores else 'none'}")
    tot = pos['l'] + pos['r'] or 1
    print(f"possession: left(Pyrus) {pos['l']:5d} ({100*pos['l']/tot:5.1f}%)   right(Cyrus) {pos['r']:5d} ({100*pos['r']/tot:5.1f}%)")
    print(f"avg nearest dist to ball : Pyrus {avg([dist_sum['l']/max(1,cycles)]):.2f}   Cyrus {avg([dist_sum['r']/max(1,cycles)]):.2f}")
    print(f"avg players within 15m   : Pyrus {avg(press15['l']):.2f}   Cyrus {avg(press15['r']):.2f}")
    print(f"avg formation radius     : Pyrus {avg(spread['l']):.2f}   Cyrus {avg(spread['r']):.2f}")
    print(f"ball thirds  left {100*ball_third['left']/cycles:5.1f}%  mid {100*ball_third['mid']/cycles:5.1f}%  right {100*ball_third['right']/cycles:5.1f}%")
    print(f"avg ball x: {ball_x_sum/cycles:.2f}   fast-ball cycles: {100*fast_cycles/cycles:.1f}%")
    print()


for p in sys.argv[1:]:
    analyse(p)
