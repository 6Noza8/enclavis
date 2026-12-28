# Enclavis 自动补全与自动纠正排错报告（v1.4.2）

审计对象：`Enclavis编译器.html`（单文件解释器 + 编辑器 + 6 个内置库）
审计版本：v1.4.1 → v1.4.2
审计时间：2026-12-10
方法：代码走查 → Chromium 无头浏览器真实键盘/鼠标事件 → 候选菜单内容与光标区间断言 → 原生撤销栈验证 → 18 个内置示例 Node 回归。

## 一、结论

- 本轮聚焦自动补全（AC）与自动纠正，共确认并修复 **15 个真实缺陷**：P1 1 个、P2 10 个、P3 4 个。
- 最严重的问题不是“候选不准”，而是 **采纳补全后补全系统会永久失效**，以及 **菜单停住后按 Tab 可能把文本改到错误位置**；两处都已修复并复测。
- 自动纠正现在覆盖句首关键字、`<类型>`、`#库名`、`Ifclash` 的 `Replace/Remain`，同时明确保护用户已声明的变量/函数/参数/常量/导入名，不再把 `Rang` 改成内置 `Rand`。
- 核心解释器逻辑未改动；18 个内置示例在 Node 侧全部通过（18/18），本轮改动只涉及编辑器交互层。
- 版本串三处（顶栏、关于弹层、页脚 crumb）已统一为 **v1.4.2**。

## 二、修复清单

| 编号 | 级别 | 现象 | 根因 | 修复与验证 |
|---|---|---|---|---|
| 1 | P1 | 输入 `Pri` 按 Tab 采纳 `Print` 后，再输入 `P`，补全菜单不再出现 | `acceptAC` 设置 `acSuppress=true` 后，同步派发 `input` 事件再没有复位，输入监听永久短路 | 改为 `try{ dispatch } finally{ acSuppress=false; }`；实测采纳后输入 `P`，菜单 `display:block` |
| 2 | P2 | 空行按 `Ctrl+Space` 没有任何候选 | `buildACItems` 的“无前缀直接返回空”守卫没有接收 `force` 参数 | 改为 `buildACItems(ctx, force)`，守卫加 `&& !force`；实测空行菜单 `block`，首项为 `Buildenvironment` |
| 3 | P2 | 输入 `If 1 <` 弹出 `int/real/bool…` 全部类型 | `acContext` 只要看到 `<` 就判定为类型位 | 新增 `typePrefixAt()` + `parenDepthAfter()`，只认 `Type/Returntype` 后、`Cut` 后、未闭合 `Structure (` 内；实测 `If 1 <` 与 `If a <` 均无菜单 |
| 4 | P2 | `Ifclash Re` 只提示 `rest()`，没有 `Replace` / `Remain` | `AC_CTX` 没有这两项，且 `AC_STMT` 只在句首生效 | `AC_CTX` 加入 `Replace`、`Remain`；实测候选为 `Replace（覆盖）、Remain（保留）、rest()` |
| 5 | P2 | 声明 `Claim Rang` 后，行首输入 `Rang` 按空格被改成内置 `Rand` | `autoCorrectWord` 只查内置字典，从不检查已声明符号 | 纠错前 `scanSymbols()`，同名或仅差 1 个编辑距离的已声明名字直接跳过；实测 `Rang`、`Rnag` 均保持原样 |
| 6 | P2 | `Type <itn`、`Load #Engraphcs`、`Ifclash Repalce` 按空格都不纠正 | 纠错字典只有“句首关键字 / 句中上下文”两档，没有类型、库名、Ifclash 值 | 按前置上下文选字典：类型位用 `AC_TYPE_NAMES`，`Load #` 后用 `AC_LIB_NAMES`，其余用 `AC_CTX`；三项实测分别改为 `int`、`Engraphics`、`Replace` |
| 7 | P2 | 采纳补全后按 `Ctrl+Z` 无法撤销，整段输入被吞 | `acceptAC` 直接 `editor.value=…` 覆盖，破坏浏览器原生撤销栈 | 改用 `execCommand('insertText')` 替换，失败才回退直接赋值；实测采纳 `Print ` 后 `undo` 回到 `Pri` |
| 8 | P2 | 菜单还开着时把光标移到别处再按 Tab，候选会替换到错误区间，可能删掉无关文本 | `acceptAC` 只记了旧的 `acStart`，没有校验当前光标区间是否仍匹配旧前缀 | 新增 `acPrefix` 与区间校验；光标移走、点击编辑器、方向键/Home/End 都会 `closeAC()`；实测旧区间不再被改写 |
| 9 | P3 | 关闭「⇥ 补全」后，已打开的候选菜单仍浮在编辑器上 | 开关只改了 `acOn`，没有收起菜单 | 关闭时调用 `closeAC()`；实测按钮点击后菜单 `none` |
| 10 | P2 | 菜单开着时按 `Shift+Tab` / `Shift+Enter` 会误采纳候选 | 采纳条件只排除了 Ctrl/Meta，没有排除 Shift | 采纳条件加 `!e.shiftKey`；Shift+Tab / Shift+Enter 只收起菜单，不替换文本 |
| 11 | P3 | 某些浏览器里 `execCommand` 失败、走直接赋值兜底时，纠错后“未保存修改”与自动保存不更新 | 兜底路径没有派发 `input` 事件 | 纠错统一在 `acSuppress` 保护下补发 `input`；实测纠错后 `fileTag` 变为「未保存修改」 |
| 12 | P2 | 自动补全的符号表漏掉函数参数、`Const`、`Import`、`For` 循环变量 | `scanSymbols` 只扫了 `Claim` 变量、`Buildenvironment`、`Start` | 扩展扫描：同名参数、`Structure` 函数参数、`Const`、`Import`、`For`；实测函数参数 `pa` 出现在候选里 |
| 13 | P2 | 数组 `Structure (fa <real>)` 的字段名被当成变量塞进候选，提示“参数”但实际不能当变量用 | `Structure` 扫描没有区分函数参数块与数组字段块 | 用 `Claim` 缩进 + `Type <func>` 跟踪当前块，只在函数块收集 `Structure` 参数；实测数组字段 `fa` 不再出现 |
| 14 | P3 | `If a <itn` 这种比较表达式里的拼写也会被类型字典纠正成 `int` | 自动纠正只要看到前置 `<` 就用类型字典，没有复用 AC 的类型位判定 | 类型纠正改用 `typePrefixAt(pre)`；实测 `If a <itn` 保持原样，`Type <itn` 仍纠正为 `int` |
| 15 | P3 | `#enfile` / `Type <INT` 只差大小写时不纠正，库名和类型名仍可能写错 | 候选筛选只接受编辑距离 `d>0`，大小写差异被 `lev` 算成 0 | 类型位与库名位允许 `d===0` 的“仅大小写不同”候选；实测 `#enfile → #Enfile`、`<INT → <int` |

## 三、重点问题说明

### 1. 采纳一次补全，补全就“死”了

这是本轮最影响使用的问题。`acceptAC` 为了不让采纳动作再次触发补全，临时把 `acSuppress` 设为 `true`，然后派发 `input` 让高亮、保存状态同步；但 `input` 监听里只有 `if(acOn && !acSuppress)` 才会打开候选，而 `acSuppress` 之后没有再复位。于是第一次采纳是最后一次补全。

修复后，采纳仍会同步高亮和保存状态，但 `finally` 保证开关复位。复测路径：`Pri` → Tab → `Print ` → 再输入 `P` → 菜单重新出现，候选为 `pow/perm/pi…`。

### 2. 菜单停住后的“错误区间替换”

补全菜单的替换区间由 `acStart` 和当前光标决定。旧实现中，鼠标点击编辑器、按左右方向键、Home/End 都不会收起菜单；此时按 Tab，`acceptAC` 仍用旧 `acStart` 到新光标位置做替换，可能把两段无关代码之间的内容整段删掉。

修复分两层：

- 交互层：点击编辑器、左右方向键、Home/End、PageUp/PageDown、Ctrl/Meta 组合键都会收起菜单；
- 数据层：`acceptAC` 保存 `acPrefix`，替换前校验 `editor.value.slice(acStart,pos) === acPrefix`，不匹配就直接放弃。

### 3. 自动纠正的边界

自动纠正现在不是“见词就纠”，而是按语法位置选字典：

- 句首：语句/结构关键字；
- `<` 后且确实处于类型位：类型名；
- `Load #` 后：库名；
- `Ifclash` 后：`Replace` / `Remain`；
- 其他句中位置：`Is / To / Til / By / From / Called / And / Or / Not / True / False / nxtl`。

同时，`scanSymbols` 收集到的名字（变量、函数、函数参数、常量、导入名、循环变量、环境名）会直接跳过；与这些名字只差一个编辑距离的词也跳过，避免把 `Rnag` 这类自定义函数名改成 `Rand`。这是“宁可保留原文，也不擅自改用户命名”的取舍。

## 四、回归验证

| 场景 | 输入 / 操作 | 结果 |
|---|---|---|
| 采纳后继续补全 | `Pri` → Tab → 输入 `P` | 菜单 `block`，候选含 `pow()` 等 |
| 空行手动呼出 | `Start[Main]\n\t` → `Ctrl+Space` | 菜单 `block`，首项 `Buildenvironment` |
| 比较符不误弹类型 | `If 1 <`、`If a <` | 菜单 `none` |
| 类型位正常弹类型 | `Type <i`、`Cut<i`、`Returntype <r`、`Structure (x <i` | 菜单 `block`，分别为 `int`、`int`、`real`、`int` |
| Ifclash 候选 | `Ifclash Re` | 首两项 `Replace`、`Remain` |
| 自定义名保护 | 声明 `Claim Rang` 后用 `Rang` / `Rnag` | 原文不变，无纠正提示 |
| 关键字纠正 | `Pritn` + 空格 | `Print`，提示「已纠正…」 |
| 类型纠正 | `Type <itn` + 空格 | `Type <int` |
| 库名纠正 | `Load #Engraphcs` + 空格 | `Load #Engraphics` |
| 仅大小写纠正 | `Load #enfile`、`Type <INT` | `#Enfile`、`<int` |
| Ifclash 值纠正 | `Ifclash Repalce` + 空格 | `Ifclash Replace` |
| 比较表达式不纠正 | `If a <itn` + 空格 | 保持 `itn` |
| 采纳可撤销 | 采纳 `Print ` 后 `execCommand('undo')` | 回到 `Pri` |
| 旧区间失效 | 菜单开着，光标移到 0，按 Tab | 文本保持 `Pri`，菜单关闭 |
| 方向键收起 | 菜单开着按 `ArrowLeft` | 菜单 `none` |
| 关闭补全按钮 | 菜单开着点「⇥ 补全」 | 菜单 `none` |
| Shift+Tab | 菜单开着按 `Shift+Tab` | 不采纳候选，菜单关闭 |
| 函数参数候选 | 函数块 `Structure (pa <int>)` 后输入 `pa` | 候选含 `pa`（参数） |
| 数组字段不冒充变量 | 数组块 `Structure (fa <real>)` 后输入 `fa` | 不出现 `fa` 变量候选 |
| 18 个内置示例 | Node `Enclavis.interpret()` | 18/18 通过 |

## 五、保留的设计取舍

- 自动纠正只覆盖关键字、类型名、库名和 `Ifclash` 值，**不纠正用户自定义的变量/函数/参数名**；如果名字与内置词只差一个字符，也会被保护。
- `Is / To / By` 等 2 字母关键词不参与自动纠正，避免误伤短变量名。
- 自动补全不检查语义：不判断变量是否已声明、参数个数是否匹配；候选只是输入辅助。
- `Shift+Tab` 目前仍不会反向缩进，只是不再误采纳补全候选。

## 六、改动文件

- `Enclavis编译器.html`：v1.4.2，自动补全与自动纠正共 15 项修复，帮助文案同步。
- 本报告：`Enclavis自动补全与纠错排错报告-v1.4.2.md`。
