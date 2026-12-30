# AGENTS.md — 给 AI 工具的操作契约

本目录是一个自创语言 **Enclavis** 的单文件工作台项目。读完本文件 + `VERSION.json`，你就能安全操作，不需要先通读 0.89 MB（926,716 B）的 HTML。

## 0. 一句话定位

`Enclavis工作台.html` 是**唯一**权威程序（v2.4.5，md5 `10ec5fc2b7622b6ae421388f7d6b2add`）。
`Enclavis编译器.html`、`Enclavis转译器.html` 是退役前身，**不要**拿来回答或交付。

## 1. 动手前先校验

```bash
md5sum "Enclavis工作台.html"        # 期望 10ec5fc2b7622b6ae421388f7d6b2add
bash scripts/verify.sh              # 一条命令：校验和 → 版本 → API 漂移 → 冒烟 → 批量自检 → 跨目标比对 → 18 示例基线 → 控制流门禁 → 界面烟雾
```

md5 不符 = 用户换了新版本，你手上的事实已过期：跳到 §5，**不要**用旧签名回答。

## 2. 权威事实从哪取（禁止凭记忆）

| 你要什么 | 读哪个 |
|---|---|
| 版本、步数上限、基线数字、已知限制、退役清单 | `VERSION.json` |
| 函数名 / 参数个数 / 参数类型 / 属于哪个库 | `Enclavis_For_AI/api/signatures.md`（用 Grep 精确检索，别整篇读） |
| 全量函数面（程序化比对、批量检查） | `Enclavis_For_AI/api/api_surface.json` |
| 语法骨架、缩进规则、可改模板 | `Enclavis_For_AI/syntax.md` |
| 报错原文 → 怎么修 | `Enclavis_For_AI/errors.md` |
| 转译器接口、UI 元素 id、双语机制 | `Enclavis_For_AI/transpiler.md` |
| 人向完整教程（给用户看的措辞可参考） | `Enclavis工作台-使用指南.md` |

函数面来源优先级：`api/api_surface.json` > `api/signatures.md` > 其它任何文档。三者冲突时以前者为准，并顺手修文档。

## 3. 跑代码（不要靠肉眼判断）

```bash
python3 Enclavis_For_AI/scripts/run_enclavis.py "Enclavis工作台.html" path/to/x.encl
```

- 输出面板原文，末行是 `[程序结束 · 共 N 步]`；只有这一行存在才算跑真了
- 退出码 0 = 跑完（语言错误也会出现在输出里，要读），1 = 环境问题（chromium / 超时）
- 期望值写死在 `VERSION.json` 的 `baselines`：冒烟 4 步、`examples/圣诞树.encl` 125 步、自检 30 次 0 错误 / 60 提示、`xcheck` 31 组全绿（其中 28 组含 Java / C#，真编译真跑）、界面烟雾 6/6、18 示例 15 一致 / 3 跳过
- 环境缺 chromium 时先跑 `verify.sh` 看诊断，**不要**改成「看着对」

## 3.5 目录约定

| 位置 | 性质 |
|---|---|
| 根目录 8 个文件 + `Enclavis_For_AI/` + `scripts/` | 在用，可改可更新 |
| `examples/` | 3 个内置示例里没有的源码，可加新文件 |
| `截图/` | 当前版界面图，新增截图放这里 |
| `归档/` | 已退役（v1.4.3 编译器、v1.1.0 转译器、v2.0–2.2 快照、13 份旧示例），**只读**，不改不删不搬出来 |

## 4. 六条红线

1. 不要为了绕过报错去改 HTML 里的解析器逻辑——先判定是**用户代码的语法/语义错**还是**工作台缺陷**。
2. 不要把退役 HTML、旧 zip 当成品交付（见 `VERSION.json` 的 `superseded`）。
3. 不说「应该能跑」。没跑过就标「未验证」，并给出跑法。
4. 不要改 `api/` 下的文件——它们由 `extract_api.py` 生成，手改会被下次覆盖。
5. 不要移动或删除已有文件：历史产物已归入 `归档/`，当前截图在 `截图/`，**保持原位**；要重组先给方案等确认。
6. 路径含中文，命令里**必须加引号**。

## 5. 用户给了新 HTML：更新五步

1. `python3 Enclavis_For_AI/scripts/extract_api.py "<新.html>" --out Enclavis_For_AI/api --diff Enclavis_For_AI/api/api_surface.json` → 把新增/移除/改参**逐条报给用户**
2. 冒烟：`Enclavis_For_AI/examples/smoke.encl` 期望 4 步
3. `python3 Enclavis_For_AI/scripts/audit_workbench.py "<新.html>"` 期望 `6 示例 × 5 语言 = 30 次 · 错误 0 · 提示 60`，再跑 `node Enclavis_For_AI/scripts/xcheck.js`（31 组）、`node Enclavis_For_AI/scripts/baseline.js`（18 示例）、`node Enclavis_For_AI/scripts/ctlcheck.js`（6 组）
4. 更新 `VERSION.json`（版本、字节、md5、sha256、baselines）+ `bash scripts/manifest.sh`
5. 只改已被实测确认的文档表述，并在该文件留一行「已按 vX.Y.Z 实测」

## 6. 交付格式（本用户偏好）

- 代码块语言标记 `enclavis`，Tab 或空格缩进，**同层对齐**
- 代码后面紧跟三样：逐字预期输出（含 `[程序结束 · 共 N 步]` 那一行）、需要 `Load` 哪些库、一句「改哪个数字/哪行」
- 要文件时给 `.encl`（UTF-8）

## 7. 最容易踩的坑（完整版见 `errors.md`）

- `Int()` / `Real()` 不存在；类型是声明出来的，不是函数转出来的
- `For` 的 `By` **可以省**，省略等价 `By 1`（`For i Is 0 Til 3` 输出 `0 1 2`，不跳起点）；`To` 含终值、`Til` 不含，两个不能同时写
- `Print` 的字符串里出现 `By` **不会**再被当成字体修饰语（v2.4.0 修）；只有字符串**外面**、不在 `Print` 末尾的游离 `By` 才报 `Print 的字体写法是…`
- `&` 拼接会自动转换数字，不必先 `Str()`
- `Write` 是整份覆盖，不是追加；`Openfile … From` 要求文件已存在
- 只有 `Start[x]` / `End[x]` 配对，`If` / `For` / `While` / `Repeat` 没有闭合关键字
- 函数名大小写不敏感（`Roundup` = `RoundUp`），变量名大小写敏感
- 交互与动画循环里每轮要 `Frames(1)`，否则画面不刷新
- **源码里不许出现字面量 `</body>`（或 `</script>`）**：`audit_workbench.py` / `baseline.js` 这类工具是「把脚本串 replace 到 `</body>` 前」注入的，一旦正文里出现这个字符串，脚本会被插进工作台 JS 中间，整段绑定全死（浏览器手点却看不出问题）。拼接 shell 时一律写 `'<\/script><\/body>'`
- 「运行 JS」是在页面内 `iframe srcdoc`（有真 document）里跑生成代码，不是 Worker；Worker 里没有 DOM，`RT.g` 会退化成空实现

> （注：部分内容由豆包 AI 生成）
