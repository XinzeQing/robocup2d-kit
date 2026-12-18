#!/usr/bin/env python3
"""编辑 agent2d 阵型文件（formations-dt/*.conf）的站位点。

用法:
  formation_edit.py split <dir> <off_delta> <def_delta>
      进攻阵型 offense-formation.conf 整体前移 off_delta，防守阵型 defense-formation.conf 前移 def_delta（负=后撤）
  formation_edit.py yscale <dir> <factor>
      所有文件里除门将外站位点的 y 坐标乘以 factor（拉开/收窄宽度）
  formation_edit.py restore <dir>
      从 <dir>.orig 还原
门将（角色 "1"）永远不动；x 被钳在 ±51。首次修改前自动备份为 <dir>.orig。
"""
import os
import re
import shutil
import sys

LINE = re.compile(r'^(\s*)"(\d+)"\s*:\s*\{\s*"x"\s*:\s*(-?\d+\.\d+),\s*"y"\s*:\s*(-?\d+\.\d+)\s*\}(,?)\s*$')

TARGETS = [
    "normal-formation.conf", "offense-formation.conf", "defense-formation.conf",
    "kickin-our-formation.conf", "setplay-our-formation.conf", "setplay-opp-formation.conf",
    "goal-kick-our.conf", "goal-kick-opp.conf",
    "indirect-freekick-our-formation.conf", "indirect-freekick-opp-formation.conf",
]


def backup(d):
    orig = d + ".orig"
    if not os.path.isdir(orig):
        shutil.copytree(d, orig)
        print("backup -> " + orig)


def edit(dirp, files, fn):
    n = 0
    for f in files:
        p = os.path.join(dirp, f)
        if not os.path.exists(p):
            continue
        out = []
        with open(p, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = LINE.match(line)
                if m and m.group(2) != "1":
                    x, y = float(m.group(3)), float(m.group(4))
                    x, y = fn(x, y)
                    x = max(-51.0, min(51.0, x))
                    line = '            "%s" : { "x" : %.2f, "y" : %.2f }%s\n' % (
                        m.group(2), x, y, m.group(5))
                    n += 1
                out.append(line)
        with open(p, "w", encoding="utf-8") as fh:
            fh.writelines(out)
    return n


def main():
    cmd = sys.argv[1]
    d = sys.argv[2].rstrip("/")

    if cmd == "restore":
        orig = d + ".orig"
        if not os.path.isdir(orig):
            sys.exit("no backup at " + orig)
        for f in os.listdir(orig):
            shutil.copy2(os.path.join(orig, f), os.path.join(d, f))
        print("restored from " + orig)
        return

    backup(d)

    if cmd == "split":
        off, deff = float(sys.argv[3]), float(sys.argv[4])
        a = edit(d, ["offense-formation.conf"], lambda x, y: (x + off, y))
        b = edit(d, ["defense-formation.conf"], lambda x, y: (x + deff, y))
        print("offense %+.1f m: %d 点; defense %+.1f m: %d 点" % (off, a, deff, b))
    elif cmd == "yscale":
        k = float(sys.argv[3])
        n = edit(d, TARGETS, lambda x, y: (x, y * k))
        print("yscale x%.2f: %d 点" % (k, n))
    else:
        sys.exit("unknown cmd " + cmd)


if __name__ == "__main__":
    main()
