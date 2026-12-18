# rcssmonitor 19.0.1 简体中文汉化

原版 rcssmonitor 19.0.1 自带 335 处 `tr("...")`（去重后 276 条），没有任何翻译文件，也没有加载 `QTranslator` 的代码。
本目录把 276 条全部译成简体中文，并给出加载与安装脚本。

## 文件

| 文件 | 说明 |
|---|---|
| `rcssmonitor_zh_CN.ts` | 翻译源文件（276 条，UTF-8） |
| `rcssmonitor_zh_CN.qm` | `lrelease` 编好的 Qt 资源 |
| `apply_ts.py` | 把中文译文按序号写入 .ts（带原文校验，不匹配就报错而不是写错） |
| `dump_ts.py` | 把 .ts 的 276 条导出为 TSV，方便人工翻译 |
| `build_qm.sh` | 调用 apply_ts.py + lrelease 生成 .qm 并做检查 |
| `main.cpp.zh.patch` | 给 `src/main.cpp` 打的补丁：加载 Qt 自身 `qtbase_zh_CN` 与 `rcssmonitor_zh_CN.qm` |
| `install.sh` | 重新编译并安装到 `/usr/local/bin/rcssmonitor`（原版自动备份件 .en.bak） |

## 安装步骤

前提：已从 rcssmonitor 19.0.1 源码包（官方发布）解压并完成 autotools 构建（`make` 能过）。

```bash
# 1. 源码目录（已解压并构建过、make 能过的 rcssmonitor 19.0.1 源码树）
export BUILD_DIR=$HOME/rcss-build

# 2. 一键：给 src/main.cpp 打加载翻译的补丁 → 生成 .qm → 重新编译 → 安装
#    （原版二进制自动备份为 /usr/local/bin/rcssmonitor.en.bak；脚本可重复执行）
bash install.sh

# 只想重新生成 .qm：
bash build_qm.sh
```

## 说明

- 需要 Qt5 的 `lrelease`（`qtbase5-dev-tools` 或 `qt5-qttools`）与 `qtbase_zh_CN`（`qtbase5-dev` 或发行版的 Qt 翻译包）；
- 只有 `tr()` 包起来的界面文本会被翻译，窗口标题栏和 xdotool 看不到的文本不在范围内；
- `.ts` / `.qm` / `main.cpp.zh.patch` 为 rcssmonitor（GPL-3.0）的衍生作品，按 GPL-3.0 发布（见 `LICENSE`、`COPYING`）；本目录脚本按仓库根目录的 MIT 许可；
- 这是一份非官方翻译，欢迎指正。
