# Enclavis 语法与硬规则（已按 v2.4.3 实测；语义在 v2.4.0 收敛，v2.4.3 五端复核）

> v2.3.0 的条目曾在 v2.3.0 工作台里跑过，v2.4.3 已逐条复核并补测新增语义（Java / C# 也真编译真跑）（PosX/PosY、`=` 跨类型、`By` 可省、数组 clone、Claim 提升、虚拟盘全局唯一）；凡与旧笔记冲突，以本文件与 `api/signatures.md`（脚本从当前 HTML 导出）为准。
> 每条模板后面的「逐字输出 + 步数」都是实测值，可直接当回归基线。

## 1. 骨架

```
Buildenvironment[Main]        // 可省；只有 Import / 多环境才必须
Start[Main]
	...
End[Main]
```

`Start[Main]` 可以不带 `Buildenvironment`。`Start[X] If Called` 是惰性入口，只在第一次 `Import … From [X]` 时装配一次。
运行入口 = **第一个不带 `If Called` 的 `Start`**；全带 `If Called` 会报「找不到可执行的入口」。

## 2. 硬规则（违反即报错）

1. **缩进即作用域**：同层必须列对齐。Tab / 空格可混用（按列对齐即可）。
2. **只有 `Start` 配 `End[x]`**；`If/For/While/Repeat/Claim` 一律没有 `EndIf/Next/Wend/EndClaim`。
3. `Is` 是赋值；`=` `<>` `>` `<` `>=` `<=` 是比较；`+ - * / ^` 只做数值运算；字符串拼接用 `&`。（`=` / `<>` 跨类型恒为 FALSE / TRUE，与五端运行时一致；`<` `>` `<=` `>=` 跨类型报类型错误。）
4. 先 `Claim` 后使用；`Type <t>` / `Structure (…)` / `Returntype <t>` 都比 `Claim` 深一层。**整个函数里都没 `Claim` 过就直接赋值**（如 `Start[Main]` 里写 `x Is 5`）→ `变量 “x” 还没有声明（先用 Claim 声明）`，v2.4.3 起五个转译目标与解释器同文案中止（形参不算未声明）。**作用域是「函数作用域」**（v2.4.0 起）：`If` / `While` / `For` 的块**不另建作用域**，块里 `Claim` 的变量出块照样可见；反过来，**函数体内给函数外的变量赋值不会改外部**，而是新建一个同名局部——要把值带出去就 `Return` 它，在外面接手赋值。C++ / Java / C# 的块是真作用域，转译器会把这些声明提到函数首，五端结果一致。
5. **`Claim a, b` 后面只能跟一个 `Type`**，混类型必须拆成多个 `Claim` 块。
6. 库函数必须先 `Load #库 To [环境]`，且 `Load` 只能放在 `Start` 后第一层（不能进循环 / `If`）。
7. 虚拟盘只有 `C:` / `D:`，**没有「当前目录」**：路径要写全（`C://a/x.txt`）。**文件 / 文件夹名（不含目录）全局唯一**：`CreateFile` / `CreateFolder` / `Rename` 在创建的那一刻就报重名错误，不同目录也不能同名。唯一例外是 `Copy`（按定义要造同名副本），复制后用裸名引用会报「有 N 个同名项…，请写完整路径」。
8. `Read` 的目标变量必须先 `Claim`；块内读写要在 `Openfile … Endfile` 之间；`Openfile … From [路径]` **要求文件已存在**，没有就先 `CreateFile`。
9. 交互 / 动画循环每轮 `Frames(1)`，否则一帧到底不刷新；纯计算循环不要加。
10. 默认档单次运行步数上限 **1,200,000**（顶栏 ⏱ 可切 12 万 / 120 万 / 500 万 / 关闭限制；报错文案里的数字随档位显示），超过报 `执行步数超过上限 <档位值>`。
11. 字符串**不能下标**：`Cut<str>(s, 起始(1 基), 长度)`；数组 0 起下标且**定长**。
12. `For` 的 `By` **可以省略，省略等价 `By 1`**（v2.4.0 实测）；显式写更易读。`Break/Continue/Exit` 只能在循环里，不能跨函数。
13. 递归深度默认上限 **2000** 层（随档位联动；v2.4.0 从 120 提到 2000），超过报 `调用层数过深（递归超过 <档位值> 层）`。
14. 虚拟盘的**文件名（不含目录）全局唯一**（v2.4.0 起）：`CreateFile` / `CreateFolder` 在建的时候就查重。

## 3. 被写错的「禁令」与「必须」（v2.3.0 实测，v2.4.0 复核）

| 别信 / 别写 | 事实 |
|---|---|
| `Not x` 不能用 | 合法，`If Not ok` 正常 |
| `Print("x")` 不能加括号 | 合法 |
| Tab 与空格不能混用 | 按列对齐即可混用 |
| `Start` 必须配 `Buildenvironment` | 不必需 |
| 字符串拼接必须 `Str()` | **不必须**：`"n=" & 7 & " / " & 1.5` → `n=7 / 1.5`，`&` 自动转换；`Str()` 只用于显式控制 |
| `Const Pi IS 3.14` 大小写必须对 | `IS` 全大写也合法 |
| 函数名必须首字母大写 | 关键字与**函数名**大小写都不敏感（`Roundup` = `RoundUp` 实测等价）；**变量名区分大小写** |
| 有 `Int()` / `Real()` 转换函数 | **不存在**，会报 `未定义的函数 “Int”`。实数转整数用 `Round(x, 0)`，取整方向用 `Floor/Ceil/Trunc`（需 `Load #Enmaths`） |
| `Ask` 只要 1 个参数 | `Ask(提示, x, y)` 共 3 个；无坐标版本是 `AskText(提示)` |
| `Rand` 第三参是种子 | 是**小数位 0–12**，结果不可复现 |
| `Div`/`Mod` 是中缀运算符 | 是函数：`Div(7,2)`、`Mod(7,2)` |
| `Circle` 是 `Circle(x,y,r)` | `Circle(r)` 只有半径；要挪位置先 `GoTo(x,y)` |

## 4. 语句清单（不是函数，不加括号）

```
Load #lib To [Env]        Claim x / Type <t>        Const x Is v
Print a, b, nxtl          Print "s" By f            Enter var
Import f From [Env]       Import [x.ttf] To f       Return expr
CreateFolder [n] To [p]   CreateFile [n] To [p]     Openfile [n] From [p]
Move [n] To [p]           Copy [n] To [p]           Rename [old] To [new]
Delete [n] From [p]       Endfile [n]               Write v To [n]
Read var From [n]         Ifclash Replace|Remain
Buildenvironment[Env]     Start[E] / End[E]         Start[E] If Called
Break / Continue / Exit   For … To/Til … By …       While / Repeat…Until / Repeat…Forever
```

`Ifclash` 写在文件命令的**下一行、再深一层**。

## 5. 类型、字符串与打印

| 主题 | 事实 |
|---|---|
| 字符串下标 | **不支持**；用 `Cut<str>(s, 起始(1 基), 长度)` / `Len(s)` |
| 字符串连接 | `&`（自动转换数字）；`+` 只做数值加 |
| 数组 | 字面量 `[1,2,3]`，下标 **0 起**，`Len()` 取长，**定长**，赋值/传参/`Return` 都是**深拷贝**（五个目标语言在调用与 `Return` 处 `clone`，v2.4.0 实测） |
| 具名字段 | `Structure (math <real>)` → `s["math"]`；**`s.math` 报「无法识别的字符 “.”」** |
| 二维 | `Structure (<int>:0;2, <int>:0;2)` = 3×3（上下界都含）；列数 `Len(grid[0])` |
| real 打印 | **统一规则（v2.4.0 五端一致）**：`|x| >= 1e15` 或 `0 < |x| < 1e-6` 用科学计数（尾数去尾零，如 `1e+25`、`1.5e-7`、`1e-7`）；其余整数值打全整数、非整数最多 6 位小数去尾零：`1.0`→`1`，`257/3`→`85.666667`，`10/4`→`2.5` |
| 定点位数 | `Round(x, 2)` → `1.00`（会保留补零）；`Round(2.005,2)` → `2.01` |
| 转换 | `Str(x)` 数转串、`Num(s)` 串转数、`Def(x)` 容器深度；**没有 `Int`/`Real`** |
| 角度 | 三角吃度：`Sin(30)=0.5`；带 `R` 吃弧度；反三角返度 |
| 整数除 | `7/2 = 3.5`（`/` 是浮点除）；整除 `Div(7,2)=3`，取余 `Mod(7,2)=1` |
| 整数精度 | `<num>` 是正式名，`<int>` 是它的别名：**只精确到 2^53 = 9007199254740992**；`Fact`/`Perm`/`Comb` 超过这个数直接报 `超出精确整数范围`，不再静默失真（v2.4.0 实测） |

**`By` 只表示字体子句，且必须写在整条 `Print` 末尾**：`Print 内容, nxtl By 字体变量`。
字符串字面量里的 `By` 不参与判定 —— `Print "Hoist By Their Own Petard", nxtl` 正常输出（v2.4.0 修）。
只有把 `By 标识符` 写在字符串**外面**、又不在末尾时，才会报 `Print 的字体写法是：…`。

**`Exit` 与 `Break`、`Factorial` 与 `Fact` 是同一件事（v2.4.0 起给出迁移提示）**：`Exit` 生成的代码与 `Break` 完全相同，`Factorial(n)` 与 `Fact(n)` 完全相同。转译器会在诊断里提示改用 `Break` / `Fact`（人读的说明里把两者列为「同义写法」），行为一律不变。

## 6. 循环与分支

```
For i Is 0 To 9 By 1        // 闭区间 0..9
For i Is 0 Til 9 By 1       // 开区间 0..8
For i Is 5 To 1 By -1       // 倒序 5..1
While cond
Repeat
	...
Until cond
Repeat
	...
	If k >= 3
		Exit
Forever
If c
	...
Else
	If c2
		...
```

**循环变量收尾值（v2.4.0 五端一致）**：`For` 跑完后循环变量停在**最后一个有效值**，不是 `终值 + 步长`。`For i Is 0 To 2 By 1` 结束后 `i = 2`；`For i Is 0 Til 2` 结束后 `i = 1`；一次都没跑（起点已越界）时变量保持原值。用 `Break/Exit` 提前跳出时也停在当前有效值。转译后的 JS / Python / C++ / Java / C# 与解释器逐字一致。

**`To` 与 `Til` 的区别**：`To n` 含 `n`（闭区间），`Til n` 不含 `n`（开区间）。
省略 `By` 等价 `By 1`，起点不会被跳过 —— `For i Is 0 Til 3` 实测输出 `0 1 2`（v2.4.0 回归用例锁住）。
`^` 右侧可以写负号：`2 ^ -1 = 0.5`（v2.4.0 修，此前报「表达式不完整」）；`^` 仍是右结合，`2 ^ 3 ^ 2 = 512`。
旧文档曾把「省略 `By` 跳过起点」写成陷阱，那是 v2.3.0 之前的现象，现已不存在。

## 7. 八段可直接改的模板（含实测输出）

### 7.1 基础：变量 / 常量 / 拼接（5 步）

```
Start[Main]
	Claim n
		Type <int>
	Const Pi Is 3.14159
	n Is 7
	Print "n=", n, " pi=", Pi, nxtl
	Print "拼接: " & n & "/" & Pi, nxtl
End[Main]
```

逐字输出：

```
n=7 pi=3.14159
拼接: 7/3.14159

[程序结束 · 共 5 步]
```

### 7.2 函数 + 递归（15 步，含数组打印）

```
Buildenvironment[Main]
Start[Main]
	Claim fact
		Type <func>
		Structure (n <int>)
		Returntype <int>
		If n <= 1
			Return 1
		Return n * fact(n - 1)

	Claim a
		Type <array>
	a Is [10, 20, 30]
	Print "fact(5)=", fact(5), nxtl
	Print "a=", a, " Len=", Len(a), nxtl
End[Main]
```

逐字输出：

```
fact(5)=120
a=[10, 20, 30] Len=3

[程序结束 · 共 15 步]
```

### 7.3 数组与统计（混合类型 → 分开 `Claim`）

```
Start[Main]
	Claim s
		Type <array>
	Claim i, sum
		Type <int>
	s Is [88, 74, 95]
	sum Is 0
	For i Is 0 Til Len(s) By 1
		sum Is sum + s[i]
	Print "合计=", sum, " 平均=", sum / Len(s), nxtl
End[Main]
```

逐字输出：`合计=257 平均=85.666667` + `[程序结束 · 共 9 步]`（`Til` 开区间，末端 `9` 不执行）。

### 7.4 图形：画正方形并读画布信息（13 步）

```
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

逐字输出：`画布 640x480  朝向 360 度` + `[程序结束 · 共 13 步]`

### 7.5 画图的五个坑（v2.2.0 起实测，v2.4.0 仍成立）

1. **形状只能在 `Claim … Type <closedshape>` 块内画**。块外画不进任何形状；`Fill(空形状)` 报 `Fill 的 closedshape 是空的（声明块里没画东西）`。
2. **`GoTo` 在笔落下时会画线段**，且画笔默认落下。画新图形前先 `PenUp()` → `GoTo(起点)` → `PenDown()`。
3. **文字必须写在 `Claim` 块外（语句级）**：`SetTextSize/SetTextAlign/SetColor` + `TextAt(x,y,"…")`；写进 `Claim` 块里不会有显示也不报错。
4. **`Dot(r)` 只能配 `Draw`**（`Fill` 认不出）；实心圆点更稳的是 `PenUp()` + `GoTo(cx,cy)` + `Circle(r)` + `Fill(形状)`。
5. 收尾把海龟指针移出画面：`PenUp()` + `GoTo(680, 520)`（画布 640×480）。

`GoTo` 用**画布绝对坐标**（原点左上、y 向下）；`Forward/Right` 才是海龟相对运动。`Angle()` 不归一化：转四个 90° 后是 `360`（图形数值与 JS 一致，v2.4.0 起不再打成 `360.0`）。

### 7.6 控件 + 帧循环（4 步，只建控件与读值）

```
Buildenvironment[Main]
Start[Main]
	Load #Engames To [Main]
	Slider("vol", 40, 300, 160, 0, 100, 40)
	Knob("pitch", 560, 300, 30, 800, 1400, 900)
	Print "滑块=", SliderValue("vol"), "  旋钮=", KnobValue("pitch"), nxtl
End[Main]
```

逐字输出：`滑块=40  旋钮=900` + `[程序结束 · 共 4 步]`

参数顺序：`Slider(id,x,y,w,min,max,value)`、`Knob(id,x,y,r,min,max,value)`、`Button(id,x,y,w,h,label)`。
**建完必须读值**（`SliderValue/KnobValue/WidgetValue/ButtonClicked/ButtonHeld`）。动画循环每轮 `Frames(1)`。

### 7.7 虚拟文件读写（8 步）

```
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
End[Main]
```

逐字输出：`读回：第一行` + `[程序结束 · 共 8 步]`

**文件名（不含目录）全局唯一（v2.4.0 起强约束）**：`CreateFile` / `CreateFolder` 在建的这一刻就查重，同名的文件或文件夹已经存在于**任何**目录都会立刻报 `“x” 已经存在：虚拟盘要求文件名（不含目录）全局唯一，请换个名字`。这样裸名字（不带 `/` 的名字）平时只对应一个条目。**唯一例外是 `Copy`**：按定义它就要造同名副本，复制之后裸名就有多个候选，读 / 写 / 打开都会报「“x.txt” 有 2 个同名项…请写完整路径」。要放两个同名文件，请改名而不是分目录。

**写入语义（易错）**：`Write` 是**整份覆盖**——一个虚拟文件就是一段文本，连写两次只留最后一次（实测 `Size=1`）；文件只有一行时连读两次会拿到同一行。想拼内容先用 `&` 拼好再写。

### 7.8 音频与数学（5 步）

```
Start[Main]
	Load #Enmusic To [Main]
	SetVolume(0.2)
	SetTempo(120)
	Print "Tempo=", Tempo(), " Beat(1)=", Beat(1), nxtl
	Note(60, 0.25)
End[Main]
```

逐字输出：`Tempo=120 Beat(1)=0.5` + `[程序结束 · 共 5 步]`。不设 `SetTempo` 时 `Tempo()` 默认 **60**（五端一致）；`SetTempo(≤0)` 报 `SetTempo 的 bpm 必须大于 0`。；`Sin(30)=0.5`、`Sqrt(2)=1.414214`、`Pi()=3.141593`。

## 8. 库速查（装载即用，详见 `signatures.md`）

| 库 | 关键入口 |
|---|---|
| `#Engraphics` | 海龟 `Forward/Back/Left/Right/GoTo/PenUp/PenDown/Dot/SetWidth/SetColor`，位置查询 `PosX/PosY`；画布 `Clear/CanvasW/CanvasH/Angle`；文字 `Text/TextAt/SetTextSize/SetTextAlign/TextWidth`；形状 `Fill/Draw/Move/Scale/Rotate/Union/Intersect/Hole` |
| `#Engames` | `Key/KeyHit/MouseX/MouseY/AnyKey/LastKey/Frames/Sleep/Now`；控件 `Slider/Knob/Button + *Value/*Set/ButtonClicked/ButtonHeld`；`Ask/AskText`、`Scoreboard/Hud`、`Clamp/Dist/Hit/Lerp` |
| `#Enmusic` | `Note/Tone/Chord/Melody/Rest`、`SetVolume/SetWave/SetTempo/Tempo/Beat/StopAll` |
| `#Enfonts` | `Fonts/HasFont/Import [x.ttf] To f`、`Bold/Italic/FontStyleOf/FontFamilyOf` |
| `#Enfile` | `CreateFolder/CreateFile/Move/Copy/Rename/Delete`、`Openfile/Endfile/Read/Write`、`Drives/List/Folders/Exists/IsFolder/Size/FileCount` |
| `#Enmaths` | 三角（度）、`*R`（弧度）、反三角、双曲、`Log/Ln/Log2/Exp/Pow/Root/Sqrt`、`Fact/Perm/Comb`、`Abs/Floor/Ceil/Trunc/Min/Max/Gcd/Lcm/Hypot`、`Pi()/E()/Tau()`、`Rad/Deg` |

## 9. 交付前的自检清单

1. 每个 `Claim` 只跟一个 `Type`；`For` 的 `By` 可省（等价 `By 1`）。
2. `Load` 都在 `Start` 第一层；用到的库都 Load 了。
3. `Read` 的目标先 `Claim`；`Openfile … From` 的文件先 `CreateFile`。
4. 循环有出口；交互循环有 `Frames(1)`。
5. 没有 `Int()` / `Real()` / `s.field`；字体子句 `By f` 只写在 `Print` 末尾。
6. 实跑一遍，把「逐字输出 + `[程序结束 · 共 N 步]`」抄进回复。
