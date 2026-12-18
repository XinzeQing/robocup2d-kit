#!/bin/bash
# half_watch.sh —— 中场接力：到半场边界自动发 (dispstart)，让下半场自己开起来
# 用法: bash ~/tools/half_watch.sh [half_time] [rcg路径] &
#   默认 half_time=3000、rcg=$HOME/incomplete.rcg
# 逻辑: rcssserver 的 Stadium::kickOff() 只在 time()%halfTime()==0 时才动作，
#       所以上半场走到 3000 会停在中场休息。本脚本在上半场结束那几秒连发几次
#       (dispstart)，让下半场接上；下半场走满 2*HALF 或 server 消失/超时即退出。
set -u
HALF=${1:-3000}
RCG=${2:-$HOME/incomplete.rcg}
SENT=0
TRIES=0
START=$(date +%s)
LIMIT=$(( HALF * 2 / 8 + 240 ))
last=0

send_start() {
  python3 - <<'PY'
import socket, time
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(('127.0.0.1', 0))
a = ('127.0.0.1', 6000)
s.sendto(b'(dispinit)\0', a)
time.sleep(0.2)
s.sendto(b'(dispstart)\0', a)
PY
}

echo "half_watch: half=$HALF rcg=$RCG start=$(date +%H:%M:%S)"
while :; do
  el=$(( $(date +%s) - START ))
  if [ "$el" -gt "$LIMIT" ]; then
    echo "half_watch: timeout ${el}s, last show=$last"; exit 0
  fi
  if [ "$el" -gt 20 ] && ! pgrep -x rcssserver >/dev/null 2>&1; then
    echo "half_watch: rcssserver gone, last show=$last"; exit 0
  fi
  t=$(grep -o '^(show [0-9]*' "$RCG" 2>/dev/null | tail -1 | tr -dc '0-9')
  t=${t:-0}
  # 只认"正在写"的 rcg：文件 120 s 没更新说明是上一场的残留，别拿它的 show 值乱发开赛
  age=$(( $(date +%s) - $(stat -c %Y "$RCG" 2>/dev/null || echo 0) ))
  [ "$age" -gt 120 ] && t=0
  [ "$t" -gt "$last" ] && last=$t
  if [ "$t" -ge $(( HALF - 2 )) ] && [ "$t" -le $(( HALF + 40 )) ] && [ "$TRIES" -lt 6 ]; then
    if [ "$SENT" -eq 0 ] || [ $(( el % 10 )) -eq 0 ]; then
      echo "half_watch: t=$t -> dispstart (try $((TRIES+1)))"
      send_start
      SENT=1; TRIES=$(( TRIES + 1 ))
    fi
  fi
  if [ "$t" -ge $(( HALF * 2 - 5 )) ]; then
    echo "half_watch: full time reached, show=$t $(date +%H:%M:%S)"; exit 0
  fi
  sleep 2
done
