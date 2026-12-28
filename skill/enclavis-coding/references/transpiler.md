# 工作台结构 · 转译器 · 双语（已按 v2.4.4 复核）

> 这份文件服务于「要给工作台本身动刀」的场景：改转译器、加示例、动界面文案。**纯写 Enclavis 代码不需要它。**
> 所有 id / 全局函数名都是从 v2.4.4 的 HTML 里直接 grep 出来的，不是记忆。

## 1. 两个视图，一份文件

| 视图 | 切换器 | 说明 |
|---|---|---|
| 编译器 Compiler | `.wbmodes button[data-view="comp"]` | `#editor` 写代码 → `#btnRun` 运行 → `.out` 输出 |
| 转译器 Transpiler | `.wbmodes button[data-view="trans"]` | `#t-src` 源码 → `#t-code` 生成代码 → `#t-output` 输出 |

两侧编排按钮都带自己的 id：`#btnLang`（编译器语言）、`#t-btnLang`（转译器语言）。

## 2. 转译器对外接口（在页面里可直接调用）

```js
window.EN_TRANSPILE(src, lang)  // → { code, diags, error }   lang: javascript|python|cpp|java|cs
window.EN_REVERSE(src, lang)    // → { code, diags }           五种语言都支持
```

- `EN_TRANSPILE` 返回的是**纯生成代码**（不含运行时）；界面上展示的会先拼上 `getRuntimeText(lang)`。
- 运行时 helper 命名：通用 `RT.*`（`RT.out/Rt.fmt/...`）、数学 `M.*`、图形 `RT.g.*`、文件 `fs_*`。
- 反译内核：`lex(src, lang)` → `Parser` → `buildEnclavis`，运行时路径经 `RT2EN` 表还原成内置函数名（如 `M.round` → `Round`）。

## 3. 能力矩阵（`LIB_UNSUPPORTED` 控制）

| 能力 | JS | Python | C++ | Java | C# |
|---|---|---|---|---|---|
| 逻辑 / 字符串 / 数组 / 函数 / 递归 | ✅ | ✅ | ✅ | ✅ | ✅ |
| `#Enfile` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `#Enmaths` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `#Engraphics` | ✅ 真跑 `RT.g.*` | ⚠️ 占位 | ⚠️ 占位 | ⚠️ 占位 | ⚠️ 占位 |
| `#Engames` / `#Enmusic` / `#Enfonts` | ✅ 真跑 | ⚠️ 占位 | ⚠️ 占位 | ⚠️ 占位 | ⚠️ 占位 |

```js
const LIB_UNSUPPORTED = { Engraphics: 1, Engames: 1, Enmusic: 1, Enfonts: 1 };
```

非 JS 目标遇到这四个库：`gfxWarn(line)` 记一条提示 + 生成注释 `… 目标只有占位实现，画面不会出现`，**不中断转译**。
JS 目标则是注释 `Load #X：图形 / 音频 / 交互运行时已内置（浏览器里自动出现画布）` 并生成真调用。

## 4. 反向译的已知偏移（改反译时必看）

1. **实参丢失**：`ZEROARG` 里的无参接口（`MouseX/MouseY/MouseDown/AnyKey/LastKey/TextSize/Tempo/Frames/Now`）只还原名字。
2. **第三方库 / 类 / 泛型容器** → 占位变量 + 注释，不猜测语义。
3. **`for` 改写**产生 `_endN` / `_stepN` 临时变量，反译器会自动在 `Start[Main]` 后补 `Claim`（避免「还没有声明」）；但步长表达式可能被化简。

## 5. 两把尺子（回归基线，v2.4.4）

| 尺子 | 按钮 | 基线 |
|---|---|---|
| 批量自检 | `#t-btnAudit` | `6 个示例 × 5 种目标语言 = 30 次转译 · 错误 0 · 提示 60 · 语法/括号异常 0 · 往返失败 0` |
| 往返对比 | `#t-btnDiff` | 结构一致率 **93.1%**（忽略注释/空白，`JavaScript → Enclavis`） |

一条命令复跑自检（无头，不改文件）：

```bash
python3 ~/.doubao/agent_mode/workspace/.user_skills/enclavis-coding/scripts/audit_workbench.py Enclavis工作台.html
```

其它转译器按钮：`#t-btnRun`（Translate）、`#t-btnExec`（Run JS）、`#t-btnCopy`、`#t-btnSave`、`#t-btnClearOut`、`#t-btnDiagToggle`、`#t-samples`（示例下拉）、`#t-langs`（目标语言）、`#t-langName`、`#t-codeTitle`、`#t-aboutModal`。

## 6. 双语机制（改文案必须遵守）

- 启动极早脚本：读 `localStorage['enclavis:lang']` → 设 `window.LANG` → 给 `<html>` 加 `lang-en` class → 定义 `window.TT(zh, en)` 与 `window.setLang(l)`。
- CSS 两条规则做零重渲染切换：`html.lang-en .lz{display:none}` / `html:not(.lang-en) .le{display:none}`。
- 静态块写法：中文包 `<div class="lz">…</div>`，英文包 `<div class="le">…</div>`。
- 动态字符串：一律 `TT("中文", "English")`，不要手写三元。
- 切语言时的刷新钩子：`window.__onLangChange`（末尾 i18n 脚本注册）、`window.__transRefresh`（转译器重排标题/结果）、`window.__rebuildSampleMenu`（示例菜单重建）。
- 编译器示例的英文名表：`window.SAMPLE_I18N`（按中文名索引，18 条）；转译器：`SAMPLES_EN` + `RNAME_EN`（6 条）。
- 仍是中文（设计如此）：分享链接 / 版本历史两个抽屉、toast、运行时与语言错误原文、生成代码里的注释。

## 7. 改 HTML 的安全姿势

1. **先备份**：`cp Enclavis工作台.html /tmp/wb.bak.html`。
2. **片段替换法**：把要改的片段写进 `/tmp/patch.txt`，用 python `str.replace(old, new)` 并 `assert s.count(old) == 1`，禁止全局盲替。
3. **改完必跑**：
   ```bash
   python3 $SKILL/scripts/extract_api.py Enclavis工作台.html --out $SKILL/references --diff $SKILL/references/api_surface.json
   python3 $SKILL/scripts/audit_workbench.py Enclavis工作台.html          # 期望 30 次 · 错误 0 · 提示 60
   python3 $SKILL/scripts/run_enclavis.py Enclavis工作台.html 圣诞树.encl   # 期望 125 步
   ```
4. **版本号只有一个来源**：改功能就同步顶栏徽标（`.ver`，当前 `v2.4.4`）与 About 弹窗副标题，别留旧号（v2.2.0 / v1.1.0 都曾残留过）。
5. 截图验证要注入 `*{transition:none!important;animation:none!important}`，否则抓到过渡中间态。
6. **跨端回归必须跑**：`node Enclavis_For_AI/scripts/xcheck.js "Enclavis工作台.html"` → 31/31 全绿；要加覆盖就往 `Enclavis_For_AI/scripts/xcases/` 放 `.encl`（每组一个自检点，故意回滚对应修复必须变红）。
7. **别碰这五处语义**（v2.4.4 定的，回退即三端编不过或静默错值）：`st()` 里 `str` 比较走 `acmp`；Java/C# `mod` 用 `x % y`；C++ 的 `num_(const char*)` 重载；`hoistOf()` 白名单含 `array`；`curLocals` 只收 `Claim` 条目（放宽会让 X27 回归）。
