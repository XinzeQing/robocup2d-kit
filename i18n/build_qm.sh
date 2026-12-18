#!/bin/bash
set -e
cd "$(dirname "$0")" || exit 1
cp -a rcssmonitor_zh_CN.ts rcssmonitor_zh_CN.ts.orig
python3 apply_ts.py
echo "unfinished left: $(grep -c 'type=\"unfinished\"' rcssmonitor_zh_CN.ts || true)"
echo "empty translations: $(grep -c '<translation></translation>' rcssmonitor_zh_CN.ts || true)"
lrelease rcssmonitor_zh_CN.ts -qm rcssmonitor_zh_CN.qm
ls -l rcssmonitor_zh_CN.qm
echo "--- chinese present in qm:"
LC_ALL=C.UTF-8 grep -c -a '设置' rcssmonitor_zh_CN.qm || true
LC_ALL=C.UTF-8 grep -c -a '文件' rcssmonitor_zh_CN.qm || true
