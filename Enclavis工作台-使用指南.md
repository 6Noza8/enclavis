# Enclavis 工作台 · 使用指南（v2.4.5）

> 一个 HTML 文件 = 一个 IDE。双击打开就能写、跑、画、出声、转译成五种语言。
> 本指南对应 **v2.4.5**；顶栏徽标显示版本号，对不上就先换文件。
> 只想马上跑起来：跳到第 4 节，三行代码，30 秒。

**本指南怎么用**

| 想知道什么 | 看哪节 |
|---|---|
| 怎么打开、要不要联网、怎么切英文 | 1–2 |
| 按钮都在哪、快捷键 | 3 |
| 立刻跑一个程序 | 4 |
| 语法规则（缩进、声明、循环、函数、数组） | 5 |
| 六个库怎么用（每个都有能跑的最小例子） | 6 |
| 为什么循环里画面不动 / 步数超限 | 7 |
| 报错怎么读、怎么一键跳行 | 8 |
| 转译到 JS / Python / C++ / Java / C#，往返对比 | 9 |
| 常见疑问 | 11 |
| 函数签名全表（144 个） | 附录 A |

---

## 1. 打开与保存

- **打开**：双击 `Enclavis工作台.html`，任何现代浏览器（Chrome / Edge / Safari 新版实测；Firefox 未验证）。**完全离线**，不联网、不安装、无外部依赖。
- **保存**：`Ctrl/⌘ + S` 或顶栏 `⤓ 导出`，得到 `.encl` 文本文件；`⤒ 导入` 读回来。编辑器内容同时会自动存在浏览器里，关掉再开会接着上次。
- **一个文件里包含**：编译器（写代码跑程序）+ 转译器（译成五种语言、可双向往返）+ 内置语法速查 + 18 个内置示例。

## 2. 中 / 英切换

- 顶栏右侧 **`EN`** → 切英文；按钮变成 **`中文`** → 再点回去。偏好记在浏览器里，下次打开保持。
- 编译器、转译器各有一个切换按钮，两边共用同一偏好。
- 已翻译：按钮与悬停提示、右侧页签、示例菜单、语法速查整页、简介与说明弹窗、状态栏、诊断摘要、往返对比与批量自检结果、输出面板标题。
- 仍是中文：「版本历史」抽屉的标题与按钮（`版本历史` / `立即快照` / `关闭`）、toast 提示、生成代码里的注释（注释跟随源码语言）。运行时与语言错误已由 `EN_ERR` 模板表翻成英文，**未收录的条目才回落中文**。

## 3. 界面地图

### 3.1 顶栏（左 → 右）

| 位置 | 东西 | 作用 |
|---|---|---|
| 左 | `Enclavis` + 版本徽标 | `About` 简介弹窗 |
| 左 | `Compiler` / `Transpiler` | 两个视图互切 |
| 中 | `▶ 运行` `▸ 单步` `■ 停止` | `Ctrl+Enter` / `Ctrl+Shift+Enter` |
| 中 | `⌗ 格式化` | 把现有缩进统一成 Tab，**不改块结构** |
| 中 | `▼ 示例` | 18 个内置示例，按基础 / 绘图 / 游戏 / 音频 / 数学 / 字体 / 文件 / 综合分组 |
| 中 | `⤓ 导出` `⤒ 导入` | 存 / 读 `.encl` |
| 右 | `◐ 配色` | 黑底 / 白底切换（`Ctrl+Shift+L`） |
| 右 | `⌄ 补全` | 自动补全开关 |
| 右 | `✓ 纠错` | 关键字拼写自动纠正开关 |
| 右 | `T 字体` | 编辑器字号 / 字体 |
| 右 | `EN` / `中文` | 界面语言 |
| 右 | 链接图标 | 生成分享链接（代码打包进 URL） |
| 右 | `✕ Clear` | 清空编辑器（会问一次） |

### 3.2 右侧页签

| 页签 | 内容 |
|---|---|
| **输出** | `Print` 的文字、错误条（消息 + 行号 + 源码 + 调用链 + 点此跳转）、末尾 `[程序结束 · 共 N 步]` |
| **变量** | 当前作用域的所有变量与值，运行时刷新 |
| **虚拟文件** | `C:` / `D:` 两棵目录树 |
| **绘图** | `#Engraphics` 画布（640×480，按比例缩放显示） |
| **语法速查** | 内置 12 节速查，忘语法时最快 |

### 3.3 底部

- **左侧**：预设输入。程序执行 `Enter x` 时逐条取这里的行；留空则运行时逐条弹问。
- **状态栏**：`就绪 · Ctrl+Enter 运行` / 运行中 / 已结束 / 已导出 / 已载入，右侧是光标行列与已执行步数。

### 3.4 快捷键

| 键 | 作用 |
|---|---|
| `Ctrl/⌘ + Enter` | 运行 |
| `Ctrl/⌘ + Shift + Enter` | 单步 |
| `Tab` | 缩进 / 采纳补全候选 |
| `Ctrl/⌘ + Space` | 手动呼出补全 |
| `Ctrl/⌘ + S` | 导出 `.encl` |
| `Ctrl/⌘ + Shift + L` | 黑 / 白配色 |
| `Ctrl/⌘ + Z` | 撤销（含撤销自动纠正） |
| `Esc` | 关闭补全、关闭弹层 |

---

## 4. 第一个程序

```enclavis
Buildenvironment[Main]
Start[Main]
	Print "Hello, Enclavis", nxtl
End[Main]
```

点 `▶ 运行`，输出页签里逐字出现：

```
Hello, Enclavis

[程序结束 · 共 1 步]
```

三件事同时发生了：`Buildenvironment[Main]` 声明环境；`Start[Main] … End[Main]` 是入口块；`Print` 里的 `nxtl` 表示换行。
试着把 `Print` 那行前面的 Tab 删掉 → 立刻会撞上「缩进错一层」这类报错。这是本语言最容易踩的坑，先记住。

---

## 5. 语法速成

### 5.1 缩进即语法

- 一个 Tab（或 4 个空格）= 深入一层；退回原缩进 = 这层结束。
- 没有花括号、没有分号。空行与 `// 注释` 被忽略（但 `[...]` 路径里的 `//` 不是注释）。
- **同层必须同列**。Tab 与空格可以混用，只要同一层落在同一列。

### 5.2 只有 `Start` 配 `End`

`If` / `For` / `While` / `Repeat` / `Claim` **都没有** `EndIf` / `Next` / `Wend` / `EndClaim`，全靠缩进收尾。写了 `EndIf` 一定报错。

### 5.3 先声明再使用

```enclavis
Claim count, total
	Type <int>
Claim ratio
	Type <real>
Claim ok
	Type <bool>
Claim name
	Type <str>
```

- `Claim` 块里只写 `Type` / `Structure` / `Returntype`；赋值和 `Print` 放回与 `Claim` 同缩进的位置。
- 两个例外：`Type <func>` 块里就是**函数体**；`Type <closedshape>` 块里就是**形状录制体**。
- `Claim a, b` 后面只能跟**一个** `Type`；混类型必须拆成多个 `Claim` 块。
- `Const Pi Is 3.14159` 定义常量，之后不能再赋值。
- **作用域是函数作用域**：`If` / `While` / `For` 的块不另建作用域，块里 `Claim` 的变量出块仍可见；反过来，函数体内给函数外的变量赋值**不会改外部**（等于新建同名局部），要把值带走就 `Return` 出去。`Claim` 是**函数级声明**：函数体里任何位置的 `Claim`（含从未执行的分支）进入函数时就生效，初值为类型默认值。转译到 C++ / Java / C# 时这些声明会被提到函数首，五端结果一致。
- 类型：`<num>`（=`<int>`，**53 位精确整数**，最大 9007199254740992）`<real>` `<bool>` `<str>` `<char>` `<array>` `<func>` `<closedshape>` `<font>` `<any>`。`<any>` 是不写 `Type` 时的动态类型，能用但不推荐。

### 5.4 赋值与运算

| 写法 | 含义 |
|---|---|
| `a Is 3` | 赋值（**不是**相等比较） |
| `=` `<>` `<` `>` `<=` `>=` | 比较。`=` / `<>` 遇到**不同类型**直接为 `FALSE` / `TRUE`（不报错，与转译后 JS/Python/C++ 一致）；`<` `>` `<=` `>=` 遇到不同类型**报类型错误**（大小关系跨类型没有定义） |
| `+ - * /` / `^` | 加减乘除 / 乘方 |
| `Div(a,b)` / `Mod(a,b)` | 整除 / 取余（**是函数，不是运算符**） |
| `&` | 字符串拼接：`"第 " & Str(i) & " 名"` |
| `And` / `Or` / `Not` | 逻辑（大小写不敏感） |

优先级：括号 → 乘方 → 乘除 → 加减 → 比较 → `Not` → `And` → `Or`。不确定就加括号。整型与实型混算自动升为实型。`^` 右侧可以写负号（`2 ^ -1 = 0.5`），`^` 右结合（`2 ^ 3 ^ 2 = 512`）。

**数字怎么显示（v2.4.0 五端同一规则）**：`|x| >= 1e15` 或 `0 < |x| < 1e-6` 用科学计数并去掉尾数尾零（`1e+25`、`1.5e-7`、`1e-7`）；其余是整数值就打全整数（`1.0`→`1`），非整数最多 6 位小数去尾零（`257/3`→`85.666667`）。要固定小数位用 `Round(x, n)`（会补零，如 `1.00`）。图形查询值（`Angle()` / `PosX()` / `PosY()` / `CanvasW()` / `CanvasH()`）走同一套规则，整数不带 `.0`（转四圈 90° 是 `360`，与 JS 目标逐字一致）。

### 5.5 控制流

```enclavis
If score >= 90
	Print "A", nxtl
Else
	If score >= 60
		Print "B", nxtl
	Else
		Print "C", nxtl

For i Is 0 To 9 By 1
	Print i, " ", nxtl

For i Is 0 Til 9 By 1          // Til：不含终值
	Print i, nxtl

While n > 0
	n Is n - 1

Repeat
	n Is n + 1
Until n >= 3

Repeat
	If Key("Escape")
		Break
Forever
```

- `Else` 与 `If` 同缩进，没有 `EndIf`。
- `For … To b` 含两端；`Til b` 不含；`By` 不能为 0。
- `Break` 跳出当前循环，`Continue` 进入下一轮，`Exit` 也是退出循环；三者都**不能跨函数**。
- **循环变量的收尾值**（v2.4.0 五端一致）：`For` 跑完停在**最后一个有效值** —— `For i Is 0 To 2` 结束 `i = 2`，`For i Is 0 Til 2` 结束 `i = 1`；一次都没跑（起点已越界）时变量保持原值；用 `Break/Exit` 提前跳出也停在当前有效值。
- `For` 的 `By` 可省（等价 `By 1`）；`^` 右侧可写负号：`2 ^ -1` 得 `0.5`。
- `Exit` 与 `Break`、`Factorial(n)` 与 `Fact(n)` 是同一件事：转译器会在诊断里提示改用 `Break` / `Fact`，行为完全一致。

### 5.6 数组

```enclavis
Claim a
	Type <array>
a Is [10, 20, 30]                        // 长度 3，下标 0..2

Claim p
	Type <array>
	Structure (x <real>, y <real>)       // 具名字段
p[0] Is 3
p["y"] Is 4

Claim grid
	Type <array>
	Structure (<real>:0;10, <real>:0;10) // 11×11
grid[3][7] Is 1.5
```

- 字面量 `[1,2,3]` 直接定长；**数组定长，不能追加**。
- `Structure` 里只写 `<类型>` 是匿名位（只能按下标取），写名字就是具名字段（`p["y"]`）。
- `:n` 等于 `:0;n`，上下界都包含。
- `b Is a`、传参、`Return` 都是**深拷贝**，改 `b` 不影响 `a`。
- `Len(a)` 取长度；二维列数用 `Len(grid[0])`；整行读入用 `Enter a`。

### 5.7 函数与递归

```enclavis
Claim fact
	Type <func>
	Structure (n <int>)
	Returntype <int>
	If n <= 1
		Return 1
	Return n * fact(n - 1)

Print fact(5), nxtl
```

函数写在 `Claim` 块里；参数类型必须匹配；`Return` 立即结束函数；不写 `Returntype` 就按原值返回。递归深度默认上限 **2000 层**（随档位联动，超过报 `调用层数过深（递归超过 <档位值> 层）`），同时受默认档 120 万步限制。

### 5.8 输入输出

| 写法 | 用途 |
|---|---|
| `Print a, b, nxtl` | 输出；`nxtl` 是换行，可放任意位置 |
| `Print "abc" By f` | 用 `<font>` 变量 f 渲染（画到画布） |
| `Enter name` | 逐条取「预设输入」里的一行；没有就问 |
| `Ask("名字？", x, y)` | 画布弹窗输入，返回字符串；配 `Num()` 转数字 |

### 5.9 字符串

字符串**不能下标**，用 `Cut`：

```enclavis
Print Cut<str>("Hello", 2, 1), nxtl        // e（起始 1 基，长度）
```

`Len("Hello")` = 5。

---

## 6. 六个库：每个都有能跑的最小闭环

库要先装载，且 `Load` 只能放在 `Start` 后第一层（不能进循环）：

```enclavis
Load #Engraphics To [Main]
```

### 6.1 `#Engraphics` 图形

```enclavis
Buildenvironment[Main]
Start[Main]
	Load #Engraphics To [Main]
	Clear()
	SetColor("#2f9e44")
	For i Is 0 To 3 By 1
		Forward(60)
		Right(90)
	Print "画布 ", CanvasW(), "x", CanvasH(), "  朝向 ", Angle(), " 度", nxtl
End[Main]
```

逐字输出（「绘图」页签里出现一个绿色正方形）：

```
画布 640x480  朝向 360 度

[程序结束 · 共 13 步]
```

- 画布固定 **640×480**，原点在左上角；海龟默认在画布中心、朝 +x（0°），`Right` 顺时针增加角度。
- 海龟类：`Forward` `Back` `Left` `Right` `GoTo` `Home` `PenUp` `PenDown` `Dot` `SetWidth` `SetColor` `Angle`，查询当前位置用 `PosX()` / `PosY()`（v2.4.0 新增，坐标原点左上、y 向下）。
- 形状录制：`Claim s` + `Type <closedshape>`，块里画，出来后 `Fill` `Draw` `Move` `Scale` `Rotate` `Union` `Intersect` `Hole` `ChangeColor` `ChangeWidth` `Empty`。
- 文字：`Text` `TextAt(x,y,s)` `SetTextSize` `SetTextAlign` `TextWidth` `SetFont` `ResetFont` `SetFontStyle`。

### 6.2 `#Engames` 交互与控件

```enclavis
Buildenvironment[Main]
Start[Main]
	Load #Engames To [Main]
	Slider("vol", 40, 300, 160, 0, 100, 40)
	Knob("pitch", 560, 300, 30, 800, 1400, 900)
	Print "滑块=", SliderValue("vol"), "  旋钮=", KnobValue("pitch"), nxtl
End[Main]
```

```
滑块=40  旋钮=900

[程序结束 · 共 4 步]
```

- 控件参数顺序：`Slider(id,x,y,w,min,max,value)`、`Knob(id,x,y,r,min,max,value)`、`Button(id,x,y,w,h,label)`。
- **建完必须读值**：`SliderValue` / `KnobValue` / `WidgetValue` / `ButtonClicked` / `ButtonHeld`。只建不读等于白建。
- 键鼠：`Key("ArrowLeft")`（按住为真）、`KeyHit`（这一帧按下）、`MouseX` / `MouseY` / `MouseDown` / `AnyKey` / `LastKey`。
- 动画必须 `Frames(1)`：每轮让出一帧才会重画，否则窗口不刷新。

### 6.3 `#Enmusic` 音频

```enclavis
Start[Main]
	Load #Enmusic To [Main]
	SetVolume(0.2)
	SetTempo(120)
	Print "Tempo=", Tempo(), " Beat(1)=", Beat(1), nxtl
	Note(60, 0.25)
End[Main]
```

```
Tempo=120 Beat(1)=0.5

[程序结束 · 共 5 步]
```

- `Note(音高, 时长)`，音高用 MIDI 号（60 = 中央 C）；另有 `Chord` 和弦、`Melody` 旋律串、`Rest` 休止、`Tone` 原始频率。
- `SetTempo(bpm)` 之后时长按拍算：`Beat(1)` 返回一拍秒数（120 BPM → 0.5 秒）。不设时默认 **60 BPM**（`Tempo()`=60，五端一致）；`SetTempo(0)` 或负数报 `SetTempo 的 bpm 必须大于 0`。
- `SetWave("sine"|"square"|"saw"|"triangle")`，`StopAll()` 停全部。

### 6.4 `#Enmaths` 数学

```enclavis
Start[Main]
	Load #Enmaths To [Main]
	Print "Sin(30)=", Sin(30), nxtl
	Print "Sqrt(2)=", Sqrt(2), nxtl
	Print "Comb(5,2)=", Comb(5, 2), "  Gcd(12,18)=", Gcd(12, 18), nxtl
	Print "Pi()=", Pi(), nxtl
End[Main]
```

```
Sin(30)=0.5
Sqrt(2)=1.414214
Comb(5,2)=10  Gcd(12,18)=6
Pi()=3.141593

[程序结束 · 共 5 步]
```

- 不带 `R` 后缀的三角/反三角吃**角度**（`Sin(30)=0.5`），带 `R` 的吃弧度（`SinR`）。
- 其余：双曲 `Sinh/Cosh/Tanh/Coth`，对数 `Log/Ln/Log2/Exp`，幂根 `Pow/Root/Sqrt`，组合 `Fact/Perm/Comb`，取整 `Abs/Floor/Ceil/Trunc`，聚合 `Min/Max/Gcd/Lcm/Hypot`，常量 `Pi()/E()/Tau()`，角度弧度互转 `Rad/Deg`。
- **实数打印规则**（五端同一套）：`|x| >= 1e15` 或 `0 < |x| < 1e-6` 用科学计数并去尾零（`1e+25`、`1.5e-7`）；其余整数值打全整数（`1.0` 显示 `1`）、非整数最多 6 位小数去尾零（`10/4` 显示 `2.5`，`0.0` 显示 `0.0`）。要固定位数用 `Round(x, 2)` → `1.00`。

### 6.5 `#Enfonts` 字体

```enclavis
Start[Main]
	Load #Enfonts To [Main]
	Claim title
		Type <font>
	Print "字体：", Fonts(), nxtl
	Print "有 Arial？", HasFont("Arial"), nxtl
End[Main]
```

```
字体：（还没有载入字体）
有 Arial？FALSE

[程序结束 · 共 4 步]
```

- 内置四款字体，`Fonts()` 列出来，`HasFont("名字")` 判断有没有。
- 引入外部字体：`Import [myfont.ttf] To f`（`f` 先 `Claim … Type <font>`）。
- `Bold(f)` / `Italic(f)` 返回副本；另有 `SetFontStyle`、`FontStyleOf`、`FontFamilyOf`。

### 6.6 `#Enfile` 虚拟文件系统

```enclavis
Buildenvironment[Main]
Start[Main]
	Load #Enfile To [Main]
	Claim line
		Type <str>
	CreateFolder [demo] To [C://]
	CreateFile [w.txt] To [C://demo]
	Openfile [w.txt] From [C://demo]
		Write "第一行" To [w.txt]
		Read line From [w.txt]
	Endfile [w.txt]
	Print "读回：", line, nxtl
	Print "存在？", Exists("C://demo/w.txt"), "  List=", List("C://demo"), nxtl
End[Main]
```

```
读回：第一行
存在？TRUE  List=[w.txt]

[程序结束 · 共 9 步]
```

- 只有 **`C:` 和 `D:`** 两个盘；没有「当前目录」，所以路径要写全。**文件名（不含目录）全局唯一**（v2.4.0 起在建的时候就把重名拦下来：`“same.txt” 已经存在：虚拟盘要求文件名（不含目录）全局唯一，请换个名字`）。同一位置重名仍然用 `Ifclash Replace|Remain` 决定是覆盖还是保留。**唯一例外是 `Copy`**：它按定义要造同名副本，之后用裸名读 / 写会报「有 N 个同名项…请写完整路径」。
- 建：`CreateFolder [名] To [父路径]`、`CreateFile [名] To [父路径]`。
- 增删移改：`Move` / `Copy` / `Delete` / `Rename`，都带 `To` 或 `From` 和 `Ifclash` 子句；名字里可用 `{i}` 插值、路径里 `**` 表示任意层子目录。
- 读写的两种写法：
  - 独立写整份文件：`Write "内容" To [C://demo/a.txt]`（**覆盖**）。
  - 块内读写：`Openfile [名] From [路径]` → `Write … To [名]` / `Read var From [名]` → `Endfile [名]`。`Read` 的目标变量**必须先 `Claim`**。
- **一个文件就是一段文本**：`Write` 每次覆盖整份内容，写两次只留最后一次；文件只有一行时连读两次会拿到同一行。
- 查询：`Drives()` `List(路径)` `Folders(路径)` `Exists(路径)` `IsFolder` `Size(路径)` `FileCount()`。
- 虚拟文件只活在这次运行的内存里，导出时可打包成 zip。

---

## 7. 运行模型

- **解释执行**、单文件、无编译期。点运行从第一个不带 `If Called` 的 `Start` 开始。
- **默认档步数上限 1,200,000**（顶栏 ⏱ 四档可配：12 万 / 120 万 / 500 万 / 关闭）：超了报 `执行步数超过上限 <档位值>`，基本等于死循环。
- **`Frames(1)`**：交互 / 动画循环每轮必须调用一次，让出一帧给浏览器重画。纯计算循环不要加，会白等。
- **输入**：`Enter` 按「预设输入」逐行取；空着就运行时逐个弹问。一行放多个值会报输入错误。
- **单步**：`▸ 单步` 一次走一条语句，配合输出页签看状态。
- **终止**：`■ 停止` 打断；`[程序结束 · 共 N 步]` 是正常结束的标志。
- **变量页签**：运行中随时看所有变量的当前值与类型。

---

## 8. 报错怎么看

错误条分四段：**消息**、**出错行源码**、**函数调用链**（如 `fact（第 8 行）`）、**点此跳到该行**。点一下即跳到并选中该行，行号栏同时标红。

| 类目 | 典型消息 | 怎么修 |
|---|---|---|
| 语法错误 | `Openfile 缺少配对的 Endfile`、`Write 语法应为：Write 内容 To [路径]` | 查缩进层级、括号配对、块是否有 `End`、关键字拼写 |
| 语义错误 | `变量 "x" 还没有声明`、`Read 的变量 "line" 还没有声明` | 先 `Claim` 再用；`Import` 前确认环境名 |
| 类型错误 | `需要数字，却得到 "abc"` | 值类型与 `Type` 不符；字符串双引号、字符单引号 |
| 参数错误 | `函数 "Knob" 需要 7 个参数，却传了 6 个` | 对附录 A 核参数个数与顺序 |
| 运行错误 | `/` 报 `除数不能为 0`，`Div`/`Mod` 报 `除数为 0`；`下标 5 越界（长度 3）`；`执行步数超过上限 <档位值>`（默认档 1200000） | 查数据、边界、循环出口 |
| 输入错误 | `输入队列是空的：Enter 没有拿到值` | 预设输入补够，或一行只给一个值 |

---

## 9. 转译器（Enclavis ⇄ JS / Python / C++ / Java / C#）

顶栏 `Transpiler` 进入，左右两栏：左 Enclavis 源码、右生成代码。两侧都有**行号 + 语法高亮**（正向按 Enclavis 着色，反向按你贴的源语言着色），滚动同步。

### 9.1 目标语言能力矩阵

| 能力 | JavaScript | Python | C++ | Java | C# |
|---|---|---|---|---|---|
| 变量 / 运算 / 字符串 / 数组 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 控制流 / 函数 / 递归 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 虚拟文件 `#Enfile` | ✅ | ✅ | ✅ | ✅ | ✅ |
| 数学 `#Enmaths` | ✅ | ✅ | ✅ | ✅ | ✅ |
| 图形 `#Engraphics` | ✅ **真跑**（`RT.g.*`） | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 |
| 音频 / 交互 / 字体 | ✅ **真跑** | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 |

「⛔ 运行期报错」= 生成代码照常编译（Java / C# 这份产物本身编译通过、别的用例都跑过），跑到那个调用时**明确报错**（`“CanvasW” 在当前目标语言下没有实现…请把目标切到 JavaScript`），转译时也会给一条带行号的诊断。v2.4.0 起不再静默返回 `0`：以前 `CanvasW()` 在 Python 里变成 `0`、`Slider()` 变成 `0`，程序「能跑完但数值全是假的」，现在会直接说清楚。JS 目标另带浏览器运行时，**点「运行 JS」当场就能看到画布**。

### 9.2 正向：Enclavis → 五种语言

选目标语言 → `转译`（`Ctrl/⌘ + Enter`）。右侧给出完整可运行代码，`复制` / `下载` 拿走可直接 `node`、`python`、`g++`、`javac`、`dotnet` 跑。

**五端都是真编译真跑过的**：`scripts/xcheck.js` 把 31 组用例同时喂给解释器与五个目标（Java 用 `javac` 或 ECJ 编到 class 55 = Java 11 基线，C# 用 .NET 8 SDK 的 `dotnet build`），逐字比对输出，当前 **31/31 组一致**（X14 图形数值、X18 图形数值格式、X19 `Tempo` / `SetTempo` 三组只比 JS；其余 28 组含 Java / C# 五端逐字比）。

### 9.3 反向：五种语言 → Enclavis

选 `反向`，把 JS / Python / C++ / Java / C# 源码贴左侧，点 `反向转译`。产物是**能跑的草稿**，可用 `↩ 运行` 送回编译器验证。

已知语义偏移（必须人工核对）：

- 运行时包装（`RT.*`、`M.*`）会还原成 Enclavis 内置函数名，但**被丢掉的实参无法恢复**（无参接口只还原名字）。
- 第三方库 / 类 / 泛型容器 → 生成占位变量并留注释。
- `for` 循环改写后的临时变量（`_end1`、`_step1`）会自动补 `Claim`。

### 9.4 往返对比

`往返`：把刚生成的代码再反译回 Enclavis，与左侧源码逐行比对，给出**结构一致率**（忽略注释与空白）。绿色 `+` 是反译多出来的、红色 `-` 是没还原的。它是质量尺子，不是错误清单；内置示例基线 **93.1%**。

### 9.5 批量自检

`自检`：全部示例 × 5 种目标语言一次跑完，输出一表「错误 / 提示 / 语法异常 / 往返」。当前基线：

```
6 个示例 × 5 种目标语言 = 30 次转译 · 错误 0 · 提示 60 · 语法/括号异常 0 · 往返失败 0
```

改完转译器点一下就知道有没有伤到别的语言。

### 9.6 示例 06 说明

原来的「06 不被转译的部分」已经不成立——图形现在能真转译，这一项改为「**06 图形：也能转译（JS 真跑）**」：`Clear / Home / SetWidth / SetColor / Forward / Right / PenUp / GoTo / TextAt` 画五角星，选 JavaScript 会生成真的 `RT.g.*` 调用，点 `运行 JS` 就能看到星星；另外四种语言保留调用 + 一条提示。

---

## 10. 编辑器功能

- **自动补全**：输入字母自动弹候选（变量、语句、内置函数、类型、库名）。`Tab` / `Enter` 采纳，`↑` `↓` 选择，`Esc` 关闭，`Ctrl+Space` 手动呼出。顶栏 `⌄ 补全` 可关。
- **自动纠错**：按空格或回车时按编辑距离纠正**句首关键字**（`Pritn` → `Print`）、`<类型>`、`#库名`、`Ifclash` 的 `Replace/Remain`；已声明的变量名不会被改。纠正有提示，`Ctrl+Z` 可撤。顶栏 `✓ 纠错` 可关。
- **语法着色**：只认句首为语句关键字，变量与关键字同名不会被误染；内置函数只有后跟 `(` 才着色。
- **自动缩进**：块开头（`If`/`For`/`Claim`/`Start`…）下一行自动多一层；`⌗ 格式化` 把现有层级统一成 Tab、**不改块结构**。
- **错误跳行**：点错误条直接跳过去并选中该行。

---

## 11. 常见问题

**Q：新建的控件读不到值？**
A：控件建完必须用 `SliderValue("id")` / `KnobValue("id")` / `WidgetValue("id")` 读一次，读到值才算生效。

**Q：循环里画的东西不显示？**
A：每轮加 `Frames(1)`。没有它浏览器不会重画，循环一口气跑完你只看到最后状态。

**Q：`+` 拼字符串报错？**
A：`+` 只做数值加法。拼接用 `&`，`&` 会自动把数字转成文本（`Str()` 可选）：`"第 " & i & " 名"` 与 `"第 " & Str(i) & " 名"` 等价。

**Q：想取字符串第 3 个字符？**
A：字符串不能下标，用 `Cut<str>(s, 3, 1)`（起始 1 基，长度）。

**Q：`Claim a, b` 为什么报类型错？**
A：一个 `Claim` 块只能跟一个 `Type`。混类型要拆成多个 `Claim`。

**Q：文件写入怎么只剩最后一行？**
A：`Write` 是整份覆盖。一个虚拟文件就是一段文本，想拼内容先用 `&` 拼好再写。

**Q：循环停不下来 / 报步数超限？**
A：默认档上限 1,200,000 步（顶栏 ⏱ 可放宽）。检查 `While` / `Repeat` 的出口、`Break` 是否落在了内层、`By` 是否写反（递减要配负的 `By`）。

**Q：运行按钮点了没反应？**
A：先看输出页签有没有错误条；再看是不是只写了 `Buildenvironment` 没写 `Start`（`Buildenvironment` 本身不执行）。

**Q：转译到 Python 后画不出图？**
A：设计如此。只有 JavaScript 目标带真图形运行时；其余四种一跑到图形调用就报错（`… 在当前目标语言下没有实现…请把目标切到 JavaScript`），v2.4.0 起不再静默返回 0。要在浏览器里看画面，请把目标切到 JavaScript 点「运行 JS」。

**Q：换台电脑还要重新配吗？**
A：不用。单个 HTML 带走即可，导出的 `.encl` 也是纯文本。

---

## 12. 已知限制

- **Rust 目标未实现**（无函数重载、值模型要 trait 化 + `Rc<RefCell<>>`，需要单独一轮）。Java（class 55 = Java 11）与 C#（.NET 8）已真编译真跑并纳入门禁；没有 JDK / dotnet 的机器上这两关标 SKIP。Java（class 55 = Java 11）与 C#（.NET 8）已真编译真跑并纳入门禁；没有 JDK / dotnet 的机器上这两关标 SKIP。
- 图形 / 音频 / 交互 / 字体只在 JavaScript 目标真跑；Python / C++ / Java / C# 遇到这些调用会**当场报错**（v2.4.0 起不再静默返回 0），转译时也会给出带行号的诊断。
- 数组定长，没有动态增删；没有字典 / 集合（用数组 + 具名字段模拟）。
- **没有大整数**：`<num>`/`<int>` 只精确到 2^53，`Fact`/`Perm`/`Comb` 越界直接报错（不会静默失真，也不会像 Python 那样给精确大数）。
- 分享链接受 URL 长度限制，长程序会被截断，长代码请用导出。
- **错误文案英文化是「模板表覆盖」**：英文界面下，报错经 `window.EN_ERR` 把常见文案（含 `[语义错误] 第 N 行` 这类前缀）换成英文；表里没收录的条目会回落成中文，看到中文错误即表示该条尚未收录。
- **递归默认上限 2000 层**、单次运行默认 **120 万步**（均随档位联动）；都不建议靠调大上限解决。
- **虚拟盘文件名（不含目录）全局唯一**：两个同名文件不能分别放在不同目录（v2.4.0 起在建的时候就报错）。唯一例外是 `Copy`——它会造出同名副本，此后裸名引用必须写完整路径。
- 虚拟文件系统只在单次运行内存里，不落盘（导出 zip 时会一起打包）。
- 分发包里同时带 `截图/`（16 张当前界面图）与 `归档/`（5 组历史产物，含 v1.4.3 编译器、v1.1.0 转译器、v2.0–2.3 快照），拿到 zip 就是完整档案，不必再找别的来源。

---

## 附录 A · 全部函数签名

> 144 个库函数 + 11 个内置调用，从工作台 v2.4.5 源码直接导出（`?` 表示可选参数，参数按顺序传）。

### 图形 #Engraphics

| 签名 |
|---|
| `Angle(—)` |
| `Back(d:real)` |
| `CanvasH(—)` |
| `CanvasW(—)` |
| `ChangeColor(s:closedshape, c:str)` |
| `ChangeWidth(s:closedshape, w:real)` |
| `Circle(r:real)` |
| `Clear(—)` |
| `Dot(r:real)` |
| `Draw(s:closedshape)` |
| `Empty(s:closedshape)` |
| `Fill(s:closedshape)` |
| `FontFamily(—)` |
| `FontStyleOf(—)` |
| `Forward(d:real)` |
| `GoTo(x:real, y:real)` |
| `Hole(a:closedshape, b:closedshape)` |
| `Home(—)` |
| `Intersect(a:closedshape, b:closedshape)` |
| `Left(a:real)` |
| `Move(s:closedshape, dx:real, dy:real)` |
| `PenDown(—)` |
| `PenUp(—)` |
| `PosX(—)` |
| `PosY(—)` |
| `ResetFont(—)` |
| `Right(a:real)` |
| `Rotate(s:closedshape, deg:real)` |
| `Scale(s:closedshape, k:real)` |
| `SetColor(c:str)` |
| `SetFont(f:font)` |
| `SetFontStyle(style:str)` |
| `SetTextAlign(a:str)` |
| `SetTextSize(n:real)` |
| `SetWidth(w:real)` |
| `Text(s:str)` |
| `TextAt(x:real, y:real, s:str)` |
| `TextSize(—)` |
| `TextWidth(s:str)` |
| `Union(a:closedshape, b:closedshape)` |

### 交互与游戏 #Engames

| 签名 |
|---|
| `AnyKey(—)` |
| `Ask(prompt:str, x:real, y:real)` |
| `AskText(prompt:str)` |
| `Button(id:str, x:real, y:real, w:real, h:real, label:str)` |
| `ButtonClicked(id:str)` |
| `ButtonHeld(id:str)` |
| `Clamp(x:real, lo:real, hi:real)` |
| `Dist(x1:real, y1:real, x2:real, y2:real)` |
| `Frames(n:real)` |
| `Hit(a:closedshape, b:closedshape)` |
| `Hud(x:real, y:real, text:str)` |
| `HudClear(—)` |
| `HudColor(c:str)` |
| `Key(k:str)` |
| `KeyHit(k:str)` |
| `Knob(id:str, x:real, y:real, r:real, min:real, max:real, value:real)` |
| `KnobSet(id:str, value:real)` |
| `KnobValue(id:str)` |
| `LastKey(—)` |
| `Lerp(a:real, b:real, t:real)` |
| `MouseDown(—)` |
| `MouseX(—)` |
| `MouseY(—)` |
| `Now(—)` |
| `RandInt(a:real, b:real)` |
| `Scoreboard(label:str, value:any)` |
| `ScoreboardClear(—)` |
| `Sign(x:real)` |
| `Sleep(ms:real)` |
| `Slider(id:str, x:real, y:real, w:real, min:real, max:real, value:real)` |
| `SliderSet(id:str, value:real)` |
| `SliderValue(id:str)` |
| `WidgetClear(—)` |
| `WidgetSet(id:str, value:real)` |
| `WidgetValue(id:str)` |

### 音乐 #Enmusic

| 签名 |
|---|
| `Beat(n:real)` |
| `Chord(notes:str, dur:real)` |
| `Melody(notes:str, dur:real)` |
| `Note(n:str, dur:real)` |
| `Rest(dur:real)` |
| `SetTempo(bpm:real)` |
| `SetVolume(v:real)` |
| `SetWave(w:str)` |
| `StopAll(—)` |
| `Tempo(—)` |
| `Tone(freq:real, dur:real)` |

### 字体 #Enfonts

| 签名 |
|---|
| `Bold(f:font)` |
| `FontFamilyOf(f:font)` |
| `Fonts(—)` |
| `FontStyle(f:font, style:str)` |
| `HasFont(name:str)` |
| `IsBold(f:font)` |
| `IsItalic(f:font)` |
| `Italic(f:font)` |

### 虚拟文件 #Enfile

| 签名 |
|---|
| `Drives(—)` |
| `EnDrive(—)` |
| `Exists(path:str)` |
| `FileCount(—)` |
| `Folders(path:str)` |
| `IsFolder(path:str)` |
| `List(path:str)` |
| `Size(path:str)` |

### 数学 #Enmaths

| 签名 |
|---|
| `Abs(a:real)` |
| `ArcCos(a:real)` |
| `ArcSin(a:real)` |
| `ArcTan(a:real)` |
| `ArcTan2(y:real, x:real)` |
| `Ceil(a:real)` |
| `Comb(n:real, k:real)` |
| `Cos(a:real)` |
| `Cosh(a:real)` |
| `CosR(a:real)` |
| `Cot(a:real)` |
| `Coth(a:real)` |
| `Csc(a:real)` |
| `Deg(rad:real)` |
| `E(—)` |
| `Exp(x:real)` |
| `Fact(n:real)` |
| `Factorial(n:real)` |
| `Floor(a:real)` |
| `Gcd(a:real, b:real)` |
| `Hypot(a:real, b:real)` |
| `Lcm(a:real, b:real)` |
| `Ln(x:real)` |
| `Log(x:real)` |
| `Log2(x:real)` |
| `Max(a:real, b:real)` |
| `Min(a:real, b:real)` |
| `Perm(n:real, k:real)` |
| `Pi(—)` |
| `Pow(a:real, b:real)` |
| `Rad(deg:real)` |
| `Root(a:real)` |
| `Sec(a:real)` |
| `Sin(a:real)` |
| `Sinh(a:real)` |
| `SinR(a:real)` |
| `Sqrt(a:real)` |
| `Tan(a:real)` |
| `Tanh(a:real)` |
| `TanR(a:real)` |
| `Tau(—)` |
| `Trunc(a:real)` |

### 全局函数（不需 Load，人工维护，已实测）

| 签名 | 说明 |
|---|---|
| `Def(x)` | 容器深度 <int> |
| `Div(a:int, b:int)` | 整数除；Div(7,2)=3（不是运算符） |
| `Len(x)` | str/array 长度；Len("Hello")=5 |
| `Mod(a:int, b:int)` | 取余；Mod(7,2)=1（不是运算符） |
| `Num(s:str)` | 串转数 |
| `Rand(a, b, digits:int)` | digits=小数位 0–12，不是种子，不可复现 |
| `Round(x:real, d?:int)` | 四舍五入到 d 位 |
| `RoundDown(x:real, d?:int)` | 向下取到 d 位 |
| `RoundUp(x:real, d?:int)` | 向上取到 d 位 |
| `Str(x)` | 数转串 |
| `Cut<T>(源, 起始:int, 长度:int)` | 通用切片，必须带类型参数，起始 1 基；Cut<str>("Hello",2,1)="e" |

---

## 附录 B · 语句型命令（不是函数，不加括号）

| 语句 | 写法 |
|---|---|
| 环境 | `Buildenvironment[Name]`（顶层，不缩进） |
| 入口 | `Start[Name]` … `End[Name]`；`Start[Name] If Called` 惰性入口 |
| 导入函数 | `Import fact From [Tools]` |
| 装库 | `Load #Engames To [Main]` |
| 声明 | `Claim a, b` + 下一层 `Type <int>` / `Structure (...)` / `Returntype <int>` |
| 常量 | `Const Pi Is 3.14159` |
| 赋值 | `a Is 3` |
| 分支 | `If` / `Else` |
| 循环 | `For i Is a To b By c`、`For … Til …`、`While`、`Repeat … Until`、`Repeat … Forever` |
| 跳转 | `Break` / `Continue` / `Exit`（仅循环内） |
| 输出 | `Print a, b, nxtl`、`Print "s" By f` |
| 输入 | `Enter x` |
| 文件块 | `Openfile [名] From [路径]` … `Endfile [名]` |
| 文件语句 | `Write "内容" To [路径]`、`Read var From [路径]`、`CreateFolder [名] To [路径]`、`CreateFile`、`Move`、`Copy`、`Delete … From`、`Rename … To` + 子句 `Ifclash` 后接 `Replace` 或 `Remain` |
| 字体 | `Import [x.ttf] To f` |
| 返回 | `Return expr` |

---

## 附录 C · 内置示例清单

**编译器 18 个**（`▼ 示例`）

| 组 | 名称 | 覆盖 |
|---|---|---|
| 基础语法 | 01 起步：变量与输出 | 环境 / Claim / Type / Const / Print / `&` |
| 基础语法 | 02 类型与运算 | int·real·bool·str·char、比较、And/Or/Not、Div/Mod、乘方 |
| 基础语法 | 03 分支与循环 | If/Else、For To/Til、While、Repeat Until、Continue、嵌套 Break |
| 基础语法 | 04 函数与递归 | func、Structure、Returntype、Return、阶乘 / fib / gcd |
| 基础语法 | 05 数组 | 字面量、具名 Structure、`:0;2` 二维、遍历、值语义深拷贝 |
| Engraphics 绘图 | 06 海龟：五角星与螺旋 | Forward/Right/GoTo/PenUp/PenDown/SetColor/SetWidth/Dot/CanvasW |
| Engraphics 绘图 | 07 形状与变换 | closedshape 录制、Fill/Draw、Move/Scale/Rotate、Union/Intersect/Hole |
| Engraphics 绘图 | 08 文字与排版 | Text/TextAt/SetTextSize/SetTextAlign/TextWidth |
| Engames 游戏 | 09 键鼠与帧 | Key/KeyHit/MouseX/MouseY/Frames、实时循环与 HUD |
| Engames 游戏 | 10 画布控件 | Slider / Knob / Button / Ask，控件值驱动音量与音高 |
| Engames 游戏 | 11 接球小游戏 | ← → 移动挡板、Rand、Clamp、Dist、计分与帧循环 |
| Enmusic 音频 | 12 音阶、和弦与节拍 | Note/Tone/Chord/Melody/Rest、SetWave、SetTempo |
| Enmusic 音频 | 13 钢琴（Engraphics 绘制） | 黑白琴键 + 键盘映射 + 正弦波 + 音量滑块 |
| Enmaths 数学 | 14 三角函数与曲线 | 三角/反三角、对数与指数，画 sin/cos 曲线 |
| Enmaths 数学 | 15 组合、阶乘与统计 | Log/Perm/Comb/Gcd/Lcm，数组求均值与方差 |
| Enfonts 字体 | 16 字体与粗斜体 | Import 字体、Print By、SetFont、Bold/Italic |
| Enfile 文件系统 | 17 虚拟文件系统 | C:/D: 目录树、建/移/复/删/改名、Ifclash、`**` 通配、`{i}` 插值 |
| 综合实战 | 18 全功能：成绩小工具 | 跨环境 Import、递归、数组、Enter 输入、虚拟文件 |

**转译器 6 个**（`Load a sample...`）

| 序号 | 名称 | 备注 |
|---|---|---|
| 01 | 起步：变量与输出 | 五语言全通过 |
| 02 | 类型与运算 | 五语言全通过 |
| 03 | 循环与数组 | 五语言全通过 |
| 04 | 函数与递归 | 五语言全通过 |
| 05 | 虚拟文件系统 | 五语言全通过 |
| 06 | 图形：也能转译（JS 真跑） | JS 真跑；其余四语言保留调用 + 带行号警告，运行到该调用报错 |

---

## 附录 D · 版本

| 版本 | 主要变化 |
|---|---|
| **2.4.4** | 按《独立审查报告-v2.4.3》修 E1–E8（不动语法，只让五端真正一致）：**字符串关系比较**在 C++/Java/C# 改走运行时 `acmp` 做词法比较（此前直接发裸 `<`，三端都编不过）；**`Mod` 负数**在 Java/C# 统一成截断取余（此前是 floor 取模，`Mod(-7,2)` 给出 `1`）；**C++ `Num(字面量)`** 补 `num_(const char*)` 重载消掉重载二义；**C++ 返回 `<array>` 的函数**按 `rt::Arr` 提升声明（此前被降级成 `any` → `Value`/`Arr` 不匹配）；**数组写越界**在 JS/Python 改为报错（此前静默扩容，写丢也无声）；**C# `Cut`** 修 `Substring` 把结束下标当长度（`Cut<str>("abcdef",2,3)` 曾给 `bcde`）；**函数体内 `Claim` 后赋值**不再被误判「变量还没有声明」并中止；越界文案五端 + 解释器统一为 `下标 N 越界（长度 M）`；错误路径页脚改标 `[程序结束 · 出错中断 · 共 N 步]`；`xcheck` 26 → **31 组全绿**（新增 `X28`–`X32`，对应 E1–E5）。 |
| **2.4.3** | 按 v2.4.2 复验报告修 N1–N4（不动语法，只让五端与解释器对齐）：**「运行 JS」错误路径撤掉 5 秒看门狗并走统一终点 `finish()`**（此前报错后仍被当成死循环，输出 `[超时]` 并摘画框）；**画框里的 `RT.err` 改成「postMessage → 造 Error → 带标记抛出」**，外壳 catch 去重，`RT.crash` 只 post 不再抛（此前 `For … By 0` 报完错还继续打印 `after`）；**`<any>` 的运行期检查在 JS / Python / C++ / Java / C# 五端落地**（新增 `vname` / `numq` / `numarg` / `aop` / `acmp`，C++ 用 `tov()` 模板、Java / C# 用 `Object` + `toVal()` 归一化），此前 JS 静默算 `TRUE` / `1x` / `NaN`、Python 抛裸 `Traceback`、Java / C# 直接编译失败；**整个函数都没 `Claim` 过就直接赋值**（如顶层 `x Is 5`）改为五端同解释器一句「变量 “x” 还没有声明（先用 Claim 声明）」并中止（此前五端静默建变量），形参不算未声明；收尾口径统一为「成功与报错都收尾，运行 JS 那行说明这不是步数统计」；新增 `X24`–`X27` 四组跨端用例（**xcheck 22 → 26 组全绿**，含 Java / C# 22 组），`ui_smoke.py` 加到 6 项（错误路径等满 7 秒断言无 `[超时]`、`By 0` 后不许打印 `after`）；文档层清掉 9 条残留矛盾（`SKILL.md` 版本位、`references/` 重导、`AGENTS.md` 字节与文件数、谱系交叉引用、指南重复行与截图张数、`README` 的 `ui_smoke` 描述、示例 06 注释、About 里 C# 命令 `mcs`→`dotnet`、`superseded` 补 2.4.1 / 2.4.2）。 |
| **2.4.2** | 按 v2.4.1 复验报告（H1–H6）修缺陷，不动语法：**「运行 JS」改成在页面内隔离画框（iframe srcdoc，有真 document）里跑**，图形 / 音频 / 交互 / 字体真的出画面（此前 Worker 里 `RT.g` 退化成空实现，只给一句提示），5 秒看门狗超时摘画框且不误杀下一次运行；解释器的 `Read` / `Write` / `Openfile` 裸名改为与生成端同一套「全盘唯一」解析，`Copy` 造出同名副本后报歧义而不是静默落到 `C:/name`；跨类型算子（`+ - * / ^ < > <= >=`）与数值内建（`Round` … `Dist`）在**转译期**就拒，五端文案逐字一致，`Fact` 负数、`/` 除零文案统一；`List` / `Folders` 排序五端一致；解释器反向运行补 `[程序结束 · 共 N 步]`，运行 JS 如实标注「步数未统计」（不伪造步数）；`xcheck` 从 18 组扩到 **22 组**（新增 `X20` 未执行分支 `Claim` 默认值、`X21` 裸名歧义、`X22` 跨类型算子、`X23` `Fact` 负数，后两组以「五端都在转译期拒绝」判 OK）；`ui_smoke.py` 加到 5 项（含「运行 JS 必须出画布」「错误路径不许放假 footer」）；文档口径同步（About 与示例 06 不再说「只留提示并跳过」、`Claim` 提升与 `Copy` 例外写清、`errors.md` 纠正误诊）。 |
| 2.4.1 | 承接 2.4.0 的语义，只修缺陷、不加语法：Java 目标此前**根本编译不过**（运行时混进 C# 的 `Math.Abs/Min/Truncate`，已改 Java 名并统一编到 class 55 = Java 11）；Java / C# 的 `err()` 只冲系统流不冲自己的输出缓冲（报错前打印的内容会丢，已改为先 `flush()`）；C# / Java 的 `eq` 兜底重载让 `1 = "1"` 误判为真（新增 `kindOf` 先比类型种类）。`xcheck` 从 16 组扩到 **18 组**并把 Java / C# 拉进「真编译 → 真跑 → 与解释器逐字比」，新增 `X18`（图形数值格式）、`X19`（`Tempo` 默认 60 与 `SetTempo(≤0)` 报错）；`verify.sh` 增加「有 JDK / dotnet 就必须编过」两关；分发包纳入 `截图/` 与 `归档/`。 |
| **2.4.0** | 修完独立审查报告 R1–R12（S1–S5），再按 v2.4.0 验收报告补齐：运行 JS 无输出、Python `For…Til` 越界、`PosX/PosY` 只有解释器有、`Factorial` 与 `Fact` 精度不等价、虚拟盘「全局唯一」被 `Copy/Rename` 绕过、未执行分支的 `Claim` 五端不一致、错误路径缺 footer、诊断行号恒 0、`verify.sh` 无拦截力。语义收敛：`Print` 里的 `By`、`=` 跨类型恒假、函数作用域、赋值建局部、数组按值传、`Return` 按返回类型转换、`<num>`（`<int>` 别名）精确到 2^53、`For` 收尾停在最后一个有效值、`^` 右负号、递归上限 2000、虚拟盘文件名全局唯一、非 JS 目标的图形/音频/交互/字体调用改为运行期报错、real 打印统一科学计数规则；新增 `Claim` 函数级提升、`Copy` 作为全局唯一性的文档化例外、`SetTempo` 默认 60。工程侧：`xcheck.js` 跨目标真跑比对（**18 组、五端全绿**，Java 与 C# 也真编译真跑）、`baseline.js` 十八示例基线、`ctlcheck.js` 控制流门禁、`ui_smoke.py` 界面烟雾、字体换 WOFF2（1.43 MB → 0.84 MB）、英文界面的错误文案走 `EN_ERR` 模板表。补这一轮时还揪出三处只有真编译才暴露的缺陷：Java 运行时混进了 C# 的 `Math.Abs/Min/Truncate`（Java 目标根本编不过）、Java 与 C# 的 `err()` 只冲系统流不冲自己的输出缓冲（报错前的输出会丢）、C#/Java 的 `eq` 兜底重载对「数字 vs 字符串」返回真（`1 = "1"` 误判成立）。 |
| 2.3.0 | 转译器扩到五种目标语言（+ Java、C#）、图形/音频/交互/字体可转译（JS 真跑）、反向与往返/自检、源码区行号高亮、**中/EN 双语界面**、示例 06 改名 |
| 2.2.0 | 七项 UI 修复（示例菜单打不开、白底徽标文字、1280px 顶栏遮挡等） |
| 2.1.0 | 控件读值闭环补齐（`SliderValue` 等）、黑 / 白配色 |
| 2.0.0 | 双向转译器 + 批量自检 + 诊断跳行 |
