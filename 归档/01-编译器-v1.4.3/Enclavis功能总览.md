# Enclavis 功能总览

> 单文件 HTML 编译器：打开即用，纯前端，无外部依赖。

## 0. 语言模型

- **缩进即语法**：一个块 = 父语句下一行缩进的内容，统一按 Tab（4 空格也认）。
- **环境化**：`Buildenvironment[X]` 划分命名空间，`Start[X]` 是环境体，`Import` 显式跨环境取函数，没有隐式全局污染。
- **声明式**：`Claim` + `Type/Structure/Returntype`，参数形状由 `Structure` 唯一决定。
- **值语义的数组**、`Is` 赋值、`=` 相等、`Til` 不含上界 —— 这些是刻意的取舍。

## 1. 环境

| 语法 | 作用 |
|---|---|
| `Buildenvironment[Main]` | 建立环境（语句，不跟缩进，不需要 `End`） |
| `Start[Main]` … `End[Main]` | 环境体；首个**不带** `If Called` 的 Start 是程序入口 |
| `Start[Tools] If Called` … `End[Tools]` | 惰性装配：只在被 `Import` 时执行一次 |
| `Import f From [Tools]` | 把 `Tools` 里的函数 `f` 拿来用；带 `()` 的旧写法也认 |
| `Load #Engraphics To [Main]` | 把**内置库**装进指定环境（见第 14 节） |

`Import` 前调 `f` 会报“它在环境 [Tools] 里，需要先 Import f From [Tools]”。

## 2. 声明

```
Claim n, m
	Type <int>

Claim cube
	Type <func>
	Structure (h <real>, d <real>, b <real>)
	Returntype <real>
	Return h * d * b

Const Pi Is 3.14159
```

- `Claim a, b`：多名字共享一行类型；**数组例外**，各自独立实例。
- **Claim 块只放声明行**：`Type` / `Structure` / `Returntype`。赋值、`Print` 等语句要写在块外（和 `Claim` 同缩进）；`<func>` 与 `<closedshape>` 例外，块内就是函数体 / 形状录制体。块内混写别的语句会报语法错误。
- `Type <array>` + `Structure` 定义数组形状；`Type` 也可与 `Claim` 同行。
- 不写 `Type` 的变量是动态 `<any>`：初始 `<nil>`，之后可换成别的类型（`Def` 跟着变）。能用静态类型就写静态类型，不推荐依赖动态。
- `Structure` 是参数/格子的唯一来源；`Claim f(a,b)` 这种括号元数写法被兼容但已不建议。
- 形参允许遮蔽同名全局（所以 `Return h*d*b` 不会绑到全局）。
- `Const` 一次赋值，之后写它会报“Const 常量，不能再赋值”。

## 3. 类型

`<int>` `<real>` `<bool>` `<str>` `<char>` `<array>` `<func>`

- `<real>` 接受 `<int>`；`<int>` 只接受整数值（`3.0` 通过，`3.75` 报错）。
- 未赋值的变量按类型取零值：`0` / `0` / `FALSE` / `""` / `[]`。
- `TRUE` / `FALSE` 是字面量；字符用 `'c'`；字符串用 `"…"`。

## 4. 数组（下标全 0 起）

```
Claim p
	Type <array>
	Structure (x <real>, y <real>)      // 具名
Claim q
	Type <array>
	Structure (<real>, <real>)          // 匿名
Claim g Type <array>
	Structure (<real>:0;10, <real>:0;10) // 二维网格，0..10
a Is [10, 20, 30]                        // 字面量
p[0] Is 3 ; p["y"] Is 4 ; g[3][7] Is 1.5
```

- 具名/匿名：`0 .. N-1`，可按名取 `p["x"]`；维度写法可指定非 0 下界（`<int>:1;3`）。
- 值语义：`Is`、传参、`Return`、`Const`、整行赋值都深拷贝；`p = q` 逐格深比较。
- 定长：长度在声明或首次赋值时确定，不追加。
- `Enter p` 可整行读入（逗号/空格分隔）；多维数组逐格填。
- `Len` 取该层格数；打印超 10 项截断成 `…共 N 项`。

## 5. 控制流

```
If cond
	…
Else
	…
While cond
	…
Repeat
	…
Until cond             // 先跑一遍，再看条件
Repeat
	…
Forever                // 无限循环，靠 Break 收尾
For i Is 1 To 5 By 1     // To 含上界
For i Is 5 Til 1 By -1   // Til 不含上界
```

- `Else If` 不提供，嵌套写两层 `If`。
- `For` 的 `By` 省缺为 1，可为负。
- `Break` 跳出**最内层**循环；`Continue` 结束本轮、直接进入下一轮（`For` 里仍会自增，`Repeat` 里仍会判条件）；`Exit` 是 `Break` 的同义词。三者都单独一行、不带括号，只能出现在 `For` / `While` / `Repeat` 内部，写在循环外报语义错误。
- `Repeat … Forever` 是无限循环：没有 `Until`，每轮都从头执行，必须靠 `Break` / `Exit` 或 `Return` 结束；要按条件退出就先 `If cond` 再 `Break`。
- 循环保护：同一层循环超过 500 万轮、或整次运行超过 120 万步，会报“疑似死循环”。
- 示例：`循环控制示例.encl`（For+Continue 打奇数、Forever+Break、嵌套只跳最内层、While+Continue、画布上的 Forever 循环）。

## 6. 运算

- 算术 `+ - * / ^`；比较 `< > = <= >= <>`；逻辑 `and or not`；字符串拼接 `&`。
- 优先级由高到低：`^` → 一元 `-` → `* /` → `+ -` → `&` → 比较 → `not` → `and` → `or`。
- `Is` 只赋值，`=` 只做相等比较，两者不混用。

## 7. 内置函数

| 函数 | 说明 |
|---|---|
| `Round/Roundup/Rounddown(x,n)` | 四舍五入/向上/向下，保留 n 位（0..12） |
| `Div(a,b)` | 截断整除 |
| `Mod(a,b)` | 取余 |
| `Rand(a,b,c)` | `[a,b]` 内、c 位小数的随机数 |
| `Cut<T>(src,start,len)` | 从 1 起截取，`<str>`/`<int>` 等均可 |
| `Len(x)` | 字符串/字符/数组长度 |
| `Def(x)` | 返回类型名字符串，如 `"<int>"` |
| `Num(x)` | `"16"` → 16；数字原样返回，非数字报运行错误 |
| `Str(x)` | 反方向转字符串，`Str(3.5)` → `"3.5"`（`&` 拼接本来就会自动转换） |

## 8. 输入输出

- `Print a, b, c, nxtl` — **不自动换行**，要换行就加 `nxtl`。
- `Enter a, b` — 逐条询问：执行到这一行挂起，界面弹出输入条，敲一行回车才继续；`<str>` 读整行。
- 也可在「预设输入」里按行预填（一个变量一行），取完自动转回交互。
- 单步模式下遇到 `Enter` 同样停住，等你输入完再走下一步。

## 9. 虚拟文件

```
Openfile [notes.txt]
	Write "hi" & " there" To [notes.txt]
	Read s From [notes.txt]
Endfile [notes.txt]
```

浏览器内虚拟文件系统，不碰真实磁盘；运行结束在「虚拟文件」页可查看目录树和全部内容。v1.2.0 起有两层结构：固定虚拟盘 `C:` / `D:`，可从目录建文件、移动、复制、改名（见第 19 节 `#Enfile`）；不写盘符的老写法等价于 C 盘根目录。

## 10. 注释与格式

- `//` 行注释（字符串/字符内部的 `//` 不会被误剥）。
- `格式化` 只把缩进层级归一成 Tab，**不改动块结构**（关键字启发式重排会改语义，所以不做）。

## 11. 错误模型

| 类别 | 例子 |
|---|---|
| 语法 | `未知类型 “foo”`、`多维写法不能和具名字段混用`、`缺少配对的 Until` |
| 语义 | `变量 “x” 在此时还没有声明`、`数组中没有名为 “z” 的成员`、`需要先 Import f From [Tools]` |
| 类型 | `“数组元素” 需要 <real>，但得到 str（abc）` |
| 运行 | `除数不能为 0`、`数组下标 2 越界（有效范围 0..1）`、`执行步数超过上限（疑似死循环）` |
| 输入 | `输入 “abc” 无法读成 <int>（一个变量只读一行）`、`“p” 需要 2 个值…实际给了 1 个` |

每条都带行号，编辑器里对应行标红。错误条（编辑器下方红条）现在会多给两样东西：**出错行的源码片段**与**函数调用链**（如 `调用：add（第 15 行）`，外层函数在前），并且**点一下错误条就跳到出错行**并选中该行。输出面板同时保留 `[类型] 第 N 行：消息` 的纯文本副本。

## 12. 编辑器与界面

- 顶栏按用途分三组：**运行**（▶ 运行 / ▷ 单步 / ■ 停止）｜**文件与代码**（⌗ 格式化 / ▾ 示例 / ⭳ 导出 / ⭱ 导入）｜**视图工具**（◐ 白底 / ⇥ 补全 / ✓ 纠错 / Ⓣ 字体 / ✕ 清屏），组间有竖线分隔。
- 快捷键：运行 `Ctrl+Enter`、单步 `Ctrl+Shift+Enter`、导出 `Ctrl+S`、配色 `Ctrl+Shift+L`、呼出补全 `Ctrl+Space`、`Tab` 缩进 / 在补全菜单中采纳、回车自动缩进（块开头自动 +1）。
- 五个面板：输出、变量、虚拟文件、绘图、语法速查。
- 两套配色：顶栏「◐ 白底 / ◑ 黑底」切换深色 / 浅色主题，选择写入 `localStorage` 并在下次打开时恢复；画布始终白底。滚动条也跟随主题着色。
- 草稿自动存 `localStorage`；可导入（⭱ 导入）与导出。
- 运行中可随时停止；示例与导入会先停止当前运行。

### 12.1 文件名

左上角文件名是输入框，直接改即可（自动补 `.encl`）；非法字符（`\ / : * ? " < > |`）替换为 `_`，导入文件、载入示例、导出后都会同步回显。

### 12.2 导出

「⭳ 导出」打开导出弹层：

- 不勾「一同打包虚拟文件」→ 单个 `名字.encl.txt`（纯文本、UTF-8，可直接丢进任何编辑器）。
- 勾上 → `名字.encl.zip`，内含 `名字.encl.txt` 与本次运行时生成的全部虚拟文件（路径即虚拟文件名，含子目录）。
- 只有一个可勾选项且当前没有虚拟文件时，复选框禁用并显示 `（当前 0 个）`。

ZIP 用页面内自写实现（store 存储不压缩、UTF-8 文件名标记），不依赖任何第三方库；产物经 Python `zipfile` 校验，`testzip()` 无损坏、中文名正常。

### 12.3 配色与语法着色

深色为默认（石板底 + 薄荷绿主色），浅色为白底 + 深青主色，两套共用同一套 CSS 变量（`--c-*` 为九种语法色）。

语法着色按「位置」判断，而非按词表匹配：

- 语句关键字只在**句首**着蓝色；`Is / To / By / From / Called / Type / Structure / Returntype / nxtl …` 这类结构词单独判定，因此把它们用作变量名也不会误染。
- 变量名与关键字、内置函数重名（`Move`、`Text`、`str`、`count`）一律按普通标识符着色；`Move Is 3` 这种「以关键字命名的变量赋值」也已覆盖。
- 内置函数只有**后面跟 `(`** 才着色（括号内置紫色 `c-bt`，库函数/自定义函数蓝色 `c-fn`），`Cut<str>(…)` 同样识别。
- `<类型>` 按类型名单独着色（含 `closedshape`、`font`、`any`），`Type <int>` 里的 `Type` 仍是关键字。
- `[...]` 路径里的 `//` 不再被当作注释（配合 `C://test`）；字符串、字符里的 `//` 同理。
- 所有语法色不改变字重，保证高亮层与输入框逐字对齐。

### 12.4 自动补全

输入时在光标处弹出候选列表，↑/↓ 选择、`Tab` 或 `Enter` 采纳（`Ctrl+Z` 可撤销）、`Esc` 关闭；点击编辑器、移动光标、滚动、切换开关都会收起菜单；`Ctrl+Space` 可在任意位置呼出清单。三种上下文：

| 输入 | 候选 |
|---|---|
| `Load #En` | 六个内置库名（`#Engraphics`…`#Enfile`），带「库」标签 |
| `Type <c` | 十种类型（`<char>`、`<closedshape>`、`<any>`…） |
| 句首 `Pri` | 语句模板（如 `Print `、`For i Is 0 To 9 By 1`、`Ifclash Replace`） |
| 句中任意词 | 关键字、内置函数（带 `()`）、当前文件里声明过的变量/函数/参数/常量/导入名/循环变量/环境名 |

字符串与注释内部不弹补全；`Type/Returntype` 后、`Cut` 后、未闭合的 `Structure (` 内才进入类型候选，`If a <` 这类比较表达式不会误弹类型。顶栏「⇥ 补全」可开关，状态存 `localStorage`（`enclavis:ac`）。候选用等宽字体测量定位，越过代码框底部会自动上翻；采纳动作走 `insertText`，保留原生撤销栈。

### 12.5 自动纠正

在按**空格**或**回车**时，对刚输入的词做就近纠正：

- 只用 Damerau-Levenshtein 距离（相邻字母换位算 1 步，`Pritn → Print` 可直接纠正）。
- 按语法位置选字典：句首比对语句/结构关键字；类型位比对 `int/real/bool/str/char/array/func/closedshape/font/any`；`Load #` 后比对六个库名；`Ifclash` 后比对 `Replace/Remain`。
- 其他句中位置只比对 `Is / To / Til / By / From / Called / And / Or / Not / True / False / nxtl`。
- 长度 ≥ 3、编辑距离 ≤ 1（≥ 7 个字符允许 2）、首字母相同才替换；库名与类型名额外允许“只差大小写”的纠正；字符串、注释内不纠正。
- `Claim` 变量、函数名、函数参数、`Const`、`Import`、`For` 循环变量、环境名都在保护名单里；同名或只差一个编辑距离时跳过，避免把 `Rang` / `Rnag` 改成内置 `Rand`。
- 替换用 `insertText` 完成，**保留浏览器原生撤销栈**（`Ctrl+Z` 可回退），并在底部弹出提醒「已纠正 “Pritn” → “Print”」。
- 顶栏「✓ 纠错」可开关，状态存 `localStorage`（`enclavis:fix`）。

### 12.6 响应式布局

| 宽度 | 布局 |
|---|---|
| > 1024px | 左右分栏（编辑器 : 右栏 ≈ 1.05 : 0.95），顶栏单行 |
| ≤ 1024px | 左右分栏比例 1 : 0.9，按钮与内边距略缩 |
| ≤ 920px | 上下分栏（编辑器 46vh + 右栏余下），顶栏动作整行横向排布，隐藏品牌副标题 |
| ≤ 640px | 顶栏按钮换行成 2–3 行（不再隐藏按钮）、字号 12.8 / 行高 20、行号槽 32px、标签页更紧凑、帮助表格允许换行 |

「预设输入」文本区始终占满面板宽度（`width:100%` + `min-width:0`），手机上也不会撑破布局；各面板与编辑器滚动条按主题着色。

### 12.7 语法速查

右侧「语法速查」是重写的 12 节手册，顶部有锚点 chips 可直接跳转：

1. 起步（三行就能跑）｜2. 环境｜3. 声明与类型（九种类型表）｜4. 赋值与运算（含优先级）｜5. 控制流（If / For / While / Repeat，含 Break / Continue / Exit）｜6. 数组（字面量 / 具名 / 维度 / 深拷贝）｜7. 函数与递归｜8. 输入与输出｜9. 六个内置库（能力总表）｜10. 编辑器（补全、纠错、着色）｜11. 报错（四段结构与常见错误表）｜12. 快捷键。

代码块统一 `pre-wrap`，`<int>` 等尖括号按字面显示，手机上不横向溢出。

### 12.8 示例库（18 个）

「▾ 示例」下拉按分组列出，点一项即替换当前代码（运行中先停止）：

| 分组 | 示例 |
|---|---|
| 基础语法 | 01 起步：变量与输出｜02 类型与运算｜03 分支与循环｜04 函数与递归｜05 数组 |
| Engraphics 绘图 | 06 海龟：五角星与螺旋｜07 形状与变换｜08 文字与排版 |
| Engames 游戏 | 09 键鼠与帧｜10 画布控件｜11 接球小游戏 |
| Enmusic 音频 | 12 音阶、和弦与节拍｜13 钢琴 |
| Enmaths 数学 | 14 三角函数与曲线｜15 组合、阶乘与统计 |
| Enfonts 字体 | 16 字体与粗斜体（用内置 DejaVu Serif，无需外部 ttf） |
| Enfile 文件系统 | 17 虚拟文件系统（C:/D: 盘、Ifclash、通配、`{i}`） |
| 综合实战 | 18 全功能：成绩小工具（跨环境 Import、递归、数组、Enter、虚拟文件） |

示例代码全部内嵌在 HTML 里，断网可用；01–08、11、12、14–17 在载入后可直接运行，09 / 13 是实时循环（`Esc` 或跑满帧数结束），10 / 18 会弹窗或用「预设输入」交互。

### 12.9 关于

点左上角 **Enclavis** 或 `简介 ↗` 打开关于弹层，内容精简为四段：一句话定义、适合做的三件事、六个内置库一行速览、18 个示例与语法速查的入口提示；页脚为 `Enclavis v1.4.2 ｜ Made by Nøza using Doubao ｜ 单文件 · 无外部依赖 · 数据只留在本机浏览器`。两个弹层都可点遮罩或按 `Esc` 关闭。

## 14. 内置库 Engraphics（海龟绘图）

```
Buildenvironment[Main]
Start[Main]
	Load #Engraphics To [Main]
	Clear()
	SetColor("#e03131")
	SetWidth(3)
	For i Is 0 To 4 By 1
		Forward(140)
		Right(144)
End[Main]
```

- 画布 640×480，坐标原点左上，海龟初始在中心、朝向 +x；`Right` 顺时针、`Left` 逆时针，`Forward` 沿当前朝向前进。
- 函数：`Forward(d)` `Back(d)` `Left(a)` `Right(a)` `GoTo(x,y)` `PenUp()` `PenDown()` `SetColor("颜色")` `SetWidth(w)` `Dot(r)` `Circle(r)` `Text(s)` `TextAt(x,y,s)` `SetTextSize(n)` `SetTextAlign("left"/"center"/"right")` `TextSize()` `TextWidth(s)` `Home()` `Clear()` `CanvasW()` `CanvasH()` `Angle()`。
- 抬笔状态下移动不留线；`Clear()` 清空画面并把海龟复位。
- 运行结束后输出区旁边多一个「绘图」页，可以看到画面与海龟箭头；单步执行时画面也会逐步更新。
- 同一环境重复 `Load` 是幂等的；与用户自定义函数重名会报错；没 `Load` 就调用会提示“这是内置库 #Engraphics 的函数”。

### 14.1 `<closedshape>` 形状值

```
Claim star
	Type <closedshape>
	SetColor("#e03131")
	SetWidth(3)
	For i Is 0 To 4 By 1
		Forward(140)
		Right(144)

Fill(star)                    // 填充落笔
ChangeColor(star, "#868e96")  // 换色（原地改，也返回形状）
Move(star, 180, 0)            // 平移
Fill(star)                    // 再画一份
Draw(star)                    // 只描边
```

- 声明块在**录制模式**执行：画到临时画布，屏幕上不出现，外层海龟的位置/朝向/颜色/线宽全部不变。
- 端点自动相连成路径；抬笔 `PenUp` 会断开成新路径；`Circle(r)` 记为闭合圆。
- `Fill`/`Draw` 会在绘制瞬间**快照**形状，之后再 `Move`/`ChangeColor` 不会改到已经画出去的图形。
- 形状是值类型：`Is` 赋值、传参、`Return` 都深拷贝；`Fill` 的坐标是录制时的绝对坐标，所以配合 `Move` 摆位置。
- 可作为函数参数与返回值（`Returntype <closedshape>`），`Def(s)` 返回 `"<closedshape>"`。

#### 14.1.1 形状运算

| 写法 | 作用 |
|---|---|
| `Fill(s)` | 按 s 的颜色填充绘制（`Empty` 之后只描边） |
| `Draw(s)` | 只描轮廓 |
| `ChangeColor(s,"#色")` | 换色，原地改并返回形状（唯一拼写，旧的 `Changecolor` 已移除） |
| `ChangeWidth(s,w)` | 改线宽（最小 0.5） |
| `Move(s,dx,dy)` | 平移整组路径 |
| `Scale(s,k)` | 以形状包围盒中心为原点缩放 |
| `Rotate(s,deg)` | 以包围盒中心为原点旋转（顺时针为正） |
| `Union(a,b)` | 把 b 的路径并进 a（a 原地改变并返回）；填充用 nonzero 规则 |
| `Intersect(a,b)` | 返回 a、b 的重叠区域，取 a 的颜色 |
| `Hole a By b` / `Hole(a,b)` | 在 a 上挖出 b 的形状（白底覆盖） |
| `Empty(s)` | 取消填充标记，之后 `Fill` 只描边 |
| `Text("abc")` / `TextAt(x,y,"abc")` | 落字，颜色/字号/对齐沿用当前状态 |
| `SetTextSize(n)` / `SetTextAlign(...)` | 字号与对齐（`left` / `center` / `right`） |

- 文字：`Text("abc")` 在当前海龟位置落字，`TextAt(x,y,"abc")` 指定位置；颜色与字号沿用当前 `SetColor` / `SetTextSize`，对齐由 `SetTextAlign` 决定（`center` / `right` 以给定点为中心/右端）。`TextWidth` 按当前字号估算宽度，方便手工居中。
- 形状里的文字：录制块内的 `TextAt` 会作为 `text` 图层存进形状，`Fill` 时随形状一起画出；`Move` 平移锚点、`Scale` 连字号一起缩放、`Rotate` 只转锚点位置（文字保持正立）。
- 形状内部按图层顺序保存：`clip`（交集裁剪区）、`fill`（实心）、`hole`（挖空），`Fill`、`Scale`、`Rotate`、`Move` 对整个图层栈一起作用。
- `Union` / `Intersect` / `Hole` 都是**画布近似**：并集走 nonzero 填充，交集用 canvas `clip`，挖洞用白色覆盖。真正的多边形布尔运算不在当前实现里，重叠处不会做边线合并。
- `Hole` 语句两端都必须是 `<closedshape>`，否则报类型错误。
- 完整演示见 `Engraphics形状运算.encl`。

## 15. 内置库 Engames（游戏与交互）

```
Load #Engames To [Main]
While TRUE
	If Key("ArrowLeft")
		x Is x - 8
	Frames(1)
```

- 输入：`Key("a")` `Key("ArrowLeft")` 判断是否按住（大小写不敏感，键名用浏览器 `KeyboardEvent.key` 的名字），`KeyHit("a")` 只在按下那一帧为真、读一次即消费，`AnyKey()`、`LastKey()` 取最近按键。
- 鼠标：`MouseX()` `MouseY()`（换算到 640×480 画布坐标）、`MouseDown()`。
- 时间：`Now()` 返回距开始运行的毫秒数；`Frames(n)` 等到第 n 帧（约 16ms/帧）；`Sleep(ms)` 按毫秒等待。两者都会把控制权交回浏览器，界面照常刷新，所以循环不会被判死循环。
- 几何：`Hit(a,b)` 判断两个 `<closedshape>` 的包围盒是否相交，`Dist(x1,y1,x2,y2)`、`Clamp(x,lo,hi)`、`Lerp(a,b,t)`、`Sign(x)`、`RandInt(a,b)`。
- 计分板：`Scoreboard("得分: ", score)` 在画布左上角画带白底的计分条，值自动接在标签后面；每帧调用只更新内容，`Clear()` 擦不掉它。
- 关闭：`ScoreboardClear()` 只移除计分条（其他 `Hud` 保留）；`HudClear()` 把计分条和所有 `Hud` 一起清空。两者之后画布立即恢复干净。
- 额外文字：`Hud(x, y, "提示")` 在指定位置加一行说明（最多 8 条），`HudColor("颜色")` 改最后一条颜色，`HudClear()` 全部清掉。
- 键盘只在程序运行中、且焦点不在编辑器时采集；方向键与空格会被拦截，避免页面滚动。

### 15.1 画布控件：滑动条 / 旋钮 / 按钮

控件是**画在画布上的自绘 UI**，不依赖任何组件库，坐标与 `TextAt` 一样用 640×480 的画布坐标。先在循环外建一次，之后每帧保持状态，`Clear()` 不会擦掉它们，鼠标拖动会实时改值。

```
Slider("vol", 40, 320, 240, 0, 100, 40)     // id, x, y, 宽, 最小值, 最大值, 初值
Knob("speed", 540, 320, 44, 1, 10, 5)       // id, x, y, 半径, 最小值, 最大值, 初值
Button("play", 40, 392, 120, 40, "播放")     // id, x, y, 宽, 高, 标签

音量 Is SliderValue("vol")
速度 Is KnobValue("speed")
If ButtonClicked("play")
	Print "开始，音量=", 音量, nxtl
```

- 读数：`SliderValue(id)`、`KnobValue(id)`，统一用 `WidgetValue(id)` 也行。
- 写值：`SliderSet(id, v)`、`KnobSet(id, v)`、`WidgetSet(id, v)`，超出范围自动夹到 `min..max`；程序里改值会立刻反映到画面。
- 按钮：`ButtonClicked(id)` 在一次完整的“按下 + 抬起且抬起时仍在按钮上”之后为真，**读一次即复位**，所以放在循环里不会重复触发；`ButtonHeld(id)` 是“正按着”的持续状态（适合连发）。按钮没有数值，对它用 `WidgetValue` 会报语义错误。
- 重复声明同一个 id 不会重置状态（只更新位置和尺寸），所以每帧重声明也安全；`WidgetClear()` 一次移除全部控件。
- 实现细节：按下位置决定拖拽目标，抬起才判定按钮点击，滑块/旋钮拖拽期间按住不放即可连续改值；旋钮的上下拖动行程约 180px 对应整个范围。

### 15.2 在画布上弹出输入框

`Ask("提示", x, y)` 在画布上弹一个输入框（带半透明遮罩），返回用户敲进去的**字符串**：

```
Claim name
	Type <str>
Claim age
	Type <int>
name Is Ask("你叫什么名字？", 150, 90)
age Is Num(Ask("你几岁了？", 150, 170))
Print "你好 ", name, "，明年 ", age + 1, " 岁", nxtl
```

- 回车提交，Esc 提交空串；提交后程序从这一句继续跑，结果可以直接赋给变量。
- 返回值一律是 `<str>`，要参与算术就用 `Num()` 转换；`AskText("提示")` 是只给提示、位置默认在画面中部的简写。
- 弹窗期间 `运行`/`单步` 按钮暂时禁用，只留 `停止`；停止或程序结束时弹窗自动关闭。
- 命令行环境（Node）没有画布，`Ask` 会报“输入不足”，不影响其他语句测试。
- 控件示例：`Engames控件示例.encl`（滑块调音量、旋钮调音高、三个按钮 + 弹窗改名）。
- 游戏示例：`Engames示例.encl`（← → 移动挡板接球，接满 5 个或按 Esc 或 8 秒后结束）。

### 15.3 综合示例：钢琴（`Enclavis钢琴示例.encl`）

一架能用电脑键盘弹的钢琴：`#Engraphics` 画琴键、`#Engames` 收键、`#Enmusic` 发声。

- **键位**：白键 `1 2 3 4 5 6 7` → C4 D4 E4 F4 G4 A4 B4；黑键 `q w e r t` → C#4 D#4 F#4 G#4 A#4（按标准钢琴的五个黑键位置落在白键缝里）。
- **回显**：按住键时琴键立刻变色（白键 `#ffe066`、黑键 `#ff922b`）；轻点也会靠“最近按下时刻”亮 160 ms，避免一帧闪过看不见。
- **发声**：`SetWave("sine")` 正弦波，`Tone(频率, 0.35)` 每按一次响一声，顶部实时显示音名。
- **响度**：画布底部 `<Slider>` 拖动调 0–100%，也可按 `-` / `=` 每次 ±5。
- **画法要点**：形状模板（白键 80×300、黑键 48×190、细条 3×300 / 560×3）只建一次；`paint(s,x,y,c)` 里 `Move → ChangeColor → Fill → Move 回去`，因为形状是按引用传的，不还原会越画越偏。
- **退出**：`Esc` 收尾。

## 16. 内置库 Enmusic（Web Audio 合成）

```
Load #Enmusic To [Main]
SetWave("triangle")
Melody("C5 C5 G5 G5 A5 A5 G5", 0.55)
Chord("C4 E4 G4", 1.6)
```

- `Note("C4", 秒)` 单音，音名写法 `C4` / `F#3` / `Ab5`，也可直接给频率数字；`Tone(频率, 秒)`。
- `Chord("C4 E4 G4", 秒)` 同时发声，`Melody("C4 D4 E4", 秒)` 按每音时长依次播放。
- `Rest(秒)` 空拍；`SetVolume(0~1)`；`SetWave("sine" / "square" / "triangle" / "sawtooth")`；`StopAll()` 关闭音频上下文（再发声会重建）。
- 拍号：调用 `SetTempo(bpm)` 之后，`Note / Chord / Melody / Rest` 的时长参数改为按**拍**计（1 拍 = 60/bpm 秒）；`Tempo()` 返回当前 bpm（未设置时为 60），`Beat(n)` 返回 n 拍对应的秒数，方便两种单位混用。
- 各函数会推进内部时间轴，所以连续调用是先后播放而不是叠在一起。
- 无 `AudioContext` 的环境（例如命令行）自动降级为静默，仍然记录播放序列、不报错。
- 示例：`Enmusic示例.encl`（小星星 + 两个和弦）。

## 17. 内置库 Enfonts（字体）

```
Load #Enfonts To [Main]
Claim title
	Type <font>
Import [example.ttf] To title
Print "abc", nxtl By title
SetFont(title)
TextAt(30, 80, "画布文字")
ResetFont()
```

- 字体文件不能靠路径自动读取（浏览器沙箱禁止），需要先把 `.ttf / .otf / .woff / .woff2` **拖进窗口**，或用工具栏「Ⓣ 载入字体」选文件；载入后按**文件名**登记。
- `Import [文件名.ttf] To 变量` 把 `<font>` 变量绑定到该字体；文件没载入会直接报错并提示怎么载入。也支持只写文件基名或带目录的路径，按基名匹配。
- `Print 内容, nxtl By f` 让这一段输出用该字体渲染（`By` 必须写在整条 `Print` 末尾）；`Def(f)` → `"<font>"`。
- 画布文字：`SetFont(f)` 之后 `Text` / `TextAt` / 形状里的文字都用该字体，`ResetFont()` 回到默认；`FontFamily()` 查当前画布字体。
- 粗体 / 斜体：`Bold(f)`、`Italic(f)`、`FontStyle(f, "bold italic")` 返回**带样式的字体副本**（原变量不变），`"normal"` 清除；`IsBold(f)` / `IsItalic(f)` 查询状态。字体在 `Print ... By` 里会按样式渲染，画布上的 `Text` / `TextAt` 也一样。
- 画布当前字体样式：`SetFontStyle("bold" / "italic" / "bold italic" / "normal")`，`FontStyleOf()` 查当前样式，`ResetFont()` 连样式一起清掉。
- 字体本身没有粗/斜体字形时由浏览器**合成**（伪粗体、伪斜体）；想要真字重，请载入对应的 Bold / Italic 字体文件。
- 查询：`Fonts()` 列出已载入字体，`HasFont("x.ttf")` 是否已载入，`FontFamilyOf(f)` 取内部 family 名。
- 渲染交给浏览器 `FontFace`，不解析 TTF 字节；字体缺字时自动回退到系统字体。命令行环境下只登记不渲染。
- 示例：`Enfonts示例.encl`（需先把 example.ttf 载入）。

### 17.1 内置开源字体（v1.0.0）

四款字体以 base64 内嵌在 HTML 里，**启动即注册**，不用上传任何文件：

| 字体名（`Import` 时用） | 家族 | 许可 |
|---|---|---|
| `dejavu-sans.ttf` | DejaVu Sans | Bitstream Vera / DejaVu（自由使用） |
| `dejavu-serif.ttf` | DejaVu Serif | 同上 |
| `dejavu-mono.ttf` | DejaVu Sans Mono | 同上 |
| `noto-sans.ttf` | Noto Sans | SIL OFL 1.1 |

```encl
Load #Enfonts To [Main]
Claim a
    Type <font>
Import [dejavu-serif.ttf] To a
Print "这行是衬线体", nxtl By a
```

- 字体名取文件名，`Fonts()` 会列出这四个名字；`HasFont("dejavu-mono.ttf")` 为真。
- 为控制体积只保留拉丁 / 希腊 / 西里尔与常用符号子集（共约 570 KB base64）；中文由系统字体回退显示。
- 想用别的字体，仍可拖拽或点「Ⓣ 载入字体」上传本地 `.ttf/.otf/.woff/.woff2`。
- 注意：`Import` 是**语句**，`a Is Import [x.ttf]` 这种表达式写法会报错。


## 18. 内置库 Enmaths（数学）

```
Load #Enmaths To [Main]
Print Sin(30), Cos(60), Tan(45), nxtl        // 0.5  0.5  1
Print Log(100), Log(8, 2), Ln(10), nxtl      // 2  3  2.302585
Print Fact(5), Perm(5, 2), Comb(10, 3), nxtl // 120  20  120
```

- **三角函数按「度」**（与 `Right` / `Left` 一致）：`Sin(x)` `Cos(x)` `Tan(x)` `Cot(x)` `Sec(x)` `Csc(x)`。
- 弧度版：`SinR(x)` `CosR(x)` `TanR(x)`；换算 `Rad(度)` → 弧度、`Deg(弧度)` → 度。
- 反三角：`ArcSin(x)` `ArcCos(x)` `ArcTan(x)` `ArcTan2(y, x)`，**返回度**。
- 双曲（按弧度定义）：`Sinh(x)` `Cosh(x)` `Tanh(x)` `Coth(x)`。
- 对数与指数：`Log(x)`（10 为底）、`Log(x, b)`（b 为底）、`Ln(x)`、`Log2(x)`、`Exp(x)`、`Pow(a, b)`、`Sqrt(x)`。
- 根：`Root(a)` 平方根，`Root(a, b)` b 次根（负数奇次根为负，负数偶次根报错）。
- 取整与整数：`Abs(x)` `Floor(x)` `Ceil(x)` `Trunc(x)` `Min(a, b)` `Max(a, b)` `Gcd(a, b)` `Lcm(a, b)` `Hypot(a, b)`。
- 阶乘与组合：`Fact(n)`（n ≤ 170）、`Factorial(n)` 同义、`Perm(n, k)`、`Comb(n, k)`；要求非负整数且 `k ≤ n`。
- 常量写成函数：`Pi()` `E()` `Tau()`（保持 `()` 是为了不和变量声明抢名字）。
- **可选参数**：`Log`、`Root`、`Fact` 等允许一次少给参数，例如 `Log(100)` 与 `Log(8, 2)` 是同一个函数；多给或类型不对会报「参数」错误。
- 域错误带行号，例如 `Tan(90)` → `[参数] 第 9 行：Tan 在 90° 处无定义（cos=0）`；`Log(-1)` → `真数必须大于 0`。
- 示例：`Enclavis数学示例.encl`（三角函数表 + 对数 + 组合数，并把 sin / cos 画成曲线）。

## 19. 内置库 Enfile（虚拟文件系统）

```
Load #Enfile To [Main]
CreateFolder [Example] To [C://test]
	Ifclash Replace
		Print "Replaced!"
CreateFile [note.txt] To [C://test/Example]
	Ifclash Remain
		Print "Clash! Try again"
Move [note.txt] To [C://test]
Copy [note.txt] To [C://test/Example]
Delete [note.txt] From [C://test/Example]
Openfile [note.txt] From [C://test**]
	Write "abc" To [note.txt]
Endfile [note.txt]
Rename [note.txt] To [note{i}.txt]
```

- **盘**：只有 `C:` 与 `D:` 两个虚拟盘，名字不能改、盘不能删；`C://test/Example`、`C:/test/Example`、`C:\test\Example` 写法等价；不写盘符默认 C 盘。`//` 在 `[...]` 里不会被当成注释。
- **建**：`CreateFolder [名字] To [目录]`、`CreateFile [名字] To [目录]`；目录不存在会自动建。也可直接写全路径：`CreateFolder [C://test/Example]`。
- **移动 / 复制**：`Move [源] To [目标文件夹]`、`Copy [源] To [目标文件夹]`；目标文件夹不存在会自动建。
- **删除**：`Delete [名字] From [目录]` 或 `Delete [C://test/a.txt]`；名字支持 `*` 通配，删文件夹会连内容一起删。
- **改名**：`Rename [旧] To [新名字]`，新名字只写名字（不带盘符 / 斜杠），文件夹也能改。
- **Ifclash**：紧跟在上面这些语句下一层缩进，只有真的重名才执行：
  - `Ifclash Replace`：新的覆盖旧的（文件夹清空重建、文件清空重建、Move/Copy 覆盖目标、Rename 覆盖目标）；
  - `Ifclash Remain`：保留旧的，这次操作跳过；
  - 不写 Ifclash 又撞名 → 运行错误，提示补一个。
- **名字插值**：`[note{i}.txt]`、`[Example{i+1}]` 这类 `{表达式}` 会按当前变量值替换。
- **源的简写**：写完整路径最稳；只写名字会在两盘里找唯一同名项，找到多个会报错并列出候选。
- **Openfile 的 From**：`Openfile [文件名] From [目录]`，目录里 `*` 匹配同一层任意名字、`**` 匹配任意层子文件夹（`C://test**` = C:/test 及其所有子目录）；匹配到唯一一个就打开，找不到报错。**带 From 是查找，不会顺手建文件**；要新建就写不带 From 的 `Openfile [a.txt]`（不存在时创建空文件），或先用 `CreateFile`。
- **Endfile**：`Endfile [名]` 必须和 `Openfile [名]` 同名，写错会报语法错误。
- **查询函数**（需 `Load #Enfile`）：`Drives()`（`[C:, D:]`）、`List(path)` 直接子项、`Folders(path)` 子文件夹、`Exists(path)`、`IsFolder(path)`、`Size(path)`（文件字符数 / 文件夹子项数）、`FileCount()`。
- **兼容**：`Openfile [a.txt]`、`Write ... To [a.txt]` 仍等价于 C 盘根目录；Openfile 块内写裸文件名会落到当前打开的文件。
- **打包导出名**：C 盘根下文件用原名；带子目录的为 `C/目录/名字`；D 盘为 `D/...`。
- 示例：`Enclavis文件系统示例.encl`。

## 20. 版本

当前 **Enclavis v1.4.2**（单文件、无外部依赖）。作者署名：Made by Nøza using Doubao。v1.4.0 的改动记录见 `Enclavis纠错报告.md`；v1.4.1 自检见 `Enclavis错误报告-v1.4.1.md`；v1.4.2 的补全/纠错排错见 `Enclavis自动补全与纠错排错报告-v1.4.2.md`。

## 21. 已知限制

1. 无 `Else If`；循环只有 `For` / `While` / `Repeat…Until` / `Repeat…Forever` 四种，没有带标签的多层 `Break 2`。
2. 数组定长，无追加/删除。
3. 数组字面量只按位置初始化，不能写 `[x: 1]` 这种具名形式。
4. 函数不能嵌套定义，不能做一等值传递（只能 `Import` 后按名调用）。
5. 无浮点格式化宽度控制（`Print` 按值自身精度输出）。
6. 单次运行步数上限 120 万，超了判疑似死循环。
7. 控件只有水平滑块、旋钮、按钮三种；没有下拉框、复选框、文本框输入控件（`Ask` 是一次性弹窗，不是常驻输入框）。
8. 控件只能按 id 操作，没有“控件对象”值，不能像数组那样批量传递。
9. 虚拟文件系统只活在这次运行的内存里：刷新页面、重新运行都会清空，不落真实磁盘；也没有文件权限、时间戳、隐藏文件这些属性。
10. `Rename` 只能改名字，不能靠它跨目录搬文件（那是 `Move`）；盘符只有 C、D 两个，不能新增。
11. 为兼容 `C://test` 这种路径，`[...]` 括号内的 `//` 不按注释处理；因此在数组字面量 `[1, // 说明` 里写行尾注释会失效。
12. 浅色主题下画布仍是白底（不改绘图颜色）；控件（滑块/旋钮/按钮）与 `Ask` 弹窗保留原画布配色。
13. 自动补全与自动纠正只在编辑器内生效，不检查语义（不判断变量是否已声明、参数个数是否匹配）；纠正只覆盖关键字、类型名、库名与 `Ifclash` 值，不会改你自造的变量/函数/参数名。
14. 响应式布局按窗口宽度切换，不监听屏幕旋转后的高度变化（手机横竖屏切换后重新缩放即可）。
