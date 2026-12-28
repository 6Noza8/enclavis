# Enclavis v1.4.1 自检错误报告

审计对象：`Enclavis编译器.html`（单文件解释器 + 编辑器 + 6 个内置库）
审计版本：v1.4.0 → v1.4.1
审计时间：2026-12-09
方法：代码走查 → Node 侧 `Enclavis.interpret()` 边界用例 → Chromium 无头浏览器真实交互（输入、快捷键、菜单、报错跳转、三档窗口宽度）→ 修复后全量回归。

## 一、结论

- 本轮共确认并修复 **21 个真实缺陷**：P1（崩溃/内部错误/静默错行为）3 个，P2（错误提示误导、交互失效）10 个，P3（排版、状态同步与文案）8 个。
- P0 级问题：**0 个**。所有会打断正常使用的崩溃和内部错误已清除。
- 18 个内置示例回归：**14 个纯 Node 可运行示例全部通过**；4 个示例的失败均为运行环境限制（`Ask` 弹窗、实时帧循环、浏览器字体、`Enter` 输入），与 v1.4.0 的预期一致。
- 版本串已统一为 **v1.4.1**（顶栏徽标、关于弹层、页脚 crumb 三处）。

## 二、修复清单

| 编号 | 级别 | 现象 | 根因 | 修复与验证 |
|---|---|---|---|---|
| 1 | P1 | 顶层写 `Return` 报 `内部错误：[object Object]` | `ReturnSignal` 冒到 `interpret` 外层，未被转成 `LangError` | 在 `interpret` 捕获 `ReturnSignal`，报「语义错误：Return 只能放在函数里（Claim + Type <func> 的块内）」；浏览器实测行号 3、错误条可点跳转 |
| 2 | P1 | 对同一路径 `Copy` + `Ifclash Replace` 崩溃：`Cannot read properties of null (reading 'kind')` | 先 `removeKey(dstKey)` 把源文件删了，再 `find(src.key)` 得到 `null` | 同路径 `Move/Copy` 一律 no-op，不再触发 Replace；实测输出 `[a.txt]` |
| 3 | P1 | 变量 `Claim` 块里混写赋值/`Print` 时语句被静默丢弃，程序照常结束、结果全错 | 非 `func` 的 `Claim` 只取 `Type/Structure`，其余语句存进 `body` 却从不执行 | 解析阶段拦截：只有 `<func>` / `<closedshape>` 的 Claim 块可写语句；其余类型报「Claim 块里只写 Type / Structure……」；示例 07/08/13 的 closedshape 录制不受影响 |
| 4 | P2 | `Delete [nope.txt] From [C://test]` 报「文件夹 “C:” 不存在」 | 删除前查的是父目录，不是目标文件 | 逐个目标检查存在性，报「要删除的 “C:/test/nope.txt” 不存在……」；实测行号 4 |
| 5 | P2 | `a[0.5]` 报「下标越界（有效范围 0..1）」 | 先做范围检查，后做整数检查 | 先判 `Number.isInteger`，报「类型错误：数组下标必须是整数，现在是 0.5」 |
| 6 | P2 | `Start` 块里裸写 `Else` / `Until`，报「Start 缺少配对的 End」 | `expectEnd` 先判缩进，后判孤立分支 | 把 Else/Until 专项判断提前，报「Else 没有配对的 If」「Until 没有配对的 Repeat」，行号指向该行 |
| 7 | P2 | `Openfile [none.txt] From [C://test]` 找不到文件却静默创建，和手册「找不到报错」矛盾 | `hits.length===0` 且无通配符时直接 `fs.set` 建空文件 | 改为报「From [C://test] 里找不到 “none.txt”（没有就先用 CreateFile 建，或去掉 From 直接打开创建）」；不带 From 的创建语义保留 |
| 8 | P2 | `Openfile [a.txt]` 配 `Endfile [b.txt]` 不报错，块结束名形同虚设 | 解析时存了 `closePath`，但从未比较 | 解析阶段校验同名，报「Endfile [b.txt] 与 Openfile [a.txt] 不一致」 |
| 9 | P2 | 编辑器写到第 30 行时，补全菜单出现在代码框底部之外，完全看不见 | `acPlace` 只按窗口高度翻转，没按 `.codebox{overflow:hidden}` 边界钳制 | 翻转后再用 `Math.max(6, Math.min(y, box.height-mh-6))` 钳制；实测菜单 bottom=705、代码框 bottom=713 |
| 10 | P2 | 手机上错误行高亮、跳行滚动、补全菜单逐行向下偏移 | `gotoLine` / `#errHl` / `acPlace` 硬编码行高 22，手机 CSS 是 `--lh:20px` | 抽出 `lineH()` 读 `getComputedStyle(editor).lineHeight`；手机实测 `lh=20`，第 25 行错误高亮 top=492，与公式 `12+24×20` 完全一致 |
| 11 | P2 | 载入示例后，旧的补全菜单还浮在新代码上，候选词指向旧位置 | `loadSampleCode` 没有关闭补全 | 载入示例、导入文件、格式化、运行前统一 `closeAC()`；实测 `acMenu` 从 `block` 变 `none` |
| 12 | P2 | 补全菜单开着时按 `Ctrl+Enter`，采纳候选词而不是运行 | keydown 里 `Enter` 分支先于 `Ctrl+Enter` 分支，且未排除修饰键 | 采纳条件改为 `Enter/Tab && !ctrlKey && !metaKey`；实测菜单关闭、程序真实执行并报第 3 行错误 |
| 13 | P2 | 程序运行中导入 `.encl`，旧运行没有停止，输出继续追加 | 导入回调只把 `run=null`，没有 `abortRun()` | 导入前先 `if(run) abortRun()` |
| 14 | P2 | 示例菜单里的长路径提示（`Forward/Right/GoTo/...`）被横向裁掉 | `button.item` 的 flex 子项 `min-width:auto`，长英文串不换行 | 给 `.it-name/.it-hint` 加 `min-width:0; overflow-wrap:anywhere`；实测 `scrollWidth 366 → 288`，与容器同宽 |
| 15 | P3 | 滚到代码底部后载入示例，示例仍停在底部，看不到开头 | 替换 `editor.value` 后没有重置滚动与光标 | 载入示例/导入后 `scrollTop=0; setSelectionRange(0,0)`；实测 345 → 0 |
| 16 | P3 | 补全菜单开着时点「示例」，两个浮层叠在一起 | 按钮 `stopPropagation()` 阻止了全局关闭补全 | 按钮入口先 `closeAC()`；实测补全 `block → none`，示例菜单正常打开 |
| 17 | P3 | 帮助面板的 `<pre>` 里裸写 `<int>` / `<real>` / `<closedshape>` 被当未知标签吞掉，显示成「Type」后空白 | `<pre>` 内容未转义 | 5 个 `<pre>` 统一转义，保留已有实体；扫描帮助区 `<code>` 裸标签数为 0 |
| 18 | P3 | 手机上「预设输入」文本域把右栏撑到 484px，导致页签/帮助横向溢出 | flex 子项默认 `min-width:auto` | `.console-bar textarea{width:100%;box-sizing:border-box}` + 父级 `min-width:0`；实测页签与帮助不再横向溢出 |
| 19 | P3 | 手机上帮助目录 chips 占三行，188px 的帮助视口被吃掉一大半 | chips 允许换行 | ≤640px 改为单行横向滚动；实测 chips 高度 25px，帮助正文可视区增加约 45px |
| 20 | P3 | 修完上述问题后版本仍显示 v1.4.0 | 版本串三处未同步 | 顶栏、关于、crumb 统一为 v1.4.1 |
| 21 | P3 | 错误条前缀混用「语义：」「类型：」「参数：」，与「语法错误：」「运行错误：」不统一 | 直接把 `LangError.kind` 当前缀，未补「错误」二字 | `reportError` 统一补后缀；实测「语义错误：变量 “x” 在此时还没有声明」 |

## 三、重点问题说明

### 1. 顶层 `Return` 的「内部错误」

这不是普通的文案问题：`interpret()` 把 `ReturnSignal` 当未知异常，直接 `String(e)`，于是用户看到 `[object Object]`，且没有行号。修复分两层：

- 核心 `interpret` catch 增加 `ReturnSignal` 分支，带 `sig.line` 转成 `LangError`；
- 浏览器 `pump` catch 的旧文案「Return 只能写在函数体内」统一成同一句语义错误，且 kind 从「运行错误」改为「语义错误」。

### 2. `Claim` 块静默吞语句

这是本轮最危险的静默错误。变量声明块里写：

```enclavis
Claim a
    a Is 1
    Print "x"
```

旧版不报错、不输出、也不赋值，整段直接消失。现在解析阶段直接报语法错误，并指向第一条多余语句；`<func>` 的函数体、`<closedshape>` 的录制体仍然允许写语句。

### 3. 手机端 22/20 行高错位

三个位置各自写死 `22`，而 ≤640px 的 CSS 把 `--lh` 改成 `20px`。表现是：错误行越高越偏、点「跳到该行」停不到目标行、补全菜单越往下越飘。抽出 `lineH()` 后统一读计算样式，桌面仍是 22，手机自动 20；实测第 25 行误差为 0。

### 4. `Ctrl+Enter` 被补全抢走

补全打开时，`Enter` 分支先 `preventDefault()` 并采纳候选，导致「运行」快捷键失效。修复后只有不带 Ctrl/Meta 的 Enter/Tab 才采纳；`Ctrl+Enter` 继续走运行分支。

## 四、回归验证

### 4.1 核心解释器（Node）

18 个内置示例逐个 `interpret`：

- 通过 14 个：01–09、11、12、14、15、17。
- 预期失败 4 个：
  - 10：`Ask` 需要浏览器弹窗；
  - 13：钢琴实时循环，Node 无帧循环；
  - 16：Node 没有 `FontFace`，读不到内置 `dejavu-serif.ttf`；
  - 18：`Enter` 需要预置输入。

补充：18 号示例用 `一班 / 88 / 74 / -1 / N` 预置输入在 Node 跑通，输出平均分 81.00、及格率 100.0%、`report.txt` 读回 `class=一班`。

### 4.2 文件系统

| 用例 | 结果 |
|---|---|
| `Copy [a.txt] To [同目录]` + `Ifclash Replace` | 不再崩溃，no-op，目录仍为 `[a.txt]` |
| `Move` 同路径 | 同上 |
| `Delete [nope.txt] From [C://test]` | 精确报目标不存在，行号 4 |
| `Openfile ... From` 目标不存在 | 报「找不到」，不再静默创建 |
| `Endfile` 名不一致 | 语法错误，指向 Endfile 行 |
| 文件夹跨盘 `Move` / `Copy` / `Rename` | 子文件跟随，`List` 正常 |
| `C:` / `D:` 盘根 `Delete/Move/Copy` | 均被「是盘根」拦截 |

### 4.3 浏览器交互

| 用例 | 结果 |
|---|---|
| 顶层 `Return` | 状态「出错（行 3）」；错误条四段完整，可点击跳转 |
| 补全菜单在第 30 行 | 菜单 666–705，代码框底 713，未越界 |
| 手机第 25 行错误高亮 | `lh=20`，top=492 = `12+24×20` |
| 补全开着按 `Ctrl+Enter` | 菜单关闭，代码未被替换，状态「出错（行 3）」 |
| 载入示例 | 补全关闭、滚动归零、光标归零 |
| 示例菜单长提示 | `scrollWidth=288`，与 `clientWidth` 一致，不再横向裁切 |
| 手机 500×900 | 页面无横向滚动；示例菜单 300px 宽在视口内；帮助 chips 单行 25px |
| 平板 1024×768 | 双栏保留，顶栏动作行可横向滚动，无溢出 |
| 深浅主题 | 关键字/字符串/注释/变量颜色分档正确；白底对比度正常 |

## 五、确认不是缺陷的行为

以下现象在检查中出现过，但属于设计取舍或文档已说明，本轮只补文档、不改代码：

1. `Claim a` 不写 `Type` → 动态 `<any>`，初始 `<nil>`，可跨类型重赋值；已在帮助与总览写明「不推荐」。
2. `Openfile [a.txt]` 不带 `From` 时，文件不存在会创建空文件；这是示例 18 依赖的行为。带 `From` 才是纯查找。
3. `Copy/Move` 到同一路径是静默 no-op，不执行 `Ifclash` 块。
4. `Rename` 的 `To` 只接受裸名字，跨目录搬文件要用 `Move`。
5. `Exit` 只跳出最内层循环，与 `Break` 同义；没有 `Break 2`。
6. `Round(-2.5) = -2`，来自 `Math.round` 的半值向 +∞；文档按「四舍五入」描述时需注意负数。
7. `Size(文件夹)` 返回直接子项数，不是字节数。
8. 错误同时写入输出面板和底部错误条，是刻意保留的「日志 + 详情」双通道。

## 六、未修但已记录的遗留项

1. **手机帮助视口偏小**：500×900 下顶栏 113px、编辑器占 46vh，帮助面板实际可视高度约 188px。功能可用，但阅读手册需要频繁滚动；后续可考虑帮助页签全屏化，或手机端把编辑器降到 42vh。
2. **`Shift+Tab` 没有反向缩进**：当前 Tab 只负责加缩进；这是编辑器功能缺口，不是错误。
3. **Tab/Enter 的直接赋值可能不在原生撤销栈里**：自动补全采纳走 `execCommand('insertText')`，可 Ctrl+Z；Tab 与回车自动缩进仍是直接改 `value`。后续可统一走 `insertText`。
4. **动态 `<any>` 的产品口径**：目前保留「可跨类型」，只补文档；若后续决定收紧为语法错误，需要同步改示例与手册。

## 七、改动文件

- `Enclavis编译器.html`：v1.4.1，21 项修复。
- `Enclavis功能总览.md`：版本号、Claim 块规则、动态 any、Openfile/Endfile 语义同步。
- 本报告：`Enclavis错误报告-v1.4.1.md`。
