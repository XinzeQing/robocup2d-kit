#!/usr/bin/env python3
"""RoboCup 2D 候选算法选拔：固定周期对局 + 双败淘汰。

用法：
  python3 tour.py bout  <teamA> <teamB> [cycles] [tag]   单场
  python3 tour.py match <teamA> <teamB> [cycles] [tag]   一个配对（左右各一场）
  python3 tour.py tour  [cycles]                         自动选拔直到剩 3 队
  python3 tour.py stat  <rcg>
"""
import os
import sys
import re
import json
import math
import time
import glob
import socket
import subprocess

HOME = os.path.expanduser("~")
PORT = 6000
RESULT_DIR = os.path.join(HOME, "tour")
RESULT_FILE = os.path.join(RESULT_DIR, "results.jsonl")
LOG = os.path.join(RESULT_DIR, "tour.log")
STANDINGS = os.path.join(RESULT_DIR, "standings.md")
CY = HOME + "/csc/Cyrus2DBase-master/src"

TEAMS = {
    "cyrus":      dict(disp="Cyrus",     kind="agent2d", cwd=CY, conf="player.conf", forms="formations-dt"),
    "cyrus_off":  dict(disp="CyrusOff",  kind="agent2d", cwd=CY, conf="player.conf", forms="formations-dt", cfg=HOME + "/cand/cyrus_off"),
    "cyrus_low":  dict(disp="CyrusLow",  kind="agent2d", cwd=CY, conf="player.conf", forms="formations-dt", cfg=HOME + "/cand/cyrus_low"),
    "cyrus_high": dict(disp="CyrusHigh", kind="agent2d", cwd=CY, conf="player.conf", forms="formations-dt", cfg=HOME + "/cand/cyrus_high"),
    "cyrus_deep": dict(disp="CyrusDeep", kind="agent2d", cwd=CY, conf="player.conf", forms="formations-dt", cfg=HOME + "/cand/cyrus_deep"),
    "helios":     dict(disp="HELIOS",    kind="agent2d", cwd=HOME + "/teams/helios/src", conf="player.conf", forms="formations-dt"),
    "helios_off": dict(disp="HELIOSOff", kind="agent2d", cwd=HOME + "/teams/helios/src", conf="player.conf", forms="formations-dt", cfg=HOME + "/cand/helios_off"),
    "pyrus":      dict(disp="Pyrus",     kind="python",  cwd=HOME + "/Pyrus2D"),
    "wright":     dict(disp="Wright",    kind="wright",  cwd=HOME + "/teams/wrighteagle", bin=HOME + "/teams/wrighteagle/Debug/WEBase"),
    # v2：优化版
    "helios2":    dict(disp="HELIOS2",   kind="agent2d", cwd=HOME + "/teams/helios/src", conf="player.conf", forms="formations-dt", cfg=HOME + "/cand/helios2"),
    "cyrus2":     dict(disp="Cyrus2",    kind="agent2d", cwd=CY, conf="player.conf", forms="formations-dt", cfg=HOME + "/cand/cyrus2"),
    # v10：改代码（v9 + 射门区 17m→22m）
    "cyrus9":     dict(disp="Cyrus9",   kind="agent2d", cwd=HOME + "/build/cyrus3proj/src", conf="player.conf", forms="formations-dt", cfg=HOME + "/csc/ourteam"),
    "cyrus11":    dict(disp="Cyrus11",  kind="agent2d", cwd=HOME + "/build/cyrus3proj/src", conf="player.conf", forms="formations-dt", cfg=HOME + "/csc/ourteam"),
    "cyrus12":    dict(disp="Cyrus12",  kind="agent2d", cwd=HOME + "/build/cyrus3proj/src", conf="player.conf", forms="formations-dt", cfg=HOME + "/csc/ourteam"),
    "wright2":    dict(disp="Wright2",   kind="wright",  cwd=HOME + "/cand/wright2", bin=HOME + "/cand/wright2/Debug/WEBase"),
}

RE_SHOW = re.compile(r"\(show (\d+) ")
RE_PL = re.compile(r"\(\(([lr]) (\d+)\) \d+ \S+ ([-\d.]+) ([-\d.]+) ")
RE_BALL = re.compile(r"\(\(b\) ([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)")
RE_TEAM = re.compile(r"^\(team (\d+) (\S+) (\S+) (\d+) (\d+)")


def log(msg):
    os.makedirs(RESULT_DIR, exist_ok=True)
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def sh(cmd):
    return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True)


def cleanup():
    for pat in ["rcssserver", "rcssmonitor", "sample_player"]:
        sh(["pkill", "-x", pat])
    for pat in ["main.py", "half_watch.sh", "WEBase"]:
        sh(f"pkill -f {pat}")
    time.sleep(0.8)
    p = os.path.join(HOME, "incomplete.rcg")
    if os.path.exists(p):
        try:
            os.remove(p)
        except OSError:
            pass


def launch(tid, teamname, n=11):
    t = TEAMS[tid]
    env = dict(os.environ, LD_LIBRARY_PATH=HOME + "/local/lib")
    logs = os.path.join(RESULT_DIR, "agentlog")
    os.makedirs(logs, exist_ok=True)
    procs = []
    if t["kind"] == "agent2d":
        cfg = t.get("cfg")
        conf = os.path.join(cfg or t["cwd"], "player.conf") if cfg else os.path.join(t["cwd"], t["conf"])
        forms = os.path.join(cfg or t["cwd"], "formations-dt") if cfg else os.path.join(t["cwd"], t["forms"])
        for i in range(n):
            cmd = ["./sample_player", "-t", teamname, "-h", "127.0.0.1", "-p", str(PORT),
                   "--player-config", conf, "--config_dir", forms, "--version", "18"]
            if i == 0:
                cmd.append("-g")
            lf = open(os.path.join(logs, f"{teamname}-{i}.log"), "ab")
            procs.append(subprocess.Popen(cmd, cwd=t["cwd"], env=env, stdin=subprocess.DEVNULL,
                                          stdout=lf, stderr=subprocess.STDOUT, start_new_session=True))
            time.sleep(0.12)
    elif t["kind"] == "wright":
        base = [t["bin"], "-team_name", teamname, "-host", "127.0.0.1", "-port", str(PORT),
                "-coach_port", str(PORT + 1), "-olcoach_port", str(PORT + 2), "-log_dir", "Logfiles"]
        for i in range(n):
            lf = open(os.path.join(logs, f"{teamname}-{i}.log"), "ab")
            procs.append(subprocess.Popen(base + (["-goalie", "on"] if i == 0 else []), cwd=t["cwd"],
                                          stdin=subprocess.DEVNULL, stdout=lf, stderr=subprocess.STDOUT,
                                          start_new_session=True))
            time.sleep(0.2)
    else:
        for i in range(n):
            cmd = ["./.venv311/bin/python", "main.py", "--goalie" if i == 0 else "--player",
                   "--team-name", teamname, "--host", "127.0.0.1", "--player-port", str(PORT),
                   "--log-path", "/tmp/pyrus-logs", "--disable-file-log"]
            lf = open(os.path.join(logs, f"{teamname}-{i}.log"), "ab")
            procs.append(subprocess.Popen(cmd, cwd=t["cwd"], stdin=subprocess.DEVNULL,
                                          stdout=lf, stderr=subprocess.STDOUT, start_new_session=True))
            time.sleep(0.4)
    return procs


def kick():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    for msg in (b"(dispinit)", b"(dispstart)"):
        s.sendto(msg, ("127.0.0.1", PORT))
        time.sleep(0.3)
    s.close()


def tail_text(nbytes=60000):
    p = os.path.join(HOME, "incomplete.rcg")
    try:
        size = os.path.getsize(p)
        with open(p, "rb") as f:
            f.seek(max(0, size - nbytes))
            return f.read().decode("latin1")
    except OSError:
        return ""


def last_show():
    m = re.findall(r"\(show (\d+) ", tail_text())
    return int(m[-1]) if m else 0


def sides_unums():
    """返回 {'l': set(unum), 'r': set(unum)}，取自最后一帧"""
    txt = tail_text()
    idx = txt.rfind("(show ")
    if idx < 0:
        return {"l": set(), "r": set()}
    line = txt[idx:]
    out = {"l": set(), "r": set()}
    for m in re.finditer(r"\(\(([lr]) (\d+)\) ", line):
        out[m.group(1)].add(int(m.group(2)))
    return out


def parse_rcg(path):
    st = dict(file=os.path.basename(path), cycles=0, t_first=None, t_last=None,
              left=None, right=None, score_l=0, score_r=0, goals=[],
              pos=dict(l=0, r=0), ball_x_sum=0.0, deep_l=0, deep_r=0, fast=0)
    with open(path, errors="ignore") as fh:
        for line in fh:
            m = RE_TEAM.match(line)
            if m:
                st["left"], st["right"] = m.group(2), m.group(3)
                st["score_l"], st["score_r"] = int(m.group(4)), int(m.group(5))
                st["goals"].append([int(m.group(1)), int(m.group(4)), int(m.group(5))])
                continue
            ms = RE_SHOW.match(line)
            if not ms:
                continue
            t = int(ms.group(1))
            mb = RE_BALL.search(line)
            if not mb:
                continue
            bx, by, bvx, bvy = (float(g) for g in mb.groups())
            best = {"l": 1e9, "r": 1e9}
            found = False
            for pm in RE_PL.finditer(line):
                found = True
                d = math.hypot(float(pm.group(3)) - bx, float(pm.group(4)) - by)
                if d < best[pm.group(1)]:
                    best[pm.group(1)] = d
            if not found:
                continue
            st["cycles"] += 1
            if st["t_first"] is None:
                st["t_first"] = t
            st["t_last"] = t
            st["ball_x_sum"] += bx
            if bx > 25:
                st["deep_l"] += 1
            if bx < -25:
                st["deep_r"] += 1
            if math.hypot(bvx, bvy) > 1.5:
                st["fast"] += 1
            if min(best["l"], best["r"]) < 3.0:
                st["pos"]["l" if best["l"] < best["r"] else "r"] += 1
    c = max(1, st["cycles"])
    st["ball_x"] = st["ball_x_sum"] / c
    st["deep_l_pct"] = 100.0 * st["deep_l"] / c
    st["deep_r_pct"] = 100.0 * st["deep_r"] / c
    tot = st["pos"]["l"] + st["pos"]["r"] or 1
    st["pos_l_pct"] = 100.0 * st["pos"]["l"] / tot
    st["pos_r_pct"] = 100.0 * st["pos"]["r"] / tot
    return st


def start_server():
    """起 server；只用 server::half_time（其它参数会被当成非法选项打印 usage 后退出）"""
    for attempt in (1, 2):
        with open("/tmp/rcssserver.log", "wb") as srvlog:
            subprocess.Popen(["rcssserver", "server::half_time=3000"], cwd=HOME,
                             stdout=srvlog, stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(20):
            if os.path.exists(os.path.join(HOME, "incomplete.rcg")):
                time.sleep(1.0)
                return True
            time.sleep(0.5)
        sh(["pkill", "-x", "rcssserver"])
        time.sleep(1)
    log("ERROR: rcssserver 没起来（incomplete.rcg 未出现）")
    return False


def run_bout(a, b, cycles=900, tag=""):
    t_start = time.time()
    cleanup()
    pre_rcg = set(glob.glob(os.path.join(HOME, "2026*.rcg")))  # 防止拿上一场的录像
    if not start_server():
        return dict(error="server failed", tag=tag, a=a, b=b, goals={a: 0, b: 0}, cycles=0,
                    terr={a: 0.0, b: 0.0}, deep={a: 0.0, b: 0.0}, poss={a: 0.0, b: 0.0},
                    reached=0, elapsed=0.0, file=None, t=time.strftime("%H:%M:%S"))
    na, nb = TEAMS[a]["disp"], TEAMS[b]["disp"]
    launch(a, na)
    time.sleep(2.5)
    launch(b, nb)
    time.sleep(3.0)
    kick()
    t0 = time.time()
    limit = cycles / 5.0 + 150
    checked = False
    while time.time() - t0 < limit:
        t = last_show()
        if t >= cycles:
            break
        if not checked and time.time() - t0 > 25:
            checked = True
            su = sides_unums()
            log(f"  unums after kick: l={len(su['l'])} r={len(su['r'])}")
            if len(su["l"]) < 11:
                launch(a, na, 11 - len(su["l"]))
            if len(su["r"]) < 11:
                launch(b, nb, 11 - len(su["r"]))
            kick()
        time.sleep(2)
    elapsed = time.time() - t0
    reached = last_show()
    sh(["pkill", "-x", "rcssserver"])
    time.sleep(1.5)
    for _ in range(12):
        if not os.path.exists(os.path.join(HOME, "incomplete.rcg")):
            break
        time.sleep(1)
    cleanup()
    files = [f for f in glob.glob(os.path.join(HOME, "2026*.rcg")) if f not in pre_rcg]
    files.sort(key=os.path.getmtime)
    st = parse_rcg(files[-1]) if files else dict(error="no rcg", cycles=0, score_l=0, score_r=0)
    # 按队名归因
    if st.get("left") == na:
        g = {a: st.get("score_l", 0), b: st.get("score_r", 0)}
        bx_a, deep_a, pos_a = st.get("ball_x", 0), st.get("deep_l_pct", 0), st.get("pos_l_pct", 0)
        deep_b, pos_b = st.get("deep_r_pct", 0), st.get("pos_r_pct", 0)
    else:
        g = {a: st.get("score_r", 0), b: st.get("score_l", 0)}
        bx_a, deep_a, pos_a = -st.get("ball_x", 0), st.get("deep_r_pct", 0), st.get("pos_r_pct", 0)
        deep_b, pos_b = st.get("deep_l_pct", 0), st.get("pos_l_pct", 0)
    rec = dict(tag=tag, a=a, b=b, left=st.get("left"), right=st.get("right"),
               goals=g, cycles=st.get("cycles", 0), reached=reached, elapsed=round(elapsed, 1),
               terr={a: round(bx_a, 2), b: round(bx_a * -1, 2)},
               deep={a: round(deep_a, 1), b: round(deep_b, 1)},
               poss={a: round(pos_a, 1), b: round(pos_b, 1)},
               file=st.get("file"), t=time.strftime("%H:%M:%S"))
    log(f"BOUT {tag} {na}({a}) vs {nb}({b}) @{(st.get('file') or '?')[:14]}: "
        f"{rec['goals'][a]}:{rec['goals'][b]} cycles={rec['cycles']} reached={reached} {rec['elapsed']}s")
    with open(RESULT_FILE, "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def pair_match(a, b, cycles, tag):
    r1 = run_bout(a, b, cycles, tag + "-1")
    r2 = run_bout(b, a, cycles, tag + "-2")
    ga = r1["goals"][a] + r2["goals"][a]
    gb = r1["goals"][b] + r2["goals"][b]
    ta = r1["terr"][a] + r2["terr"][a]
    tb = r1["terr"][b] + r2["terr"][b]
    if ga > gb:
        pts = (3, 0)
    elif gb > ga:
        pts = (0, 3)
    elif ta > tb:
        pts = (2, 1)
    elif tb > ta:
        pts = (1, 2)
    else:
        pts = (1, 1)
    m = dict(a=a, b=b, ga=ga, gb=gb, pts=pts, terr=(round(ta, 1), round(tb, 1)),
             legs=[r1, r2], t=time.strftime("%H:%M:%S"))
    log(f"MATCH {tag}: {a} {ga}:{gb} {b}  terr={m['terr']} pts={pts}")
    return m


def series(a, b, cycles, reps, tag):
    """Repeated pair matches: the only reliable ranking unit given the observed noise."""
    tot_ga = tot_gb = 0.0
    tot_ta = tot_tb = 0.0
    runs = []
    for i in range(reps):
        m = pair_match(a, b, cycles, f"{tag}-r{i + 1}")
        tot_ga += m["ga"]
        tot_gb += m["gb"]
        tot_ta += m["terr"][0]
        tot_tb += m["terr"][1]
        runs.append(m)
        log(f"SERIES {tag} run {i + 1}/{reps}: {a} {m['ga']}:{m['gb']} {b} terr={m['terr']}")
    rec = dict(a=a, b=b, reps=reps, cycles=cycles,
               goals=(tot_ga, tot_gb),
               goal_avg=(round(tot_ga / reps, 2), round(tot_gb / reps, 2)),
               terr_avg=(round(tot_ta / reps, 1), round(tot_tb / reps, 1)),
               t=time.strftime("%H:%M:%S"), kind="series")
    with open(RESULT_FILE, "a", encoding="utf-8") as fp:
        fp.write(json.dumps(rec, ensure_ascii=False) + "\n")
    log(f"SERIES {tag} DONE: {a} {rec['goal_avg'][0]} : {rec['goal_avg'][1]} {b} (avg per match), "
        f"terr_avg={rec['terr_avg']}")
    return rec


def throne(champion, challengers, cycles):
    """攻擂赛：擂主依次接受挑战者（每个挑战者打左右各一场），胜者接替擂主。"""
    hist = []
    for c in challengers:
        m = pair_match(champion, c, cycles, "throne")
        ga, gb = m["ga"], m["gb"]          # ga=擂主进球, gb=挑战者进球
        beat = gb > ga or (gb == ga and m["pts"][1] > m["pts"][0])
        if beat:
            log(f"THRONE: {c} 攻擂成功 (擂主 {champion} {ga}:{gb})")
            hist.append((champion, c, ga, gb, c))
            champion = c
        else:
            log(f"THRONE: {champion} 守擂成功 (对 {c} {ga}:{gb})")
            hist.append((champion, c, ga, gb, champion))
    log(f"THRONE FINAL champion={champion}")
    with open(os.path.join(RESULT_DIR, "throne.json"), "w") as f:
        json.dump(dict(champion=champion, hist=hist), f, ensure_ascii=False, indent=1)
    return champion


def write_standings(rec, matches):
    os.makedirs(RESULT_DIR, exist_ok=True)
    lines = ["# RoboCup 2D 候选选拔  standings", "",
             f"更新时间 {time.strftime('%Y-%m-%d %H:%M:%S')}", "",
             "| 队伍 | 场次 | 胜 | 平 | 负 | 进球 | 失球 | 净胜 | 败场(双败) | 状态 |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for tid in sorted(rec):
        r = rec[tid]
        state = "淘汰" if r["loss"] >= 2 else ("存活" if r["matches"] else "未赛")
        lines.append(f"| {TEAMS[tid]['disp']} | {r['matches']} | {r['win']} | {r['draw']} | {r['lose']} | "
                     f"{r['gf']} | {r['ga']} | {r['gf']-r['ga']:+d} | {r['loss']} | {state} |")
    lines += ["", "## 已赛场次", "", "| 时间 | A | 比分 | B | 领地 A/B | 点数 A/B |", "|---|---|---|---|---|---|"]
    for m in matches[-40:]:
        lines.append(f"| {m['t']} | {TEAMS[m['a']]['disp']} | {m['ga']}:{m['gb']} | {TEAMS[m['b']]['disp']} | "
                     f"{m['terr'][0]}/{m['terr'][1]} | {m['pts'][0]}/{m['pts'][1]} |")
    with open(STANDINGS, "w") as f:
        f.write("\n".join(lines) + "\n")


def tournament(cycles, max_rounds=14):
    active = list(TEAMS)
    rec = {t: dict(matches=0, win=0, draw=0, lose=0, gf=0, ga=0, loss=0) for t in active}
    matches = []
    rnd = 0
    while len(active) > 3 and rnd < max_rounds:
        rnd += 1
        active.sort(key=lambda t: (rec[t]["loss"], -(rec[t]["gf"] - rec[t]["ga"])))
        pairs, used = [], set()
        for i in range(0, len(active) - 1, 2):
            pairs.append((active[i], active[i + 1]))
            used.update(pairs[-1])
        bye = next((t for t in active if t not in used), None)
        log(f"ROUND {rnd}: alive={active} pairs={pairs} bye={bye}")
        for (a, b) in pairs:
            m = pair_match(a, b, cycles, f"r{rnd}-{a}-{b}")
            matches.append(m)
            for t, gfor, gag in ((a, m["ga"], m["gb"]), (b, m["gb"], m["ga"])):
                rec[t]["matches"] += 1
                rec[t]["gf"] += gfor
                rec[t]["ga"] += gag
            if m["pts"][0] > m["pts"][1]:
                rec[a]["win"] += 1
                rec[b]["loss"] += 1
                rec[b]["lose"] += 1
            elif m["pts"][1] > m["pts"][0]:
                rec[b]["win"] += 1
                rec[a]["loss"] += 1
                rec[a]["lose"] += 1
            else:
                rec[a]["draw"] += 1
                rec[b]["draw"] += 1
            write_standings(rec, matches)
        active = [t for t in active if rec[t]["loss"] < 2]
        log(f"ROUND {rnd} done, alive={active}")
    log(f"TOURNAMENT END alive={active}")
    write_standings(rec, matches)
    return active, rec


def main():
    os.makedirs(RESULT_DIR, exist_ok=True)
    os.chdir(HOME)  # rcg 一律落在 ~；调用方 cd 到别处不会再把 incomplete.rcg 写错地方
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    if cmd == "bout":
        a, b = sys.argv[2], sys.argv[3]
        cycles = int(sys.argv[4]) if len(sys.argv) > 4 else 900
        tag = sys.argv[5] if len(sys.argv) > 5 else "test"
        print(json.dumps(run_bout(a, b, cycles, tag), ensure_ascii=False, indent=1))
    elif cmd == "match":
        a, b = sys.argv[2], sys.argv[3]
        cycles = int(sys.argv[4]) if len(sys.argv) > 4 else 900
        tag = sys.argv[5] if len(sys.argv) > 5 else "m"
        m = pair_match(a, b, cycles, tag)
        print(json.dumps({k: m[k] for k in ("a", "b", "ga", "gb", "pts", "terr")}, ensure_ascii=False))
    elif cmd == "series":
        a, b = sys.argv[2], sys.argv[3]
        cycles = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
        reps = int(sys.argv[5]) if len(sys.argv) > 5 else 3
        tag = sys.argv[6] if len(sys.argv) > 6 else "s"
        rec = series(a, b, cycles, reps, tag)
        print(json.dumps(rec, ensure_ascii=False))
    elif cmd == "throne":
        cycles = int(sys.argv[2]) if len(sys.argv) > 2 else 700
        champ = sys.argv[3]
        chs = sys.argv[4:]
        print(json.dumps({"champion": throne(champ, chs, cycles)}, ensure_ascii=False))
    elif cmd == "tour":
        cycles = int(sys.argv[2]) if len(sys.argv) > 2 else 900
        alive, rec = tournament(cycles)
        print(json.dumps({"alive": alive}, ensure_ascii=False))
    elif cmd == "preflight":
        ids = sys.argv[2:] or list(TEAMS)
        out = {}
        for tid in ids:
            cleanup()
            if not start_server():
                out[tid] = "server fail"
                continue
            launch(tid, TEAMS[tid]["disp"])
            time.sleep(6)
            kick()
            time.sleep(12)
            su = sides_unums()
            n = len(su["l"]) + len(su["r"])
            out[tid] = n
            log(f"PREFLIGHT {tid}: {n} players visible")
            sh(["pkill", "-x", "rcssserver"])
            time.sleep(1)
            cleanup()
        print(json.dumps(out, ensure_ascii=False))
    elif cmd == "stat":
        print(json.dumps(parse_rcg(sys.argv[2]), ensure_ascii=False, indent=1))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
