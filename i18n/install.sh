#!/bin/bash
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
BUILD_DIR="${BUILD_DIR:-$HOME/rcss-build}"
cd "$BUILD_DIR/rcssmonitor-rcssmonitor-19.0.1" || exit 1

# 1) 给 src/main.cpp 打上加载 QTranslator 的补丁（已打过则跳过）
if [ -f src/main.cpp.zh_ok ]; then
  cp -a src/main.cpp.zh_ok src/main.cpp
elif ! grep -q 'QTranslator' src/main.cpp; then
  patch -p0 < "$HERE/main.cpp.zh.patch" || { echo PATCH_FAIL; exit 1; }
fi
grep -n 'QTranslator' src/main.cpp | head

# 2) 把译文写进 .ts 并编译成 .qm
bash "$HERE/build_qm.sh" || exit 1

# 3) 重新编译 rcssmonitor
make -j8 >/tmp/mk3.log 2>&1 && echo BUILD_OK || { echo BUILD_FAIL; tail -25 /tmp/mk3.log; exit 1; }
ls -l src/.libs/rcssmonitor

# 4) 停掉正在运行的 monitor，备份原版并安装
pkill -f 'rcssmonitor' 2>/dev/null
sleep 1
if [ ! -f /usr/local/bin/rcssmonitor.en.bak ]; then
  sudo cp -a /usr/local/bin/rcssmonitor /usr/local/bin/rcssmonitor.en.bak && echo "backup made"
else
  echo "backup already exists: $(ls -l /usr/local/bin/rcssmonitor.en.bak)"
fi
sudo install -m 755 src/.libs/rcssmonitor /usr/local/bin/rcssmonitor
sudo mkdir -p /usr/local/share/rcssmonitor
sudo install -m 644 "$BUILD_DIR/rcssmonitor_zh_CN.qm" /usr/local/share/rcssmonitor/rcssmonitor_zh_CN.qm
ls -l /usr/local/bin/rcssmonitor* /usr/local/share/rcssmonitor/
md5sum "$BUILD_DIR/rcssmonitor_zh_CN.qm" /usr/local/share/rcssmonitor/rcssmonitor_zh_CN.qm
echo "== translator path compiled into the binary:"
strings /usr/local/bin/rcssmonitor | grep -c 'rcssmonitor_zh_CN'
echo "回滚： sudo cp -a /usr/local/bin/rcssmonitor.en.bak /usr/local/bin/rcssmonitor"
