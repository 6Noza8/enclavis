---
name: enclavis-coding
display_name: "Enclavis 编程助手"
description: 用 Enclavis 语言（自创过程式语言 + 单文件工作台 v2.4.4）写代码、改代码、调错、解释语义，也用于给工作台本身加示例/改文案/校准语法。当用户提到 Enclavis、Enclavis工作台.html、.encl 文件、虚拟盘 C:// D://、#Engraphics / #Engames / #Enmusic / #Enfonts / #Enfile / #Enmaths，"用 Enclavis 写…"、"把这段翻译成 Enclavis"、"这段 Enclavis 为什么报错"，或提供新版本工作台要求按最新版校准签名时使用。不用于纯粹的 CSS 视觉设计讨论。
---

# Enclavis 编程助手

Enclavis 是自创语言，语法细节**不能靠记忆**——每次写代码前先把「当前版本工作台的函数面」导出来当权威，写完必须实跑。

**当前校准版本：v2.4.4**（920,466 B / md5 `3a5d14e0…` / 144 个库函数 / 6 个库 / 步数上限 1,200,000 / 转译器 5 种目标语言 · 五端真编真跑比对 31/31 组 / 中·EN 双语界面）。

## 核心闭环（四步，不要跳）

**① 定位工作台 → ② 导出函数面 → ③ 写代码 → ④ 实跑验证**

```bash
SKILL=~/.doubao/agent_mode/workspace/.user_skills/enclavis-coding
WB=/path/to/Enclavis工作台.html          # ① 用户本轮给的那个，否则取项目目录最新 mtime
python3 $SKILL/scripts/extract_api.py "$WB" --out $SKILL/references --diff $SKILL/references/api_surface.json   # ②
python3 $SKILL/scripts/run_enclavis.py "$WB" /tmp/x.encl                                                        # ④ 输出面板原文
python3 $SKILL/scripts/audit_workbench.py "$WB"                                                                 # ④ 转译器 30 次自检
```

- **①** 用户给了 zip 就先解压到 `/tmp`，`md5sum` 比对项目里那份，确认是不是同一份。
- **②** `extract_api.py` 打印版本号 / 步数上限 / 每库函数数，并与上一份 `api_surface.json` 做漂移对比。有漂移 → `signatures.md` 已重写，按新版写代码。
- **③** 按下面表格**按需读**，不要通读。
- **④** 必须实跑。没有「看着对」就算完的代码；回复里要写「逐字输出 + `[程序结束 · 共 N 步]`」（出错中断时页脚是 `[程序结束 · 出错中断 · 共 N 步]`，v2.4.4 起区分）。

## 读哪份参考

| 需要什么 | 读 |
|---|---|
| 语法骨架、12 条硬规则、六段可改模板（含实测输出与步数）、画图五坑 | `references/syntax.md` |
| 某个函数吃几个参数、属于哪个库 | `references/signatures.md`（**脚本生成，禁止手改**） |
| 报错原文 → 修法；静默算错的陷阱 | `references/errors.md` |
| 改工作台本身：转译器契约、双语机制、UI id、回归基线 | `references/transpiler.md` |
| 机器可读全量函数面（批量比对） | `references/api_surface.json` |

`signatures.md` 有 190 行，用 `Grep 'Forward' references/signatures.md` 精确检索，别整篇塞进上下文。

## 写代码时必须遵守（v2.4.4 复核）

1. 缩进即作用域，同层按列对齐（Tab / 空格可混用，只要同列）。
2. 只有 `Start[x]` 配 `End[x]`；`If/For/While/Repeat/Claim` 没有 `EndIf/Next/Wend/EndClaim`。
3. `Is` 赋值；`=`/`<>` 比较（跨类型恒为 FALSE/TRUE，不报错）；`+` 只做数值加；字符串拼接用 `&`（**会自动转换数字，不必 `Str()`**）。
4. 先 `Claim` 后使用；`Claim a, b` 只能跟一个 `Type`，混类型拆块。
   **作用域是函数作用域**：块（`If`/`While`/`For`）里 `Claim` 的变量出块仍可见；函数体内给外部变量赋值 = 新建同名局部（外部不变），要带出去就 `Return`。
5. 库函数先 `Load #库 To [Main]`，且只放 `Start` 第一层，不能进循环 / `If`。
6. 虚拟盘只有 `C:` / `D:`，**无「当前目录」**（路径写全）；**文件名（不含目录）全局唯一**（v2.4.0 起创建即查重报错）；同位置重名用 `Ifclash Replace|Remain`。
7. `Openfile … From [路径]` **要求文件已存在**（没有先 `CreateFile`）；`Read` 的目标先 `Claim`；`Write` 是**整份覆盖**（一个文件=一段文本）。
8. 交互 / 动画循环每轮 `Frames(1)`。
9. 单次上限 **1,200,000 步**，超了报 `执行步数超过上限 1200000`；递归上限 **2000 层**（报 `调用层数过深（递归超过 2000 层）`）；循环必须能退出。
   整数只精确到 **2^53 = 9007199254740992**（`<num>` 是正式名，`<int>` 是别名）：`Fact/Perm/Comb` 越界直接报 `超出精确整数范围`，别写「能算大阶乘」的示例。数组在传参 / `Return` 处是深拷贝，五端一致。
10. 字符串不能下标：`Cut<str>(s, 起始(1 基), 长度)`；数组 0 起、定长、赋值是深拷贝。
11. `For` 的 `By` 可省，**省略等价 `By 1`**：`For i Is 0 Til 3` 输出 `0 1 2`（v2.4.0 实测）。`To` 含终值，`Til` 不含。**循环变量收尾是最后一个有效值**（`0 To 2` → `2`，未跑过保持原值）；`^` 右侧可负（`2 ^ -1 = 0.5`）。
12. `By f` 只写在 `Print` 末尾当字体子句；字符串里的 `By` 不再触发解析（v2.4.0 修），只有字符串**外面**的游离 `By` 才报 `Print 的字体写法是…`。

**不存在的东西**（写了必报错）：`Int()`、`Real()`、`s.field`（用 `s["field"]`）、字典 / 集合、动态数组 `append`。

**别信的「禁令」**（实测都合法）：`Not x`、`Print("x")`、Tab 空格混用、`Start` 不带 `Buildenvironment`、`Const Pi IS 3.14` 全大写、函数名小写（`Roundup`=`RoundUp`，但**变量名区分大小写**）。

## 数值与打印（最容易写错）

| 情形 | 事实 |
|---|---|
| real 打印 | 最多 6 位小数、去尾零：`1.0`→`1`，`257/3`→`85.666667`，`10/4`→`2.5`，**`0.0` 显示 `0.0`** |
| 定点位数 | `Round(x, 2)`→`1.00`；`Round(2.005,2)`→`2.01` |
| 除法 | `7/2 = 3.5`（浮点除）；`Div(7,2)=3`、`Mod(7,2)=1` |
| 角度 | 三角吃度（`Sin(30)=0.5`），带 `R` 吃弧度；`Angle()` 不归一化（转四圈 90° → `360.0`） |

## 交付格式

代码块（语言标记 `enclavis`，Tab 缩进）+ 三样：**逐字预期输出**（含 `[程序结束 · 共 N 步]` 那一行）、**需要 `Load` 哪些库**、一句「怎么改」（哪个数字/哪行留给用户调）。用户要文件时再写 `.encl`（UTF-8，Tab 缩进，不带 BOM）。

## 版本更新协议（用户给新 HTML / zip 时）

1. 解压 → `md5sum` 与项目里现有 HTML 比对；不同才继续。
2. `extract_api.py --diff`，把**版本号变化 + 新增/移除/改参数**逐条报给用户（这是用户最想知道的）。
3. 版本变了：`signatures.md` 由脚本重写；`syntax.md` / `errors.md` 只在**实测确认后**改，并在文件头留「已按 vX.Y.Z 实测」。
4. 冒烟（预期必须逐字一致，否则说明选择器或钩子变了）：

   ```
   Start[Main]
   	For i Is 0 To 2 By 1
   		Print i, nxtl
   End[Main]
   ```

   预期 `0` / `1` / `2` / `[程序结束 · 共 4 步]`。
5. 跑 `audit_workbench.py`：基线 `6 示例 × 5 语言 = 30 次 · 错误 0 · 提示 60 · 语法/括号异常 0 · 往返失败 0`。
6. 回归跑一段真实程序（如 `圣诞树.encl`，期望 **125 步**）。
7. 版本号只有一个来源：顶栏 `.ver` 徽标 + About 副标题必须同号（历史上残留过 v2.2.0 / v1.1.0）。
8. **跨端门禁**：`node Enclavis_For_AI/scripts/xcheck.js "Enclavis工作台.html"` 必须 **31/31 全绿**。它覆盖字符串关系比较、`Mod` 负数、`Num(字面量)`、返回数组、写越界 5 类；在此之前这 5 类全是漏网，「全绿」不可当「五端一致」的证据。

## 排错顺序

`语法/语义` → 改结构；`参数/类型` → 对 `signatures.md` 核参数个数与顺序；`运行` → 查数据、循环、步数；`[内部错误]` → 工作台缺陷，记录最小复现，别靠改用户代码绕过。完整对照见 `references/errors.md`。

## 脚本

| 脚本 | 作用 | v2.4.4 基线 |
|---|---|---|
| `scripts/extract_api.py` | 解析 HTML 里的 `G('Name',[{name,type}],fn)` 注册表，导出签名 + 版本 + 步数上限，支持 `--diff` | 144 库函数 / 6 库 / 1,200,000 |
| `scripts/run_enclavis.py` | 无头 Chromium 注入代码 → 点运行 → 读 `.out` 面板原文（退出码 0=跑完，1=环境问题） | 冒烟 4 步；圣诞树 125 步 |
| `scripts/audit_workbench.py` | 无头切到转译器 → 点自检 → 回传版本号 + 自检表 | 30 次 · 错误 0 · 提示 60 · 往返失败 0 |

`While TRUE` 这类无出口循环请调小 `--timeout`。

## 已知限制

- 图形 / 音频 / 交互 / 字体**只有 JavaScript 目标真跑**；Python / C++ / Java / C# 是占位（能跑逻辑，不出画面）。
- Rust 目标未实现；界面里的分享抽屉 / 版本历史抽屉 / toast / 运行时错误原文仍是中文。
- 虚拟文件系统只在单次运行内存里，不落盘。
- 跨端五条硬约束（v2.4.4 修好，改动时别回退）：字符串关系比较走运行时 `acmp`；Java/C# 的 `Mod` 是截断取余（`x % y`，不是 `floor` 式）；C++ 保留 `num_(const char*)` 重载；`hoistOf()` 白名单必须含 `array`；`curLocals` 只收 `Claim` 条目——放宽会让「未声明就赋值」用例（X27）回归。
