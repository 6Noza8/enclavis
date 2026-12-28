# 工作台结构 · 转译器 · 双语（v2.3.0 起，v2.4.3 复核）

> 这份文件服务于「要给工作台本身动刀」的场景：改转译器、加示例、动界面文案。**纯写 Enclavis 代码不需要它。**
> 所有 id / 全局函数名都是从当前（v2.4.3）HTML 里直接 grep 出来的，不是记忆。

## 1. 两个视图，一份文件

| 视图 | 切换器 | 说明 |
|---|---|---|
| 编译器 Compiler | `.wbmodes button[data-view="comp"]` | `#editor` 写代码 → `#btnRun` 运行 → `.out` 输出 |
| 转译器 Transpiler | `.wbmodes button[data-view="trans"]` | `#t-src` 源码 → `#t-code` 生成代码 → `#t-output` 输出 |

两侧编排按钮都带自己的 id：`#btnLang`（编译器语言）、`#t-btnLang`（转译器语言）。

## 2. 转译器对外接口（在页面里可直接调用）

```js
window.EN_TRANSPILE(src, lang)  // → { code, diags, error }   lang: js|py|cpp|java|cs（VERSION 里的 javascript/python 只是展示名，传进来会得到 undefined 结果）
window.EN_REVERSE(src, lang)    // → { code, diags }           lang 同上（js|py|cpp|java|cs），五种语言都支持
```

- `EN_TRANSPILE` 返回的是**纯生成代码**（不含运行时）；界面上展示/复制/下载时才拼上 `getRuntimeText(lang)`。
- `EN_TRANSPILE` 前置一道 `illegalControlFlow(ast)`：循环外的 `Break/Continue`、函数外的 `Return` 直接返回 `{code:"", diags:[{level:"error"}…], error: LangError}`，界面显示「// 转译中断：…」，不生成跑不起来的代码。
- 运行时 helper 命名：通用 `RT.*`（`RT.out` / `RT.fmt` / `RT.g`）、数学 `M.*`、图形 `RT.g.*`、文件 `fs_*`。
- 反译内核：`lex(src, lang)` → `Parser` → `buildEnclavis`，运行时路径经 `RT2EN` 表还原成内置函数名（如 `M.round` → `Round`）。

## 3. 能力矩阵（`LIB_UNSUPPORTED` 控制）

| 能力 | JS | Python | C++ | Java | C# |
|---|---|---|---|---|---|
| 逻辑 / 字符串 / 数组 / 函数 / 递归 | ✅ | ✅ | ✅ | ✅ | ✅ |
| `#Enfile` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `#Enmaths` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `#Engraphics` | ✅ 真跑 `RT.g.*` | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 |
| `#Engames` / `#Enmusic` / `#Enfonts` | ✅ 真跑 | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 |

```js
const LIB_UNSUPPORTED = { Engraphics: 1, Engames: 1, Enmusic: 1, Enfonts: 1 };
```

非 JS 目标遇到这四个库：转译期记一条**带行号**的诊断 + 生成注释 `… 在当前目标下不生成代码`，**不中断转译**；但生成代码里对应位置是运行期 `unsupported()`——跑到那里直接抛 `“X” 在当前目标语言下没有实现：图形 / 音频 / 交互 / 字体接口只在 JavaScript 目标生效…`，**不再伪造 0**。（v2.4.0 删掉了旧的 `gfxWarn` 静默提示，因为「能跑但不出画面」与运行期报错自相矛盾。）
JS 目标则是注释 `Load #X：图形 / 音频 / 交互运行时已内置（浏览器里自动出现画布）` 并生成真调用。

## 4. 反向译的已知偏移（改反译时必看）

1. **实参丢失**：`ZEROARG` 里的无参接口（`MouseX/MouseY/MouseDown/AnyKey/LastKey/TextSize/Tempo/Frames/Now`）只还原名字。
2. **第三方库 / 类 / 泛型容器** → 占位变量 + 注释，不猜测语义。
3. **`for` 改写**产生 `_endN` / `_stepN` 临时变量，反译器会自动在 `Start[Main]` 后补 `Claim`（避免「还没有声明」）；但步长表达式可能被化简。

4. **「运行 JS」的执行环境是 `iframe srcdoc`**（v2.4.2 起，v2.4.3 定稿）：`runtimeText("js") + body` 拼进画框，`RT.out / nl / flush / err / crash` 改写成 `parent.postMessage`，父页增量回填 `#t-output`；画框舞台按需插入 `#t-output` 之后（`.jsstage`），跑完 / 清空由 `clearStage()` 连 `with-stage` 类一起移除。
   - **一次运行只有一个终点 `finish()`**：`clearTimeout` + 摘 `message` 监听 + `jsCancel=null` + 追加收尾行。成功（`ok`）与第一条错误（`err`）都走它，所以**错误路径也会撤掉 5 秒看门狗**（v2.4.3 前只撤 `ok`，报错后 5 秒被误判成死循环、打 `[超时]` 并摘画框）。
   - **`RT.err` 是真抛**：`postMessage → new Error(m) → 打 __enclavisReported 标记 → throw`；外壳 `try{body}catch(e){ if(!e || !e.__enclavisReported) postMessage(err) }` 去重。生成器里「`RT.err(...)` 之后还有代码」的检查（如 `For … By 0`）因此真的中止。`RT.crash` 只 post 不抛（它只被尾部 `.catch(RT.crash)` 调用，再抛会产生未处理 Promise 拒绝）。
   - **收尾行两种结局都打**：`[运行结束 · 运行 JS 预览（步数未统计）]`。这不是解释器步数，只是「本次预览结束」——不要读成成功标记，也不要在文档里说「只有成功才有」。

## 5. 两把尺子（回归基线，v2.4.3）

| 尺子 | 按钮 | 基线 |
|---|---|---|
| 批量自检（30 次转译） | `#t-btnAudit` | `6 个示例 × 5 种目标语言 = 30 次转译 · 错误 0 · 提示 60 · 语法/括号异常 0 · 往返失败 0`（06 行四个非 JS 目标各 `okw15`） |
| 往返对比 | `#t-btnDiff` | 结构一致率 **93.1%**（忽略注释/空白，`JavaScript → Enclavis`） |
| 跨目标真跑（脚本） | `scripts/xcheck.js` | 同一段代码喂解释器 + 五目标，逐字比：**26/26 组一致**（X14 / X18 / X19 只比 JS）；C++ 用 `g++`、Java 用 `javac`/ECJ（class 55）、C# 用 `dotnet build` 真编译真跑 |

一条命令复跑自检（无头，不改文件）：

```bash
python3 Enclavis_For_AI/scripts/audit_workbench.py Enclavis工作台.html
```

其它转译器按钮：`#t-btnRun`（Translate）、`#t-btnExec`（Run JS）、`#t-btnCopy`、`#t-btnSave`、`#t-btnClearOut`、`#t-btnDiagToggle`、`#t-samples`（示例下拉）、`#t-langs`（目标语言）、`#t-langName`、`#t-codeTitle`、`#t-aboutModal`。

## 6. 双语机制（改文案必须遵守）

- 启动极早脚本：读 `localStorage['enclavis:lang']` → 设 `window.LANG` → 给 `<html>` 加 `lang-en` class → 定义 `window.TT(zh, en)` 与 `window.setLang(l)`。
- CSS 两条规则做零重渲染切换：`html.lang-en .lz{display:none}` / `html:not(.lang-en) .le{display:none}`。
- 静态块写法：中文包 `<div class="lz">…</div>`，英文包 `<div class="le">…</div>`。
- 动态字符串：一律 `TT("中文", "English")`，不要手写三元。
- 切语言时的刷新钩子：`window.__onLangChange`（末尾 i18n 脚本注册）、`window.__transRefresh`（转译器重排标题/结果）、`window.__rebuildSampleMenu`（示例菜单重建）。
- 编译器示例的英文名表：`window.SAMPLE_I18N`（按中文名索引，18 条）；转译器：`SAMPLES_EN` + `RNAME_EN`（6 条）。
- 仍是中文（设计如此）：「版本历史」抽屉的标题与按钮、toast、生成代码里的注释。运行时与语言错误经 `EN_ERR` 模板表翻成英文，**未收录的条目才回落中文**。

## 7. 改 HTML 的安全姿势

1. **先备份**：`cp Enclavis工作台.html /tmp/wb.bak.html`。
2. **片段替换法**：把要改的片段写进 `/tmp/patch.txt`，用 python `str.replace(old, new)` 并 `assert s.count(old) == 1`，禁止全局盲替。
3. **改完必跑**：
   ```bash
   python3 Enclavis_For_AI/scripts/extract_api.py Enclavis工作台.html --out Enclavis_For_AI/api --diff Enclavis_For_AI/api/api_surface.json
   python3 Enclavis_For_AI/scripts/audit_workbench.py Enclavis工作台.html          # 期望 30 次 · 错误 0 · 提示 60
   python3 Enclavis_For_AI/scripts/run_enclavis.py Enclavis工作台.html examples/圣诞树.encl   # 期望 125 步
   bash scripts/verify.sh                                                          # 九关一起过（缺 Node/Chromium 的关标 SKIP）
   ```
4. **版本号只有一个来源**：改功能就同步顶栏徽标（`.ver`，当前 `v2.4.3`）与 About 弹窗副标题，别留旧号（v2.2.0 / v1.1.0 都曾残留过）。
5. 截图验证要注入 `*{transition:none!important;animation:none!important}`，否则抓到过渡中间态。
