# Enclavis 函数签名表（由 extract_api.py 从工作台 v2.4.5 直接导出）

> 库函数 144 个；`?` 表示可选；参数按顺序传。生成用脚本，不要手改。

## 图形 #Engraphics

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

## 交互与游戏 #Engames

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

## 音乐 #Enmusic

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

## 字体 #Enfonts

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

## 虚拟文件 #Enfile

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

## 数学 #Enmaths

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

## 全局函数（不需 Load，人工维护，已实测）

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
