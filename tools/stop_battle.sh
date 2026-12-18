#!/usr/bin/env bash
# 停掉 demo/对局相关的一切（server、monitor、球员、中场接力、看门狗）
pkill -x rcssserver 2>/dev/null
pkill -f "tools/half_watch.sh" 2>/dev/null
pkill -f "tools/watchdog.py" 2>/dev/null
pkill -f "sample_player" 2>/dev/null
pkill -f "main.py --player" 2>/dev/null
pkill -f "main.py --goalie" 2>/dev/null
pkill -x rcssmonitor 2>/dev/null
sleep 1
echo "已停止：server、monitor、球员、中场接力、看门狗"
