# Enclavis 工作台 · 交接与 Debug 指南

> 面向接手这个仓库的 AI / 人。读完这一份就能改代码、跑回归、判断「到底是工作台坏了还是我改坏了」。
> 对应版本：**v2.4.4**（2026-12-28）。本文件是仓库内交接件，**不进分发包、也不进 `MANIFEST.sha256`**（改了它不用重打包）。本文件不重复语法教程，只讲**怎么定位问题**；语法看 `Enclavis_For_AI/syntax.md`，报错对照看 `Enclavis_For_AI/errors.md`。

---

## 0. 一句话定位

`Enclavis工作台.html` 是**唯一权威产物**：单文件、零依赖、零外链，双击即用，内含编译器 + 双向转译器（Enclavis ⇄ JS / Python / C++ / Java / C#）。其余所有文件都是它的文档、验证脚本或历史快照。

当前指纹（改完必须同步，见 §7）：

| 项 | 值 |
|---|---|
| 字节 | 920,466 |
| md5 | `3a5d14e01d41ee55062d501878f32dc2` |
| sha256 | 见 `VERSION.json` |
| 包 | `Enclavis工作台-v2.4.4.zip`（7,059,508 B，170 条目，md5 `66c553a329b6f18892f3e02e9f835061`；旧包 `-v2.4.2 / -v2.4.1 / -v2.4.0-fixed / -v2.4.0.zip` 保留在根目录，只读不复用） |

---

## 1. 三条命令上手

```bash
cd <仓库根>                                   # 本项目为 /home/user/Doubao/chats/38458947986906626
bash scripts/verify.sh                        # 19 关全量门禁，唯一权威判据；全 PASS 才算没坏
node Enclavis_For_AI/scripts/xcheck.js "Enclavis工作台.html"   # 只要跨端语义，约 2–4 分钟
python3 Enclavis_For_AI/scripts/ui_smoke.py "Enclavis工作台.html"  # 只要界面行为，约 20 秒
```

`verify.sh` 内部依次跑：大小/md5/sha256 → 版本号 → 函数面漂移 → 冒烟 4 步 → 批量自检 30 次 → 31 组跨端（含 Java 28 组 / C# 28 组真编真跑）→ 控制流 6 组 → 界面 6 项 → 18 示例基线。**任何一项 FAIL 都要先修它，不要继续叠加改动。**

---

## 2. 目录与「权威来源」

```
Enclavis工作台.html              ← 唯一权威程序（改这里）
VERSION.json / MANIFEST.sha256   ← 机器可读版本 + 校验清单（脚本生成，别手改清单）
AGENTS.md                        ← 给 AI 的操作契约（红线、坑、交付格式）
README.md / Enclavis-文件谱系梳理.md   ← 人向入口 / 文件血缘
Enclavis工作台-使用指南.md        ← 人向教程（12 章 + 4 附录）
Enclavis-AI使用指南.md            ← 给 AI 的生成指南
Enclavis_For_AI/                 ← AI 交接包（SKILL.md + syntax/errors/transpiler + api/ + scripts/ + examples/）
scripts/verify.sh, manifest.sh   ← 薄封装
examples/ 截图/ 归档/            ← 独有示例 / 当前界面图 / 历史快照（只读）
```

**取事实的顺序**：`Enclavis工作台.html` 的真代码 > `VERSION.json` > `api/signatures.md`（脚本从 HTML 导出）> 各 `.md` > 记忆与历史对话。
文档写错时改文档，**不要**为了让文档成立去改运行期行为——这是本项目的明确立场。

---

## 3. 硬约束（违反即返工）

1. **单文件**：所有 CSS / JS / 字体 base64 内联；`http(s)://` 与 `fetch(` 出现次数必须是 0。
2. **核心段不许动结构**：`/*@CORE-START*/ … /*@CORE-END*/` 之间的边界保留。
3. **对外接口只增不改**：`window.Enclavis.*`、`window.EN_TRANSPILE`、`window.EN_REVERSE` 的签名与返回形状。
4. **UI 稳定**：配色、字号、按钮尺寸、双栏布局、中/英双语结构、`localStorage` 键名、`#code=` 分享格式。
5. **默认中文**：新增任何中文文案必须同时给英文（`TT(zh, en)`）。
6. **源码里禁止出现字面量 `</body>` / `</script>`**（见 §4 第 1 条，这是本项目最容易死人的坑）。
7. **报错优于静默**：任何「悄悄返回占位值」的实现都算缺陷。

---

## 4. 已知坑（都是真踩过的，按踩坑概率排序）

1. **注入型工具会被 `</body>` 字面量整死。**
   `audit_workbench.py` / `baseline.js` 是「把脚本 `replace` 到 `</body>` 前」再注入页面的。若工作台的 JS 字符串里出现真 `</body>`，脚本会被插进工作台 JS 中间，**整段绑定全死**；而手动点浏览器一切正常，极易误判。
   症状：所有注入型脚本读到空输出 / `undefined`，Playwright 手动点却好的。
   处理：拼接 HTML 片段时写 `'<\/script><\/body>'`，注释里也别写字面量。
2. **Playwright 必须显式指定 Chromium。**
   默认的 headless_shell 与系统版本不匹配，会报 `Executable doesn't exist`。所有脚本内固定 `executable_path="/usr/local/bin/chromium"`。
3. **「运行 JS」的 5 秒看门狗会误杀下一次运行。**
   上一轮 `setTimeout` 未撤销，5 秒后把**新一轮**的画框摘掉（表现为「第一次能画、第二次空白」）。已在 `clearStage()` 里用 `jsCancel()` 撤销，且定时器内校验 `jsFrame !== frame`。新增运行类功能时沿用这个模式。
4. **Java / C# 的工具链不是报告里假设的那套。**
   本机无 `javac`、无 Visual Studio：Java 用 `~/.local/ecj.jar`（ECJ 3.33.0，编到 class 55），C# 用 `~/.local/dotnet/dotnet`（.NET SDK 8.0.428）。`g++` / `python3` / `node` 正常。写文档别照抄「javac / mcs」。
5. **`__pycache__` 会混进 zip。**
   打包时排除 `*__pycache__*`；但**不要**用 `-x "*.zip"` 一刀切——`归档/` 里就有历史 zip，会被一起排掉。
6. **清单顺序坑：`verify.sh` 会重写 `api/` 两个文件。**
   正确顺序永远是：改 HTML → `extract_api.py` 重导 → 跑 `verify.sh` → **再** `bash scripts/manifest.sh` → **再**打包。先清单后跑校验，包内 `sha256sum -c` 必然报 `FAILED`。
7. **`index` 与 `id` 双套命名**：编译器视图用 `#editor` / `#btnRun`，转译器视图用 `#t-src` / `#t-btnRun` / `#t-btnExec` / `#t-output` / `#t-code`。写自动化时容易点错视图。
8. **给运行期辅助函数加「手工装箱」判据会踩推断类型的坑。**
   v2.4.2 收尾时按 `inferType(arg) === "any"` 决定「把这个操作数包成 `Rt.Val` / `rt::Value`」，结果函数形参在 `info.vars` 里根本不存在（推断成 `num`，实际生成代码里是 `double`），Java / C# 于是编不过：`acmp(String, Val, Val)` 不适用 `(String, double, Val)`（`R10-递归只有120层` 就是这么红的）。
   结论：**不要在生成端猜类型再装箱**。v2.4.3 改为「生成端原样传、运行端归一化」——C++ 用 `tov()` 模板重载、Java / C# 用 `Object` 参数 + `toVal()`，`aop/acmp/numarg` 自己把 `double / string / bool / Char / Arr / Num / Val` 统一成值类型。新增此类辅助函数时沿用这个模式。
9. **「给未声明名字赋值」在解释器与生成端曾经分叉。**
   解释器报 `变量 “x” 还没有声明`，五个目标却静默建了个隐式局部（`hoistOf` 的「决策 C」），于是同一段 `x Is 5` 解释器红、生成代码正常打印 `5`。v2.4.3 起 `assign()` 在「整个函数都没 `Claim` 过、也不是形参」时直接生成 `rt.err("语义错误：变量 “x” 还没有声明（先用 Claim 声明）")` 并 return；形参靠生成期的 `this.curRec` 豁免。**改赋值逻辑时别把这条豁免丢掉**，否则 `R5-数组传参不是深拷贝` 会立刻红。
10. **示例 13 是无出口交互循环**：无头跑会顶到 120 万步上限再报错，这是**预期**的，别当缺陷（`baseline.js` 里标 SKIP）。

---

## 5. v2.4.2 / v2.4.3 修了什么（复现与回归手段）

| 编号 | 缺陷 | 根因位置 | 怎么验 |
|---|---|---|---|
| H1 | 「运行 JS」看不到画布 | `runJs()` 把代码丢进无 DOM 的 Worker，`RT.g` 退化 | `ui_smoke.py` 第 4 项：画框内 canvas ≥ 2 |
| H2 | `Copy` 后裸名读写静默错位 | `fsTarget()` 裸名直接落 `C:/name` | `xcheck` X21（五端同报歧义） |
| H3 | 跨类型算子 / 数值内建 / `Fact` 负数 / 除零 / `List` 排序不一致 | 转译器缺类型前置检查；各端文案各写一套 | `xcheck` X22、X23（五端都在**转译期**拒绝） |
| H4 | footer 口径不实（Run JS 假装有步数） | `runJs()` 收尾、`runEnclavis()` 缺 footer | `ui_smoke.py` 第 3 项：错误路径有 `除数不能为 0`、无 `[程序结束` |
| H5 | 文档/元数据互相矛盾（「只留提示并跳过」「Claim 在未执行分支算未声明」等） | 各 `.md` 与 About、示例注释 | 人工对读；`verify.sh` 的「提示数 60 与 VERSION 一致」会拦住数字漂移 |
| H6 | 清单漏项、版本号残留在旧值 | `manifest.sh` 清单、各处徽标 | `verify.sh` 前两关（大小/md5/版本） |
| N1 | 「运行 JS」报错后仍被 5 秒看门狗判成死循环（打 `[超时]`、摘画框） | `runJs()` 的 `onMsg` `err` 分支只追加文本，不 `clearTimeout`、不置 `done` | `ui_smoke.py` 第 3 项：等满 7 秒，输出有 `除数不能为 0`、**无** `[超时]` |
| N2 | `For … By 0` 报完错还继续往下跑 | 画框 shell 把 `RT.err` 改成只 `postMessage` 不抛，生成器的「报错即中止」失效 | `ui_smoke.py` 第 4 项：`By 0` 后不得出现 `after` |
| N3 | `<any>` 绕过静态检查：JS 静默 `TRUE`/`1x`/`NaN`、Python 裸 `Traceback`、Java/C# 编译失败 | 生成端只对 `any` 设特判，运行端没有统一检查函数 | `xcheck` X24–X27（五端与解释器逐字一致） |
| N4 | 收尾口径「只有成功才有」与实现不符；`ui_smoke` 等太短测不到看门狗 | `VERSION.semantics.error_footer`、`transpiler.md`、`ui_smoke.py` 的 2.2s | 文档对读 + `ui_smoke.py` 6/6 |
| N5 | 「未声明就赋值」解释器红、五端绿 | `assign()` 无 `declType` 时照旧生成赋值 | `xcheck` X27（五端同文案中止） |
| N6 | `R10-递归只有120层` 在 Java / C# 编译失败（v2.4.2 尾部回归） | `boxVal()` 按 `inferType` 判 `any` 装箱，形参被漏判 | `xcheck` 26/26；`node scripts/xcheck.js` 里 `R10` 五端 OK |

**关键行为契约**（改动时别破坏）：

- 「运行 JS」= 页面内 `iframe srcdoc` 执行生成代码，**成功与报错都**收尾为 `[运行结束 · 运行 JS 预览（步数未统计）]`——那行只是「预览结束」，不是步数统计，**不伪造步数**，也不是成功标记。
- 「运行 JS」的一次运行只有一个终点 `finish()`（撤看门狗 + 摘监听 + 追加收尾）；`RT.err` 真抛（带 `__enclavisReported`，外壳 catch 去重），`RT.crash` 只 post。
- 编译器视图与反向模式走解释器，步数真实，收尾 `[程序结束 · 共 N 步]`（错误路径也打）。
- 类型明确不符 → **转译期**拒；`any` → 运行期查，五端由 `aop / acmp / numarg` 统一（文案逐字一致）。
- 整个函数没 `Claim` 过就赋值 → 五端与解释器同文案中止（形参豁免）。
- 图形/音频/交互/字体在非 JS 目标：保留调用形状，跑到就带行号报错，不返回占位。

---

## 6. Debug 流程（照这个顺序，别跳）

1. **先归类**：是「跑不出预期输出」（语义）还是「界面不对」（UI）还是「脚本读不到东西」（注入）？
2. **语义问题**：写最小 `.encl` → 丢进 `xcheck.js` 的 `xcases/` → 看五端 verdict。
   - 只有 JS 错 → 生成端 runtime 问题；
   - 只有解释器错 → `Enclavis.interpret` 与生成端规则分叉（H2 就是这类）；
   - 五端都错 → 语义设计或文档问题，先定契约再改代码。
3. **界面问题**：`ui_smoke.py` 加一条断言再改代码（先让测试红，再让它绿）。不要只靠截图判断。
4. **注入问题**：先 `grep -c "</body>"` 查 §4 第 1 条；再确认工具是不是把脚本插到了正确位置。
5. **判「是历史遗留还是我改坏的」**：`/tmp/base241` 思路——从上一版 zip 解出旧 HTML，同一命令跑两遍对比。历史包 `Enclavis工作台-v2.4.1.zip` 就在根目录。
6. **改完必须**：`bash scripts/verify.sh` 全 PASS → `manifest.sh` → 打包 → 解压到干净目录再跑一遍 `verify.sh` 与 `sha256sum -c`。

---

## 7. 发版流程（照抄，别自创）

1. 改 `Enclavis工作台.html`（片段 `str.replace` 且 `assert count == 1`，别整文件重写）。
2. 若动了 `G('Name',[...],fn)` 注册表：`python3 Enclavis_For_AI/scripts/extract_api.py "Enclavis工作台.html" --out Enclavis_For_AI/references` 重导，并确认 `verify.sh` 的「函数面无漂移」PASS。
3. 版本号只改**当前版本表述**（顶栏 `.ver`、About 副标题与正文、各 md 头部、`VERSION.json`）；历史行（2.4.0 / 2.4.1 条目、`superseded`）不动。
   **版本位规则**：只有缺陷修复 → 补丁位（2.4.x）；加语义 → 次版本位；语法/接口破坏 → 主版本位。
4. 更新 `VERSION.json` 的 `bytes / md5 / sha256 / baselines / layout.package`，同步 `cp VERSION.json Enclavis_For_AI/VERSION.json`。
5. `bash scripts/verify.sh` → `bash scripts/manifest.sh` → `zip -q -r "Enclavis工作台-vX.Y.Z.zip" ... -x "*__pycache__*"`（清单见 `VERSION.layout.package_contents`）。
6. 解压到 `/tmp` 独立目录，`sha256sum -c MANIFEST.sha256` + `bash scripts/verify.sh` 双绿后才算交付。
7. 旧包一律保留，不覆盖不删。

---

## 8. 现状：还没解决的（别当成已修）

- `Enclavis语言完全教程（v2.4.1）.docx` 不在本机，v2.4.2 起也没再打进包（`README.md` 已如实说明）。里面若写「非 JS 目标只留提示并跳过」，是旧口径，与现在的「运行到即报错」冲突——需用户提供源文件才能重出。
- `截图/转译器预览-运行JS出画布.png` 顶栏仍是 v2.4.2：界面没变，但徽标与新版不一致，要发版截图需重截。
- 代码注释里仍保留 `/* v2.4.1：… */` 这类历史标注（记录 2.4.1 引入的行为），不是漏改。
- Rust 目标语言未实现。
- 生成代码里的注释仍是中文（英文界面下也是），属已知未做。
- `界面语言` 抽屉标题/按钮、部分 toast 仍是中文原文（运行时错误已走 `EN_ERR` 模板表，未收录条目回落中文）。

## 9. 用户要的答复格式

每条修复一段：**编号｜根因（指到函数）｜改了哪些文件｜改法一句话｜验证命令与实测输出｜残留风险**；阶段末给全量回归表 + 未解决项 + 结论（≤10 行）。偏好清单式分点、可直接执行的交付，反感「靠改文档掩盖运行期缺陷」。

> 部分内容由豆包 AI 生成。
