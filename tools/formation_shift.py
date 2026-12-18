#!/usr/bin/env python3
"""把 Cyrus2DBase 阵型文件里除门将外的所有站位点整体前移 DELTA 米。
用法: python3 formation_shift.py <formations-dt 目录> <delta> [restore]
restore 模式从 <目录>.orig 拷回来。
"""
import os
import re
import shutil
import sys

TARGETS = [
    "normal-formation.conf",
    "offense-formation.conf",
    "defense-formation.conf",
    "kickin-our-formation.conf",
    "setplay-our-formation.conf",
    "setplay-opp-formation.conf",
    "goal-kick-our.conf",
    "goal-kick-opp.conf",
    "indirect-freekick-our-formation.conf",
    "indirect-freekick-opp-formation.conf",
]

LINE = re.compile(r'^(\s*)"(\d+)"\s*:\s*\{\s*"x"\s*:\s*(-?\d+\.\d+),\s*"y"\s*:\s*(-?\d+\.\d+)\s*\}(,?)\s*$')


def main():
    d = sys.argv[1].rstrip("/")
    orig = d + ".orig"
    if len(sys.argv) > 2 and sys.argv[2] == "restore":
        if not os.path.isdir(orig):
            sys.exit("no backup at " + orig)
        for f in os.listdir(orig):
            shutil.copy2(os.path.join(orig, f), os.path.join(d, f))
        print("restored from " + orig)
        return

    delta = float(sys.argv[2])
    if not os.path.isdir(orig):
        shutil.copytree(d, orig)
        print("backup -> " + orig)

    touched = 0
    for name in TARGETS:
        p = os.path.join(d, name)
        if not os.path.isfile(p):
            continue
        out = []
        n = 0
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                m = LINE.match(line.rstrip("\n"))
                if not m:
                    out.append(line)
                    continue
                indent, num, x, y, comma = m.groups()
                if num == "1":          # 门将不动
                    out.append(line)
                    continue
                nx = max(-51.0, min(51.0, float(x) + delta))
                out.append('%s"%s" : { "x" : %6.2f, "y" : %6.2f }%s\n'
                           % (indent, num, nx, float(y), comma))
                n += 1
        with open(p, "w", encoding="utf-8") as fh:
            fh.writelines(out)
        print("%-42s %d points" % (name, n))
        touched += n
    print("total shifted points:", touched)


if __name__ == "__main__":
    main()
