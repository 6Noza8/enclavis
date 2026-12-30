# Enclavis · AI 生成指南（v2.4.5）

> 给「要写 Enclavis 代码的模型」看的契约文档。人性化教程在 `Enclavis工作台-使用指南.md`，本文只写**会决定代码对错的东西**。
> v2.3.0 的条目在 v2.3.0 无头实例（Chromium + 工作台 HTML）实测过，v2.4.0 定下语义、v2.4.1 逐条复核（并把 Java / C# 拉进真编译真跑）；文中的「逐字输出 + 步数」可直接当回归基线。

**阅读顺序（别通读）**

| 你要做的事 | 读 |
|---|---|
| 马上写一段能跑的代码 | §2 硬约束 → §4 语法 → §7 库闭环 |
| 核对某个函数吃几个参数 | §8 全量签名（速查，以 `api/api_surface.json` 为准） |
| 代码报错了 | §11 错误 → 修复动作 |
| 要输出逐字预期结果 | §9 Golden 表 |
| 要转译成 JS/Py/C++/Java/C# | §12 转译器契约 |
| 交付格式 | §13 |

---

## 1. 事实底座

| 项 | 值 |
|---|---|
| 版本 | v2.4.5 |
| 解释执行 | 是（无编译期） |
| 单次运行步数上限 | 默认档 **1,200,000**（顶栏 ⏱ 四档可配，单循环与递归深度联动） |
| 库函数总数 | 144（6 个库） |
| 全局函数 | 11（不需 `Load`） |
| 画布 | 固定 640×480，原点左上，海龟初始在中心朝 +x |
| 虚拟盘 | 仅 `C:` / `D:`，无「当前目录」；文件名（不含目录）**全局唯一**，不同目录也不能同名，`CreateFile` / `CreateFolder` / `Rename` 创建即报错（`Copy` 是文档化例外） |
| 目标语言 | JavaScript / Python / C++ / Java / C#（Rust 未实现） |
| 界面语言 | 中文（默认）/ English，`EN` ↔ `中文` 切换 |

---

## 2. 硬约束（违反即报错，逐条自检）

1. **缩进即作用域**。同层必须同列，Tab 或空格皆可（可混用，但同层要落在同一列）。退回原缩进 = 结束这一层。
2. **只有 `Start[x]` 配 `End[x]`**。`If` / `For` / `While` / `Repeat` / `Claim` **没有** `EndIf` / `Next` / `Wend` / `EndClaim`。
3. `Is` 是赋值，`=` 是比较；`+` 只做数值加，**字符串拼接只能 `&`**（`&` 会自动把数字转成文本，不必先 `Str()`）。
4. 养成「先 `Claim` 后使用」的习惯（严格说 `Claim` 是函数级提升：写在后面、或写在没执行到的分支里也算声明；但读在 `Claim` 之前不报错，拿到的是类型默认值 `0`）。`Claim a, b` 只能跟**一个** `Type`；混类型必须拆成多个 `Claim` 块。`Type` 比 `Claim` 深一层。
   作用域是**函数作用域**（v2.4.0 起）：`If`/`While`/`For` 的块不另建作用域，块里 `Claim` 的变量出块仍可见；函数体内给外部变量赋值**不会改外部**（等于新建同名局部），要带出去就 `Return`。**`Claim` 是函数级声明**：函数体里任何位置的 `Claim`（含从未执行的分支）进入函数时就生效，初值是类型默认值（`0` / `""` / `FALSE` / 空数组）。C++/Java/C# 目标会把声明提到函数首，五端一致。
5. `Load #库 To [Main]` 只能放在 `Start` 后第一层，**不能进循环、不能进 `If`**。
6. 虚拟盘只有 `C:` / `D:`，**没有「当前目录」**（路径写全）；**文件名（不含目录）全局唯一**（v2.4.0 起 `CreateFile` / `CreateFolder` 在建的时候就查重报错）；同一位置重名用 `Ifclash Replace|Remain` 决定覆盖还是保留。**唯一例外是 `Copy`**（按定义造同名副本，之后裸名引用会报「有 N 个同名项…」）。
7. `Read` 的目标变量**必须先 `Claim`**；`Write` 必须写成 `Write 内容 To [路径/文件名]`。
8. 交互 / 动画循环每轮 `Frames(1)`，否则画面不刷新；纯计算循环不要加。
9. 循环必须能退出；默认档上限 1,200,000 步（顶栏 ⏱ 可切 12 万 / 120 万 / 500 万 / 关闭），超了报 `执行步数超过上限 <档位值>`。
10. 字符串**不能下标**，用 `Cut<str>(s, 起始(1 基), 长度)`；数组 0 起下标且**定长**。
11. 语句型命令（`Print` / `Enter` / `Openfile` / `CreateFile` / `Move` …）**不加括号**；函数型才加 `()`。
12. `Break` / `Continue` / `Exit` 只能在循环里，**不能跨函数**（`Exit` 与 `Break` 同义，新代码写 `Break`）。递归深度默认上限 **2000 层**（随档位联动）。

## 3. 别信这些「禁令」（实测都是合法写法）

- `Not x` 合法（也接受 `not x`、`NOT x`）。
- `Print("x")` 合法（语句型命令加括号不会报错）。
- Tab 与空格混用合法（只要同层同列）。
- `Start[Main]` 前面不写 `Buildenvironment` 合法。
- 关键字与**函数名**大小写都不敏感（`For`=`for`、`Roundup`=`RoundUp` 实测等价），但**变量名区分大小写**。
- `Print "a" & Str(i)` 里 `&` 不需要空格。

---

## 4. 语法（EBNF 摘要）

```ebnf
program     = { toplevel } ;
toplevel    = envdecl | startblock | claimblock | conststmt | comment | blank ;
envdecl     = "Buildenvironment" "[" ident "]" ;
startblock  = "Start" "[" ident "]" [ "If" "Called" ] NL { stmt } "End" "[" ident "]" ;

claimblock  = "Claim" ident { "," ident } NL INDENT body DEDENT ;
body        = ( "Type" "<" typename ">"
              | "Structure" "(" params ")"          (* 数组维度 / 具名字段 / 函数形参 *)
              | "Returntype" "<" typename ">" )     (* 仅 <func> *)
              { stmt } ;                            (* <func> / <closedshape> 的块内即函数体/录制体 *)

stmt        = assign | ifstmt | forstmt | whilestmt | repeatstmt
            | printstmt | enterstmt | breakstmt | continuestmt | exitstmt
            | loadstmt | importstmt | returnstmt | filestmt | callstmt ;
assign      = lvalue "Is" expr ;
lvalue      = ident { "[" expr "]" } ;
ifstmt      = "If" expr NL { stmt } [ "Else" NL { stmt } ] ;
forstmt     = "For" ident "Is" expr ( "To" | "Til" ) expr [ "By" expr ] NL { stmt } ;
whilestmt   = "While" expr NL { stmt } ;
repeatstmt  = "Repeat" NL { stmt } ( "Until" expr | "Forever" ) ;
printstmt   = "Print" expr { "," expr } [ "By" ident ] ;
enterstmt   = "Enter" ident ;
loadstmt    = "Load" "#" ident "To" "[" ident "]" ;
importstmt  = "Import" ident "From" "[" ident "]" | "Import" "[" path "]" "To" ident ;

expr        = orExpr ;
orExpr      = andExpr { ("Or"|"or"|"||") andExpr } ;
andExpr     = cmpExpr { ("And"|"and"|"&&") cmpExpr } ;
cmpExpr     = addExpr { ("="|"<>"|"<"|">"|"<="|">="|"=="|"!=") addExpr } ;
addExpr     = mulExpr { ("+"|"-") mulExpr } ;
mulExpr     = powExpr { ("*"|"/") powExpr } ;
powExpr     = unary { "^" unary } ;
unary       = [ "-" | "Not" ] postfix ;
postfix     = primary { "[" expr "]" | "(" args ")" } ;   // 没有 `s.field`：拼写点号报「无法识别的字符 ‘.’」
primary     = number | string | char | "True" | "False" | "nil"
            | ident | "(" expr ")" | "[" [ expr { "," expr } ] "]" ;
```

**注释**：`//` 到行尾（`[...]` 路径内的 `//` 不算注释）。
**字符串**：双引号；**字符**：单引号且只能一个字符。
**优先级**：括号 → `^` → `*` `/` → `+` `-` → 比较 → `Not` → `And` → `Or`。

---

## 5. 语句型命令（不加括号）

| 语句 | 写法 | 备注 |
|---|---|---|
| 环境 | `Buildenvironment[Name]` | 顶层，不缩进，内容不执行 |
| 入口 | `Start[Name]` … `End[Name]` | 运行入口是第一个不带 `If Called` 的 `Start` |
| 惰性入口 | `Start[Name] If Called` | 第一次 `Import` 它时装配一次 |
| 导入 | `Import fact From [Tools]` | 同名覆盖 |
| 装库 | `Load #Engames To [Main]` | 只在 `Start` 第一层 |
| 常量 | `Const Pi Is 3.14159` | 不可再赋值 |
| 输出 | `Print a, b, nxtl` / `Print "s" By f` | `nxtl` 换行，位置任意 |
| 输入 | `Enter x` | 取「预设输入」一行 |
| 文件块 | `Openfile [名] From [路径]` … `Endfile [名]` | 块内 `Write … To [名]` / `Read v From [名]` |
| 建文件夹 | `CreateFolder [名] To [父路径]` | 可带 `Ifclash` 子句 |
| 建文件 | `CreateFile [名] To [父路径]` | 可带 `Ifclash` |
| 移动 / 复制 | `Move [名] To [路径]` / `Copy [名] To [路径]` | 可带 `Ifclash` |
| 删除 | `Delete [名] From [路径]` | |
| 改名 | `Rename [名] To [新名]` | 支持 `{i}` 插值 |
| 字体 | `Import [x.ttf] To f` | `f` 为 `<font>` |
| 返回 | `Return expr` | 立即结束函数 |

`Ifclash` 是**缩进子句**：

```enclavis
CreateFile [a.txt] To [C://demo]
	Ifclash Replace
		Print "已覆盖", nxtl
```

---

## 6. 类型与容器语义

| 类型 | 字面量 | 说明 |
|---|---|---|
| `<num>` | `42` `-7` | 正式名；`<int>` 是它的别名。**只精确到 2^53 = 9007199254740992**，`Fact/Perm/Comb` 越界报 `超出精确整数范围` |
| `<real>` | `1.5` `-0.25` | 与 int 混算自动升为 real |
| `<bool>` | `True` `False` | 可存比较结果 |
| `<str>` | `"abc"` | 双引号；**不可下标** |
| `<char>` | `'Z'` | 单引号，仅 1 个字符 |
| `<array>` | `[10, 20, 30]` | 定长、0 起下标、可具名 / 多维 |
| `<func>` | — | 配 `Structure` 形参 + `Returntype` |
| `<closedshape>` | — | Engraphics 形状录制体 |
| `<font>` | — | Enfonts 字体对象 |
| `<any>` | — | 不写 `Type` 时的动态类型（初始 `nil`），能用但不推荐 |

**几条容易写错的语义**

1. **数组定长**：不能 `append`；长度在字面量或 `Structure` 里定死。
2. **值语义深拷贝**：`b Is a`、作为参数传入、`Return a` 都会复制；改 `b` 不影响 `a`。转译到 JS / Python / C++ / Java / C# 时，调用边界与 `Return` 处会插 `clone`，结果与解释器一致（v2.4.0 实测）。
3. **具名字段**：`Structure (x <real>, y <real>)` → 用 `p["y"]` 取；`Structure (<real>, <real>)`（无名字）只能 `p[0]`。
4. **维度写法**：`Structure (<int>:0;2, <int>:0;2)` = 3×3（上下界都含）；`:n` 等价 `:0;n`。
5. **列数**：二维用 `Len(grid[0])`。
6. **实数打印**（v2.4.0 五端同一规则）：`|x| >= 1e15` 或 `0 < |x| < 1e-6` 用科学计数去尾零（`1e+25`、`1.5e-7`），其余整数值打全整数、非整数最多 6 位小数去尾零（`1.0`→`1`，`10/4`→`2.5`）；要固定位数用 `Round(x, d)`（`Round(1.0,2)`→`1.00`）。
7. **整数除法**：`7/2` = `3.5`（`/` 是浮点除）；整除要用 `Div(7,2)` = `3`，取余 `Mod(7,2)` = `1`。
8. **一个虚拟文件 = 一段文本**：`Write` 整份覆盖，写两次只留最后一次；文件只有一行时连读两次返回同一行。

---

## 7. 六个库：装载 + 可回归的最小闭环

`Load` 一律放 `Start` 后第一层。下面每段的输出与步数都是实测基线。

### 7.1 `#Engraphics`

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

```
画布 640x480  朝向 360 度

[程序结束 · 共 13 步]
```

要点：`Right` 顺时针加角度；`Angle()` 返回当前朝向；形状用 `Type <closedshape>` 录制后 `Fill` / `Draw`。

### 7.2 `#Engames`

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

要点：参数顺序 `Slider(id,x,y,w,min,max,value)`、`Knob(id,x,y,r,min,max,value)`、`Button(id,x,y,w,h,label)`；**建完必须读值**；动画循环每轮 `Frames(1)`。

### 7.3 `#Enmusic`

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

要点：`Note` 用 MIDI 号（60 = 中央 C）；`SetTempo` 之后时长按拍算；不设时 `Tempo()` 默认 **60**，`SetTempo(≤0)` 报 `SetTempo 的 bpm 必须大于 0`（五端一致）。

### 7.4 `#Enmaths`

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

要点：无 `R` 后缀吃角度，带 `R` 吃弧度；`Pi()` / `E()` / `Tau()` 是函数，要写括号。

### 7.5 `#Enfonts`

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

要点：`Import [x.ttf] To title` 引入（需要真实的 `.ttf`，无头实例里没有，故上面只用 `Fonts()` / `HasFont()` 验证闭环）；`Bold(title)` / `Italic(title)` 返回副本；`HasFont("名字")` 判断。

### 7.6 `#Enfile`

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

要点：`Openfile … From` 要求文件已存在（不存在就先 `CreateFile`）；`Read` 的目标必须先 `Claim`；通配 `**` 表示任意层子目录；`{i}` 在文件名里插值。

---

## 8. 全量函数签名速查（以 `api/api_surface.json` 为准）

> 从 v2.4.5 源码注册表导出：144 个库函数 + 11 个内置调用。`?` = 可选参数，参数按顺序传。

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

## 9. Golden 回归基线（逐字比对）

| # | 模板 | 输出（逐字） | 步数 |
|---|---|---|---|
| A | `Print "Hello, Enclavis", nxtl` | `Hello, Enclavis` | 1 |
| B | `For i Is 0 To 2 By 1` + `Print i, nxtl` | `0` / `1` / `2` | 4 |
| C | `fact(5)` + `[10,20,30]` | `fact(5)=120` / `a=[10, 20, 30] Len=3` | 15 |
| D | 画正方形 + 打印画布/朝向 | `画布 640x480  朝向 360 度` | 13 |
| E | 虚拟文件写读 | `读回：第一行` / `存在？TRUE  List=[w.txt]` | 9 |
| F | Slider + Knob 读值 | `滑块=40  旋钮=900` | 4 |
| G | `Write` 两次同一文件 | `l1=B l2=B` / `Size=1` | 9 |
| H | 数学四行 | 见 7.4 | 5 |
| I | `SetTempo(120)` + `Beat(1)` | `Tempo=120 Beat(1)=0.5` | 5 |
| J | 实数打印 | `1.0→1`、`1/3→0.333333`、`10/4→2.5`、`Str(1.0)=[1]` | 10 |

**格式约定**：每次运行结束时输出面板最后一行固定是 `[程序结束 · 共 N 步]`（`N` 是解释器实际步数）。交付时把它一起写上，用户能立刻判断你的代码是不是真跑过。

B 的完整逐字输出：

```
0
1
2

[程序结束 · 共 4 步]
```

C 的完整逐字输出：

```
fact(5)=120
a=[10, 20, 30] Len=3

[程序结束 · 共 15 步]
```

---

## 10. 步数预算

- 默认档硬上限 **1,200,000**（顶栏 ⏱ 可放宽；风险档有确认弹窗）。粗算：一次函数调用 ≈ 3–8 步，一次 `Print` ≈ 1–2 步，一次循环体 ≈ 2–6 步。
- `fact(5)` + 一个 3 元素数组 = **15 步**（可作基准尺）。
- 递归 fib(25) 这类指数级递归会直接撞上限；改用迭代表或加记忆化数组。
- 交互循环（`Frames(1)`）会长时间运行：在自检里不要跑这类示例，否则要等超时。

---

## 11. 错误类目 → 修复动作

| 类目（消息特征） | 根因 | 动作 |
|---|---|---|
| `缺少配对的 Endfile` / `Repeat 缺少配对的 Until 或 Forever` | 块没闭合或缩进对不上 | 查块首块尾同缩进 |
| `Write 语法应为：Write 内容 To [路径]` | 漏了 `To [路径]` | 补路径；块内写用文件**名** |
| `For 语法应为：For i Is 1 Til n By 1` | 缺 `Is` / `From`，或 `To` `Til` 写错（`By` 可省，省了等价 `By 1`） | 补 `Is` 与边界；写了 `By` 就不能为 0 |
| `变量 "x" 还没有声明` / `Read 的变量 "line" 还没有声明` | 没 `Claim` | 在使用前 `Claim` + `Type` |
| `变量 "x" 的类型是 <int>，不能赋 <str>` | 类型冲突 | 拆 `Claim` 块或 `Str()` / `Num()` 转换 |
| `函数 "Knob" 需要 7 个参数，却传了 6 个` | 参数个数/顺序错 | 对 §8 核签名 |
| `需要数字，却得到 "abc"` | 字符串进了算术 | 用 `Num()`，或改 `&` 拼接 |
| `除数不能为 0`（`/`）/ `除数为 0`（`Div`、`Mod`） | 除零 | 先判 `If d <> 0` |
| `下标 5 越界（长度 3）` | 数组越界 | 循环边界用 `Len(a) - 1` |
| `执行步数超过上限 <档位值>`（默认档 1200000） | 死循环 / 递归爆炸 | 查循环出口、`Break` 归属、用迭代替代递归；确需更大余量再到顶栏 ⏱ 放宽档位 |
| `输入队列是空的：Enter 没有拿到值` | 预设输入不够 | 交付时说明需要几行输入 |
| `Exit / Break 只能放在循环（For / While / Repeat）里` | 跳转语句位置错 | 移进循环或改成 `Return` |

---

## 12. 转译器契约

### 12.1 能力矩阵

| 能力 | JS | Python | C++ | Java | C# |
|---|---|---|---|---|---|
| 逻辑 / 字符串 / 数组 / 函数 / 递归 | ✅ | ✅ | ✅ | ✅ | ✅ |
| `#Enfile` 虚拟文件 | ✅ | ✅ | ✅ | ✅ | ✅ |
| `#Enmaths` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `#Engraphics` | ✅ 真跑 `RT.g.*` | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 |
| 音频 / 交互 / 字体 | ✅ 真跑 | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 | ⛔ 运行期报错 |

「⛔ 运行期报错」= 转译期保留调用并给**带行号**警告，运行到该调用就抛 `“…” 在当前目标语言下没有实现…请把目标切到 JavaScript`，**不再静默返回 0**。给用户交付时**必须说明这一点**。

### 12.2 双向与自检

- **正向**：`EN_TRANSPILE(src, lang)`，`lang` 取 `js|py|cpp|java|cs`（`javascript` / `python` 这类展示名会得到 undefined 结果）；返回**纯生成代码**，不含运行时——界面展示/复制/下载时才拼上 `getRuntimeText(lang)`。
- **反向**：`EN_REVERSE(src, lang)`，五种语言都支持；生成的是**草稿**，需再跑一遍验证。
- **往返**：反译回来与源码逐行比对，输出结构一致率（内置示例基线 **93.1%**）。
- **自检**：6 示例 × 5 语言 = 30 次，基线 `错误 0 · 提示 60 · 语法/括号异常 0 · 往返失败 0`（06 行四个非 JS 目标各 `okw15`）。

### 12.3 反向已知偏移（必须提醒用户）

1. 运行时包装还原成内置函数名，但**被丢弃的实参无法恢复**（`MouseX` 这类无参接口只还原名字）。
2. 第三方库 / 类 / 泛型容器 → 占位变量 + 注释。
3. `for` 改写产生的 `_end1` / `_step1` 会自动补 `Claim`（没有 `_from`），但**步长表达式**可能被化简；循环变量收尾值按「最后一个有效值」处理（v2.4.0）。

---

## 13. 交付格式（写代码时固定这么给）

1. **代码块**，语言标记 `enclavis`，Tab 缩进。
2. **逐字预期输出**，含 `[程序结束 · 共 N 步]` 那一行。
3. **需要 `Load` 哪些库**（一句）。
4. **一句「怎么改」**：哪个数字 / 哪一行是留给用户调的。
5. 用户要文件时再写 `.encl`（UTF-8，Tab 缩进，不带 BOM）。

**写之前**：先把当前版本 HTML 的注册表导出来当权威；**写之后**：必须实跑（无头或界面），把真实输出抄进回复。没有实跑证据就不要写「应该会输出」。
**排错顺序**：语法/语义 → 结构；参数/类型 → 对 §8；运行 → 数据、循环、步数；`[内部错误]` → 是工作台缺陷，记录最小复现，别改用户代码绕过。

---

## 14. 明确不要做的事

- 不要写 `EndIf` / `Next` / `Wend` / `EndClaim`。
- 不要用 `+` 拼字符串，不要给字符串下标，不要 `append` 数组。
- 不要把一个 `Claim` 块写成多种 `Type`。
- 不要把 `Load` 放进循环或 `If`。
- 不要假设有字典 / 集合 / 动态数组 / 浮点格式化函数。
- 不要用 `Load` 装载不存在的 `#Exxx`（只有 6 个库）。
- 不要把图形代码说成「五种语言都能画」——只有 JS 真跑。
- 不要说 Rust 可用（未实现）。

---

## 15. 变更记录

| 版本 | 变化 |
|---|---|
| **2.4.4** | 按《独立审查报告-v2.4.3》修 E1–E8（不动语法，只让五端真正一致）：**字符串关系比较**在 C++/Java/C# 改走运行时 `acmp` 做词法比较（此前直接发裸 `<`，三端都编不过）；**`Mod` 负数**在 Java/C# 统一成截断取余（此前是 floor 取模，`Mod(-7,2)` 给出 `1`）；**C++ `Num(字面量)`** 补 `num_(const char*)` 重载消掉重载二义；**C++ 返回 `<array>` 的函数**按 `rt::Arr` 提升声明（此前被降级成 `any` → `Value`/`Arr` 不匹配）；**数组写越界**在 JS/Python 改为报错（此前静默扩容，写丢也无声）；**C# `Cut`** 修 `Substring` 把结束下标当长度（`Cut<str>("abcdef",2,3)` 曾给 `bcde`）；**函数体内 `Claim` 后赋值**不再被误判「变量还没有声明」并中止；越界文案五端 + 解释器统一为 `下标 N 越界（长度 M）`；错误路径页脚改标 `[程序结束 · 出错中断 · 共 N 步]`；`xcheck` 26 → **31 组全绿**（新增 `X28`–`X32`，对应 E1–E5）。 |
| **2.4.3** | 按 v2.4.2 复验报告修 N1–N4：运行 JS 错误路径撤看门狗并统一走 `finish()`（不再被误报 `[超时]`）；画框 `RT.err` 改成「postMessage → 造 Error → 带 `__enclavisReported` 标记抛出」，外壳 catch 去重、`RT.crash` 只 post（`For … By 0` 后不再打印 `after`）；`<any>` 运行期检查在五端落地（`vname` / `numq` / `numarg` / `aop` / `acmp`；C++ 模板 `tov()`、Java / C# `Object` + `toVal()`），JS 不再静默算 `TRUE` / `1x` / `NaN`、Python 不再抛裸 `Traceback`、Java / C# 不再编译失败；整个函数都没 `Claim` 过就赋值改为五端同解释器一句「变量 “x” 还没有声明（先用 Claim 声明）」并中止（形参不算）；收尾口径统一为「成功与报错都收尾」；`xcheck` 22 → **26 组全绿**（新增 `X24`–`X27`），`ui_smoke` 5 → **6 项**（等满 7 秒断言无 `[超时]`、`By 0` 后不许打印 `after`）。 |
| **2.4.2** | 按 v2.4.1 复验报告（H1–H6）修缺陷，不动语法：**「运行 JS」改成在页面内隔离画框（iframe srcdoc，有真 document）里跑**，图形 / 音频 / 交互 / 字体真的出画面（此前 Worker 里 `RT.g` 退化成空实现，只给一句提示），5 秒看门狗超时摘画框且不误杀下一次运行；解释器的 `Read` / `Write` / `Openfile` 裸名改为与生成端同一套「全盘唯一」解析，`Copy` 造出同名副本后报歧义而不是静默落到 `C:/name`；跨类型算子（`+ - * / ^ < > <= >=`）与数值内建（`Round` … `Dist`）在**转译期**就拒，五端文案逐字一致，`Fact` 负数、`/` 除零文案统一；`List` / `Folders` 排序五端一致；解释器反向运行补 `[程序结束 · 共 N 步]`，运行 JS 如实标注「步数未统计」（不伪造步数）；`xcheck` 从 18 组扩到 **22 组**（新增 `X20` 未执行分支 `Claim` 默认值、`X21` 裸名歧义、`X22` 跨类型算子、`X23` `Fact` 负数，后两组以「五端都在转译期拒绝」判 OK）；`ui_smoke.py` 加到 5 项（含「运行 JS 必须出画布」「错误路径不许放假 footer」）；文档口径同步（About 与示例 06 不再说「只留提示并跳过」、`Claim` 提升与 `Copy` 例外写清、`errors.md` 纠正误诊）。 |
| 2.4.1 | 只修缺陷、不改语法：Java 目标编译不过（`Math.Abs/Min/Truncate` → Java 名，class 55）、Java/C# `err()` 不冲输出缓冲、C#/Java `1 = "1"` 误判为真；`xcheck` 扩到 18 组且 Java/C# 真编译真跑；新增 `X18` 图形数值格式、`X19` `Tempo` 默认 60/`SetTempo(≤0)` 报错 |
| **2.4.0** | R1–R12 语义收敛（`=` 跨类型恒 FALSE、块作用域=函数作用域、数组传参深拷贝、循环收尾=最后有效值、`2 ^ -1 = 0.5`、`<num>` 53 位越界报错、递归 2000、文件名全局唯一、非 JS 目标图形调用改运行期报错、诊断带真实行号）；`PosX`/`PosY`、`Factorial` 与 `Fact` 同精度、`For…Til` 五端一致 |
| **2.3.0** | 五语言目标（+ Java / C#）、图形·音频·交互·字体可转译（JS 真跑）、反向/往返/自检、源码区行号高亮、中/EN 双语、示例 06 改名「图形：也能转译」 |
| 2.2.0 | UI 七修（示例菜单、白底徽标、1280px 顶栏） |
| 2.1.0 | 控件读值闭环（`SliderValue` / `KnobValue` / `WidgetValue`）、黑白配色 |
| 2.0.0 | 双向转译 + 批量自检 + 诊断跳行 |
