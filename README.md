# robocup2d-kit

RoboCup 2D 足球仿真（[rcssserver](https://github.com/rcsoccersim) 19.0.0 / rcssmonitor 19.0.1）用的一套工具脚本，
以及 rcssmonitor 的简体中文汉化。

## 目录

| 路径 | 内容 |
|---|---|
| `tools/` | 对战、选拔、统计、看门狗脚本 |
| `i18n/` | rcssmonitor 19.0.1 简体中文汉化（276 条，含 .ts / .qm / 安装说明） |

## 亮点

### 1. rcssmonitor 中文汉化（`i18n/`）

原版 rcssmonitor 19.0.1 没有任何中文资源。这里提供了完整的一版翻译（菜单、设置对话框、球员类型、关于框等，共 **276 条**，335 处 `tr()` 去重后的全部）：

- `rcssmonitor_zh_CN.ts` / `.qm`：翻译源文件与编译好的 Qt 资源；
- `main.cpp.zh.patch`：在主窗口程序里加载 `QTranslator`（同时加载 Qt 自带的 `qtbase_zh_CN`，让对话框按钮也变中文）；
- `install.sh` / `build_qm.sh`：编译、安装与回滚（自动把原版备份为 `/usr/local/bin/rcssmonitor.en.bak`）。

用法见 [i18n/README.md](i18n/README.md)。

### 2. 工具脚本（`tools/`）

| 脚本 | 作用 |
|---|---|
| `tour.py` | 候选球队选拔：`bout` 单场 / `match` 左右两场配对 / `tour` 双败淘汰 / `series` 多次系列赛；自动开局、解析 rcg、记比分与领地 |
| `demo.py` | 一队或两队开一个演示局：起 server + monitor + 两队各 11 人，自动开赛，挂看门狗与中场接力 |
| `watchdog.py` | 比赛看门狗：僵局、超时、"周期不再前进" 任一触发即收尾并弹窗（停 server 让 rcg 定稿） |
| `half_watch.sh` | 中场接力：到半场边界自动 `dispstart`，让下半场接着开 |
| `stop_battle.sh` | 停掉 server / monitor / 球员 / 看门狗 / 中场接力 |
| `analyze_stall.py` | 统计"贴边线卡死"：贴边帧占比、最长连续贴边帧数与秒数、球速 <0.1 的占比 |
| `rcg_stats.py` | 录制分析：控球、贴近度、阵型半径、球的位置分布 |
| `rcg_reach.py` | 球最深到达的 x、过半场与进入对方腹地的时间占比 |
| `formation_edit.py` / `formation_shift.py` | 批量修改 agent2d 阵型文件（整体前移 / 拉开收窄 / 还原），首次修改自动备份 `.orig` |

## 快速开始

依赖：Ubuntu（22.04+）、rcssserver 19.0.0、rcssmonitor 19.0.1、Python 3、Qt5（汉化需要 `lrelease`）。

```bash
# 1) 把 tools/ 放到 ~/tools（脚本里默认用 ~/tools 和 $HOME 下固定的球队目录）
mkdir -p ~/tools && cp tools/* ~/tools/

# 2) 两队对打（半场 1500 周期）
python3 ~/tools/demo.py helios cyrus 1500

# 3) 单场 / 多次系列赛
python3 ~/tools/tour.py bout helios cyrus 1500 tag1
python3 ~/tools/tour.py series helios cyrus 1500 3 tag2

# 4) 录像分析
python3 ~/tools/rcg_stats.py ~/2026xxxx-Cyrus_0-vs-HELIOS_0.rcg
python3 ~/tools/analyze_stall.py ~/2026xxxx-Cyrus_0-vs-HELIOS_0.rcg

# 5) 停掉一切
bash ~/tools/stop_battle.sh
```

汉化安装（在 rcssmonitor 19.0.1 源码已解压并构建过的前提下）：

```bash
# 见 i18n/README.md：打 main.cpp 补丁 → build_qm.sh → install.sh
```

## 注意

- `tools/tour.py` 的 `TEAMS` 表按常见的本地目录布局写死（`~/csc/Cyrus2DBase-master/src`、`~/teams/helios/src`、`~/Pyrus2D` 等），请按自己的环境修改；
- 脚本里的 `DISPLAY` / XAUTHORITY 逻辑按 Ubuntu GNOME (Xwayland, uid 1000) 写的；
- 看门狗与演示局用 `zenity` 弹通知框（没有 zenity 时静默跳过）；
- 所有脚本都在 RoboCup 2D 仿真环境里实测过；对局比分波动很大。

## 许可与致谢

- 本仓库自行编写的脚本（`tools/`，以及 `i18n/` 下的 `apply_ts.py`、`dump_ts.py`、`build_qm.sh`、`install.sh`）采用 [MIT 许可](LICENSE)；
- `i18n/` 下的 `rcssmonitor_zh_CN.ts`、`rcssmonitor_zh_CN.qm`、`main.cpp.zh.patch` 是 rcssmonitor 的衍生作品，按上游的 **GPL-3.0** 发布，详见 `i18n/LICENSE` 与 GPL 全文 `i18n/COPYING`；
- 致谢 rcssserver / rcssmonitor（rcsoccersim）、Cyrus2DBase、HELIOS、WrightEagle、Pyrus2D 等开源项目。

## 说明

本仓库为个人项目整理，与 RoboCup 组委会及上述上游项目无隶属关系。
