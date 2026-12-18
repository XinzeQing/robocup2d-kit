#!/usr/bin/env python3
"""watchdog.py <half_cycles>

演示局看门狗：防止比赛永不结束（半场/终场没触发、或球被卡在边线死锁）。
触发条件（任一）即收尾：
  1) 僵局：最近 WATCH_STUCK 秒内球的位置变化 < 1.0 m（默认 60 s）
  2) 超时：比赛周期 > 2*half + 900
  3) 卡死：show 的周期数连续 150 s 不前进
动作：停 server（rcg 才会定稿改名）→ 停 22 名球员与 half_watch → 打印最终比分 → 弹一个 10 秒的提示框。

可调环境变量（测试用）：WATCH_RCG / WATCH_SAMPLE / WATCH_LIMIT / WATCH_STUCK
"""
import glob
import os
import re
import subprocess
import sys
import time

HOME = os.path.expanduser("~")
RCG = os.environ.get("WATCH_RCG", os.path.join(HOME, "incomplete.rcg"))
SAMPLE = int(os.environ.get("WATCH_SAMPLE", "4"))
LOG = "/tmp/watchdog.log"
BALL = re.compile(r"\(show (\d+) \(\(b\) (-?[\d.]+) (-?[\d.]+)")


def log(msg):
    line = "%s %s" % (time.strftime("%H:%M:%S"), msg)
    try:
        with open(LOG, "a") as f:
            f.write(line + "\n")
    except OSError:
        print(line, flush=True)


def last_ball():
    try:
        size = os.path.getsize(RCG)
        with open(RCG, "rb") as f:
            f.seek(max(0, size - 60000))
            chunk = f.read().decode("utf-8", "replace")
    except OSError:
        return None
    m = None
    for m in BALL.finditer(chunk):
        pass
    if m is None:
        return None
    return int(m.group(1)), float(m.group(2)), float(m.group(3))


def notify(reason):
    env = dict(os.environ, DISPLAY=":0", GDK_BACKEND="x11")
    auth = sorted(glob.glob("/run/user/1000/.mutter-Xwaylandauth.*"))
    if auth:
        env["XAUTHORITY"] = auth[-1]
    env.setdefault("XDG_RUNTIME_DIR", "/run/user/%d" % os.getuid())
    bus = "/run/user/%d/bus" % os.getuid()
    if os.path.exists(bus):
        env.setdefault("DBUS_SESSION_BUS_ADDRESS", "unix:path=" + bus)
    try:
        subprocess.Popen(
            ["zenity", "--info", "--title=比赛自动结束",
             "--text=" + reason + "\n录像已保存，可用「回放比赛录像」查看。",
             "--timeout=10"],
            env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        pass


def stop_all(reason):
    log("触发: " + reason)
    subprocess.run(["pkill", "-x", "rcssserver"])
    time.sleep(2.5)
    subprocess.run(["pkill", "-f", "tools/half_watch.sh"])
    subprocess.run(["pkill", "-f", "sample_player"])
    subprocess.run(["pkill", "-f", "main.py"])
    files = sorted(glob.glob(os.path.join(HOME, "2026*.rcg")), key=os.path.getmtime)
    if files:
        log("录像已定稿: " + files[-1])
        try:
            out = subprocess.run(["grep", "-a", "(team ", files[-1]],
                                 capture_output=True, text=True).stdout.strip()
            if out:
                log("最终记录: " + out.splitlines()[-1])
        except OSError:
            pass
    notify(reason)


def main():
    half = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    limit = int(os.environ.get("WATCH_LIMIT", str(2 * half + 900)))
    stuck = int(os.environ.get("WATCH_STUCK", "60"))
    log("看门狗启动 half=%d limit=%d stuck=%ds" % (half, limit, stuck))
    hist = []
    last_t = None
    last_ts = time.time()
    while True:
        time.sleep(SAMPLE)
        if not os.path.exists(RCG):
            if subprocess.run(["pgrep", "-x", "rcssserver"],
                              capture_output=True).returncode == 0:
                continue
            log("server 已退出，看门狗结束")
            return 0
        b = last_ball()
        if b is None:
            continue
        t, x, y = b
        now = time.time()
        if last_t is not None and t > last_t:
            last_ts = now
        last_t = t
        hist.append((now, x, y))
        hist = [h for h in hist if now - h[0] <= stuck]
        if t > limit:
            stop_all("超时: 已跑 %d 周期（上限 %d）" % (t, limit))
            return 0
        if now - last_ts > 150:
            stop_all("卡死: %d 周期后时间不再前进（%d 秒）" % (t, int(now - last_ts)))
            return 0
        if len(hist) >= max(6, int(stuck / SAMPLE * 0.8)):
            xs = [h[1] for h in hist]
            ys = [h[2] for h in hist]
            if max(xs) - min(xs) < 1.0 and max(ys) - min(ys) < 1.0:
                stop_all("僵局: 球在 (%.1f, %.1f) 附近 %d 秒没动" % (x, y, stuck))
                return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
