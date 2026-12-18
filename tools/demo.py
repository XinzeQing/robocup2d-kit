#!/usr/bin/env python3
"""demo.py <A队> [B队] [半场周期]

两种用法：
  demo.py helios             # HELIOS vs Pyrus（老用法）
  demo.py cyrus helios 1500  # 任意两队对打，第三个数是半场周期
  demo.py cyrus helios       # 第二参数不是数字时，按 3000 半场

起 server + monitor + 两队各 11 人，自动开赛，并挂 half_watch 做中场接力。
停止： bash ~/tools/stop_battle.sh
"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.expanduser("~/tools"))
import tour  # noqa: E402

DISP = {"cyrus": "Cyrus", "cyrus_off": "CyrusOff", "cyrus_low": "CyrusLow",
        "cyrus_high": "CyrusHigh", "cyrus_deep": "CyrusDeep",
        "helios": "HELIOS", "helios_off": "HELIOSOff",
        "wright": "Wright", "pyrus": "Pyrus",
        "helios2": "HELIOS2", "cyrus2": "Cyrus2", "wright2": "Wright2",
        "cyrus9": "Cyrus9", "cyrus11": "Cyrus11", "cyrus12": "Cyrus12"}


def main():
    argv = sys.argv[1:]
    if not argv:
        print("用法: python3 ~/tools/demo.py <A队> [B队] [半场周期]")
        print("可选队伍: " + ", ".join(sorted(tour.TEAMS)))
        print("例: python3 ~/tools/demo.py helios cyrus 1500")
        return 1
    a = argv[0]
    b, half = "pyrus", "3000"
    for extra in argv[1:]:
        if extra.isdigit():
            half = extra
        else:
            b = extra
    for tid in (a, b):
        if tid not in tour.TEAMS:
            print("未知队伍 " + tid)
            print("可选队伍: " + ", ".join(sorted(tour.TEAMS)))
            return 1
    if a == b:
        print("两队不能是同一支")
        return 1

    tour.cleanup()
    if not tour.start_server():
        print("server 没起来，看 /tmp/rcssserver.log")
        return 2

    env = dict(os.environ, DISPLAY=":0")
    auth = sorted(__import__("glob").glob("/run/user/1000/.mutter-Xwaylandauth.*"))
    if auth:
        env["XAUTHORITY"] = auth[-1]
    mon = subprocess.Popen(["rcssmonitor"], env=env, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           start_new_session=True)
    print("monitor pid=%d" % mon.pid)

    tour.launch(a, DISP.get(a, a))
    time.sleep(2.5)
    tour.launch(b, DISP.get(b, b))
    time.sleep(4.0)
    tour.kick()
    print("已开赛: %s vs %s（半场 %s 周期，整场 %s）"
          % (DISP.get(a, a), DISP.get(b, b), half, int(half) * 2))

    subprocess.Popen(["bash", os.path.expanduser("~/tools/half_watch.sh"), str(half),
                      os.path.expanduser("~/incomplete.rcg")],
                     stdin=subprocess.DEVNULL,
                     stdout=open("/tmp/half_watch.log", "ab"), stderr=subprocess.STDOUT,
                     start_new_session=True)
    print("中场接力已挂（/tmp/half_watch.log）；停止用 bash ~/tools/stop_battle.sh")

    subprocess.run(["pkill", "-f", "tools/watchdog.py"])
    subprocess.Popen(["python3", os.path.expanduser("~/tools/watchdog.py"), str(half)],
                     stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)
    print("看门狗已挂（僵局/超时自动收尾，日志 /tmp/watchdog.log）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
