# Enclavis_For_AI — 给 AI 工具的交接包

把这一整个包（本目录 + 上一级的 `Enclavis工作台.html`）交给任何能读写文件、能跑命令的 AI，
它按下面的顺序读完就能上手写代码、改代码、验版本，**不需要**通读 0.86 MB（904,758 B）的 HTML。

## 包里有什么

| 文件 | 给谁用 | 内容 |
|---|---|---|
| `SKILL.md` | AI 主手册 | 四步闭环（定位 → 导函数面 → 写 → 实跑）、十二条硬规则、版本更新协议、脚本用法 |
| `syntax.md` | AI 写代码时 | 语法骨架、缩进、控制流、八段可改模板（带实测输出与步数）、画图五坑 |
| `errors.md` | AI 排错时 | 报错原文 → 修法对照、静默陷阱 |
| `transpiler.md` | AI 调转译器时 | `EN_TRANSPILE` / `EN_REVERSE` 契约、UI 元素 id、双语机制 |
| `Enclavis-AI使用指南.md` | AI 或人 | 机器向的完整说明，比 `SKILL.md` 长 |
| `api/signatures.md` | AI 查签名 | 144 个库函数按库分组的签名表（脚本生成，勿手改） |
| `api/api_surface.json` | 程序 | 版本、库、函数签名、步数上限，机器可读 |
| `scripts/run_enclavis.py` | AI 跑代码 | 无头 Chromium 执行，回输出面板原文 |
| `scripts/audit_workbench.py` | AI 验版本 | 跑「批量自检」，回版本号与 30 次转译的基线 |
| `scripts/extract_api.py` | AI 换版本时 | 从新 HTML 重导函数面，`--diff` 报漂移 |
| `scripts/xcheck.js` | AI 验语义 | 转译 → 真跑 → 与解释器逐字比对（C++ / Java / C# 都真编译），31 组（3 组只比 JS） |
| `scripts/baseline.js` | AI 验示例 | 18 个内置示例跑基线，15 一致 / 3 跳过 |
| `scripts/ctlcheck.js` | AI 验门禁 | 循环外 Break/Continue、函数外 Return 必须被拒 |
| `scripts/ui_smoke.py` | AI 验界面 | 6 项：错误路径 footer、运行 JS 有输出、运行 JS 错误路径 7 秒后仍无 `[超时]`、`By 0` 真中止、运行 JS 出画布、非法 Break 前置拦截 |
| `scripts/verify.sh` | 人/AI 一键 | 校验和 → 版本 → API 漂移 → 冒烟 → 批量自检 → 跨目标比对 → 18 示例基线 → 控制流门禁 → 界面烟雾 |
| `examples/smoke.encl` | 金标 | 4 步冒烟，输出逐字为 `0` / `1` / `2` 三行 + `[程序结束 · 共 4 步]` |
| `examples/圣诞树.encl` | 金标 | 125 步，图形库真实用例 |

## 读的顺序

1. 上级目录的 `AGENTS.md`（有就读，是操作契约）→ 本包 `SKILL.md`
2. `api/` 里查函数，**不要凭记忆写函数名与参数**
3. 写完必须 `run_enclavis.py` 实跑，末行出现 `[程序结束 · 共 N 步]` 才算完成

## 怎么跑

```bash
bash scripts/verify.sh                                  # 自动找上一级的 HTML
bash scripts/verify.sh "../Enclavis工作台.html"         # 或显式给路径
python3 scripts/run_enclavis.py "../Enclavis工作台.html" "examples/smoke.encl"
python3 scripts/audit_workbench.py "../Enclavis工作台.html" --json
```

路径含中文，**命令里一律加引号**。

## 环境要求

- `python3`（三个 Python 脚本只用标准库）
- `node`：`xcheck.js` / `baseline.js` / `ctlcheck.js` 需要（没有则这几关标 SKIP）
- Chromium / Chrome 任一：`run_enclavis.py`、`audit_workbench.py`、`ui_smoke.py` 需要
- `g++` / `javac`（或 ECJ，置 `ENCL_ECJ`）/ `dotnet`（置 `ENCL_DOTNET`）：`xcheck.js` 的 C++ / Java / C# 目标真编译真跑需要（没有则该组标 N/A）
- `extract_api.py` 是纯文本解析，**不需要**浏览器；没有浏览器时仍能查版本、查函数面

## 缺浏览器会怎样

`verify.sh` 里依赖浏览器的关（冒烟、批量自检、界面烟雾）标 `SKIP` 并给出提示，依赖 Node 的关（xcheck / baseline / ctlcheck）同样标 `SKIP`，不伪装成通过。

## 版本

以 `VERSION.json` 为准（本包内有一份，上级目录有一份，`verify.sh` 会核对两者一致）。
`api/` 下的文件由 `extract_api.py` 生成，换新 HTML 时重新生成即可，**不要手改**。

> （注：部分内容由豆包 AI 生成）
