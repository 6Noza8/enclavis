# Enclavis 工作台 · 目录入口

`Enclavis工作台.html` 是这个目录里**唯一在用的程序**：单文件、零依赖、离线可跑，双击即开。
其余文件都是它的说明书、校验脚本、AI 交接包、截图和历史归档。

| 项 | 值 |
|---|---|
| 版本 | **v2.4.5**（顶栏显示，机器可读见 `VERSION.json`） |
| 大小 / MD5 | 926,716 B · `10ec5fc2b7622b6ae421388f7d6b2add` |
| 一个文件里有什么 | 编译器（逐行/整体运行、单步、报错定位、语法速查、自动补全）＋ 转译器（正译/反译/往返对比/批量自检）＋ 草稿与版本历史 ＋ 分享链接 ＋ 中/英双语 |
| 转译目标 | JavaScript · Python · C++ · Java · C# |
| 语言面 | 6 个库 / 144 个库函数 / 11 个内置调用 / 5 个常量，默认档步数上限 1,200,000（顶栏 ⏱ 四档可配） |

## 30 秒开始

1. 双击 `Enclavis工作台.html`（用 Chrome / Edge / Safari 新版）
2. 顶栏切「编译器 ⇄ 转译器」；右上 `EN` 切英文界面（选择会记住）
3. 编译器里按 `运行`；转译器里选目标语言再 `运行`
4. 想抄现成的：点 `示例…`，01–18 覆盖基础语法到图形、游戏、音乐、字体、文件、数学

## 先读哪个

| 你是谁 / 要做什么 | 从这里进 |
|---|---|
| 第一次打开这个目录 | 本文件 → 双击 HTML |
| 要写 Enclavis 代码的人 | `Enclavis工作台-使用指南.md`（12 章 + 4 附录），或直接改示例菜单里的代码 |
| 要把目录交给 AI 工具用 | `AGENTS.md`（操作契约）→ `VERSION.json` → `Enclavis_For_AI/api/signatures.md` |
| 要一键确认「这个 HTML 是不是好的」 | `bash scripts/verify.sh` |
| 想知道每个文件从哪来的 | `Enclavis-文件谱系梳理.md` |
| 想找旧版界面图或旧代码 | `归档/`（只读，别当成品） |

## 目录长这样

（`Enclavis工作台-v2.4.5.zip` 从 v2.4.0-fixed 起已把 `截图/` 与 `归档/` 一并打进去，并额外带上《独立审查报告》与《修改计划》；早期 `-v2.4.0.zip` 不含这两目录。）

```
Enclavis工作台.html              ← 程序本体，v2.4.5
Enclavis工作台-使用指南.md        ← 人向教程（12 章 + 4 附录）
Enclavis-AI使用指南.md            ← 机器向说明（Enclavis_For_AI/ 内有同名副本）
README.md  AGENTS.md  VERSION.json  MANIFEST.sha256
Enclavis-文件谱系梳理.md          ← 每个文件的来龙去脉
Enclavis工作台-v2.4.5.zip         ← 唯一应再分发的包（含 截图/ 与 归档/，拿到即完整）
独立审查报告-v2.4.3.md            ← 从零独立审查：8 条缺陷 + 评分 + 复验
修改计划-v2.4.4.md                ← 对应修复计划（R1–R6）与执行结果

Enclavis_For_AI/   AI 交接包：SKILL.md、syntax/errors/transpiler、api/、scripts/、examples/
scripts/           根目录一键核验：verify.sh（核验）、manifest.sh（重算校验和）
examples/          3 个内置示例里没有的源码（圣诞树 125 步、猜数字、暴力解码）
截图/              当前界面图 24 张（v2.3.0 旧界面图 + 转译器/运行 JS + 钢琴演示 6 张 + v2.4.5 兜底档位菜单/弹窗 2 张）
归档/              已退役的前身与历史报告，五组（含 v2.3.0 旧包），见 归档/README.md
```

> 包内**不含** `Enclavis语言完全教程（v2.4.1）.docx`：那是上一版单独交付的 Word 教程，源文件不在本目录、无法随包重建，v2.4.2 起就没有再打进去。需要它请向上一版交付记录索取，或按 `Enclavis工作台-使用指南.md` 重新导出。
> 历史包 `-v2.4.0.zip` / `-v2.4.0-fixed.zip` / `-v2.4.1.zip` / `-v2.4.2.zip` 保留在本目录仅作追溯，**不要再分发**（清单见 `VERSION.json` 的 `superseded`）。

## 三个命令

```bash
bash scripts/verify.sh
# 校验和 → 版本 → API 漂移 → 冒烟 → 批量自检 → 跨目标真跑比对 → 18 示例基线 → 控制流门禁 → 界面烟雾，一条命令出 PASS/FAIL（缺 Node / Chromium 的关标 SKIP）

python3 Enclavis_For_AI/scripts/run_enclavis.py "Enclavis工作台.html" "examples/圣诞树.encl"
# 无头跑一段代码，回输出面板原文，末行应为 [程序结束 · 共 125 步]

python3 Enclavis_For_AI/scripts/extract_api.py "Enclavis工作台.html" --out Enclavis_For_AI/api --diff Enclavis_For_AI/api/api_surface.json
# 换了新 HTML 时重导函数面，--diff 会报新增 / 移除 / 改参
```

## 改版时按这五步走

1. 改 HTML，**顶栏版本号跟 `VERSION.json` 的 `version` 一起改**
2. 重跑 `extract_api.py`，漂移逐条记下来
3. 跑 `bash scripts/verify.sh`，把新基线回填 `VERSION.json` 的 `baselines`
4. 更新 `VERSION.json` 的字节数 / `md5` / `sha256`，再跑 `bash scripts/manifest.sh` 重算 `MANIFEST.sha256`
5. 重新打包 zip，同时把 `Enclavis_For_AI/` 内副本同步

## 已知边界（对外说明时别说满）

- Rust 目标语言未实现；只有 JavaScript 目标带真图形/音频/交互/字体运行时，其余四种转译期给带行号警告、运行到该调用就报错（不再静默返回 0）
- 界面中英双语，但「版本历史」抽屉的标题/按钮与 toast 仍是中文；运行时与语言错误经 `EN_ERR` 模板表翻成英文，未收录条目回落中文；生成代码里的注释仍是中文
- 虚拟盘 `C:` / `D:` 只在内存里，刷新即丢；盘内没有「当前目录」，文件名（不含目录）全局唯一（`Copy` 是文档化例外）；整数只精确到 2^53

> （注：部分内容由豆包 AI 生成）
