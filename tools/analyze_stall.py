#!/usr/bin/env python3
"""统计"贴边线卡死"指标：analyze_stall.py <rcg>

输出：帧数、|y|>30 占比、最长连续贴边帧数与秒数、呆滞（球速<0.1）占比、
      "贴边且呆滞"的最长连续帧数（这一项才是僵局的直接证据）。
"""
import re
import sys

path = sys.argv[1]
ball = re.compile(r"\(show (\d+) \(\(b\) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)")
rows = []
with open(path, "r", errors="replace") as f:
    for line in f:
        if line.startswith("(show "):
            m = ball.match(line)
            if m:
                rows.append((int(m.group(1)), float(m.group(2)), float(m.group(3)),
                             float(m.group(4)), float(m.group(5))))

n = len(rows)
if not n:
    print("没有 show 数据")
    sys.exit(1)

def runs(flags):
    best = cur = 0
    best_t = None
    cur_t = None
    for i, fl in enumerate(flags):
        if fl:
            if cur == 0:
                cur_t = rows[i][0]
            cur += 1
            if cur > best:
                best, best_t = cur, cur_t
        else:
            cur = 0
    return best, best_t

near = [abs(r[2]) > 30.0 for r in rows]
slow = [(r[3] ** 2 + r[4] ** 2) ** 0.5 < 0.1 for r in rows]
both = [a and b for a, b in zip(near, slow)]

run_near, t_near = runs(near)
run_both, t_both = runs(both)

print("文件: %s" % path.split("/")[-1])
print("帧数 %d，时间 %d..%d" % (n, rows[0][0], rows[-1][0]))
print("|y|>30 占比        : %.1f%%" % (100.0 * sum(near) / n))
print("球速<0.1 m/s 占比  : %.1f%%" % (100.0 * sum(slow) / n))
print("最长连续贴边       : %d 帧（约 %.0f 秒），从 t=%s 开始" % (run_near, run_near / 8.5, t_near))
print("最长连续贴边+呆滞  : %d 帧（约 %.0f 秒），从 t=%s 开始" % (run_both, run_both / 8.5, t_both))
