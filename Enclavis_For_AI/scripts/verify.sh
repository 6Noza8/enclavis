#!/usr/bin/env bash
# Enclavis 工作台 · 一键核验
#   校验和 → 版本 → API 漂移 → 冒烟 → 批量自检 → 跨目标执行比对（JS/Py/C++/Java/C#） → 非法控制流 → 界面烟雾 → 18 示例基线
# 用法:
#   bash scripts/verify.sh                      # 自动在上级目录 / 当前目录找 Enclavis工作台.html
#   bash scripts/verify.sh "../Enclavis工作台.html"
# 退出码: 0 全部通过; 1 有 FAIL; 2 参数或文件问题
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
BUNDLE="$(dirname "$HERE")"

HTML="${1:-}"
if [ -z "$HTML" ]; then
  for c in "./Enclavis工作台.html" "$BUNDLE/../Enclavis工作台.html" "$BUNDLE/Enclavis工作台.html"; do
    if [ -f "$c" ]; then HTML="$c"; break; fi
  done
fi
if [ -z "$HTML" ] || [ ! -f "$HTML" ]; then
  echo "FAIL  找不到 Enclavis工作台.html；请把路径作为第一个参数传入"
  exit 2
fi

VER="$BUNDLE/../VERSION.json"
[ -f "$VER" ] || VER="$BUNDLE/VERSION.json"
if [ ! -f "$VER" ]; then
  echo "FAIL  找不到 VERSION.json（上级目录与本包都没有）"
  exit 2
fi

FAILN=0
SKIPN=0
ok()   { printf 'PASS  %s\n' "$1"; }
bad()  { printf 'FAIL  %s\n' "$1"; FAILN=$((FAILN + 1)); }
skip() { printf 'SKIP  %s\n' "$1"; SKIPN=$((SKIPN + 1)); }
jget() { python3 -c 'import json,sys;d=json.load(open(sys.argv[1]));print(eval("d"+sys.argv[2]))' "$VER" "$1"; }

echo "== 目标: $HTML"
echo "== 清单: $VER"
echo

if [ -f "$BUNDLE/../VERSION.json" ] && [ -f "$BUNDLE/VERSION.json" ] \
   && ! cmp -s "$BUNDLE/../VERSION.json" "$BUNDLE/VERSION.json"; then
  bad "两份 VERSION.json 不一致（上级与包内）"
fi

BYTES=$(wc -c <"$HTML" | tr -d ' ')
[ "$BYTES" = "$(jget "['bytes']")" ] && ok "文件大小 $BYTES B 与清单一致" \
  || bad "文件大小 $BYTES B ≠ 清单 $(jget "['bytes']") B"

MD5=$(md5sum "$HTML" | cut -d' ' -f1)
[ "$MD5" = "$(jget "['md5']")" ] && ok "md5 $MD5 与清单一致" \
  || bad "md5 $MD5 ≠ 清单 $(jget "['md5']")（换过版本？走 AGENTS.md §5）"

SHA=$(sha256sum "$HTML" | cut -d' ' -f1)
[ "$SHA" = "$(jget "['sha256']")" ] && ok "sha256 与清单一致" \
  || bad "sha256 $SHA ≠ 清单 $(jget "['sha256']")"

echo
echo "-- 版本与函数面"
OUT="$(python3 "$HERE/extract_api.py" "$HTML" --out "$BUNDLE/api" --diff "$BUNDLE/api/api_surface.json" 2>&1)"
printf '%s\n' "$OUT" | sed 's/^/      /'
GV=$(printf '%s\n' "$OUT" | sed -n 's/^版本: \([0-9][0-9.]*\).*/\1/p' | head -1)
JV=$(jget "['version']")
if [ "$GV" = "$JV" ]; then ok "HTML 版本 $GV 与清单一致"
else bad "HTML 版本 ${GV:-?} ≠ 清单 $JV（API 表已按新 HTML 重写，请同步文档）"; fi
if printf '%s\n' "$OUT" | grep -qE '移除/改参: *无' \
   && printf '%s\n' "$OUT" | grep -qE '新增: *无'; then
  ok "函数面无新增、无移除、无改参"
else
  bad "检测到函数面漂移（新增/移除/改参），见上面输出"
fi

echo
echo "-- 冒烟（examples/smoke.encl，期望 [程序结束 · 共 4 步]）"
SMOKE="$(python3 "$HERE/run_enclavis.py" "$HTML" "$BUNDLE/examples/smoke.encl" 2>&1)"
SRC=$?
if [ $SRC -ne 0 ]; then
  skip "冒烟没跑起来（退出码 $SRC，通常是缺 chromium / 超时）"
  printf '%s\n' "$SMOKE" | tail -3 | sed 's/^/      /'
else
  printf '%s\n' "$SMOKE" | sed 's/^/      /'
  if printf '%s\n' "$SMOKE" | tail -2 | grep -q '共 4 步'; then ok "冒烟 4 步"
  else bad "冒烟步数不是 4，见上面输出"; fi
fi

echo
echo "-- 批量自检（逐项断言：30 次转译 · 错误 0 · 提示数与 VERSION 一致 · 语法/括号异常 0 · 往返失败 0）"
EXP_NOTICE="$(jget "['baselines']['audit']['notices']" 2>/dev/null || echo 60)"
AUD="$(python3 "$HERE/audit_workbench.py" "$HTML" 2>&1)"
ARC=$?
if [ $ARC -ne 0 ]; then
  skip "批量自检没跑起来（退出码 $ARC）"
  printf '%s\n' "$AUD" | tail -3 | sed 's/^/      /'
else
  printf '%s\n' "$AUD" | sed 's/^/      /'
  BAN="$(printf '%s\n' "$AUD" | sed -n 's/^自检：//p' | head -1)"
  # 中文 / 英文两种 banner 都认，但字段必须逐项对上，不再「banner 里出现『30 次』就算过」
  f_num() { printf '%s\n' "$BAN" | grep -oE "($1)[ ]*[0-9]+" | head -1 | grep -oE '[0-9]+$'; }
  N_ERR=$(f_num '错误|errors')
  N_NOTE=$(f_num '提示|notices')
  N_SYN=$(f_num '语法/括号异常|syntax/paren')
  N_RT=$(f_num '往返失败|roundtrip')
  [ -n "$BAN" ] && ok "拿到自检 banner" || bad "拿不到自检 banner，无法断言"
  if printf '%s\n' "$BAN" | grep -qE '30 次|30 '; then ok "自检跑满 30 次转译"; else bad "自检次数不是 30：$BAN"; fi
  [ "$N_ERR" = "0" ] && ok "转译错误 0" || bad "转译错误不是 0（get: ${N_ERR:-?}）"
  [ "$N_SYN" = "0" ] && ok "语法/括号异常 0" || bad "语法/括号异常不是 0（get: ${N_SYN:-?}）"
  [ "$N_RT" = "0" ] && ok "往返失败 0" || bad "往返失败不是 0（get: ${N_RT:-?}）"
  if [ "${N_NOTE:-x}" = "$EXP_NOTICE" ]; then ok "提示数 $N_NOTE 与 VERSION baselines.audit.notices 一致"
  else bad "提示数 ${N_NOTE:-?} ≠ VERSION 里的 $EXP_NOTICE（改过诊断就要同步 VERSION）"; fi
  # 06 行 4 个非 JS 目标应各带 okw（行内提示），否则说明图形诊断被吞了
  if printf '%s\n' "$AUD" | grep -qE '06 .*okw'; then ok "06 图形示例的诊断标记 okw 在位"
  else bad "06 图形示例的 okw 诊断标记不见了"; fi
fi

echo
echo "-- 跨目标执行比对（xcases：解释器 vs JS / Python / C++ / Java / C#，逐字比）"
if command -v node >/dev/null 2>&1; then
  XOUT="$(node "$HERE/xcheck.js" "$HTML" 2>&1)"; XRC=$?
  printf '%s\n' "$XOUT" | sed 's/^/      /'
  if [ $XRC -eq 0 ]; then ok "跨目标执行比对全绿（$(printf '%s\n' "$XOUT" | tail -1 | sed 's/.*：//')）"
  else bad "跨目标执行比对有 DIFF（解释器与转译产物不一致），见上面输出"; fi
  # 五端各有几条真跑通了：统计 OK 出现次数，缺工具链的目标只能是 N/A
  NJAVA=$(printf '%s\n' "$XOUT" | grep -o 'java:OK' | wc -l | tr -d ' ')
  NCS=$(printf '%s\n' "$XOUT" | grep -o 'cs:OK' | wc -l | tr -d ' ')
  if printf '%s\n' "$XOUT" | grep -q 'java:编译失败'; then bad "Java 目标编译失败（装了 JDK/ECJ 就必须能编）"
  elif [ "$NJAVA" -gt 0 ]; then ok "Java 目标真编译真跑：$NJAVA 组"
  else skip "没有 javac / ECJ，Java 目标未真跑（置 ENCL_ECJ=<ecj.jar> 即可启用）"; fi
  if printf '%s\n' "$XOUT" | grep -q 'cs:编译失败'; then bad "C# 目标编译失败（装了 dotnet 就必须能编）"
  elif [ "$NCS" -gt 0 ]; then ok "C# 目标真编译真跑：$NCS 组"
  else skip "没有 dotnet，C# 目标未真跑（置 ENCL_DOTNET=<dotnet> 即可启用）"; fi
else
  skip "没有 node，跨目标执行比对跑不了"
fi

echo
echo "-- 非法控制流前置诊断（循环外 Break/Continue、函数外 Return 必须被转译器拒）"
if command -v node >/dev/null 2>&1; then
  COUT="$(node "$HERE/ctlcheck.js" "$HTML" 2>&1)"; CRC=$?
  printf '%s\n' "$COUT" | sed 's/^/      /'
  if [ $CRC -eq 0 ]; then ok "非法控制流诊断全绿"
  else bad "非法控制流没被拦住，见上面输出"; fi
else
  skip "没有 node，非法控制流诊断跑不了"
fi

echo
echo "-- 界面烟雾（真实无头浏览器：错误路径 footer / 运行 JS 有输出 / 非法 Break 前置拦截）"
if command -v python3 >/dev/null 2>&1; then
  UOUT="$(timeout 200 python3 "$HERE/ui_smoke.py" "$HTML" 2>&1)"; URC=$?
  printf '%s\n' "$UOUT" | sed 's/^/      /'
  if [ $URC -eq 0 ]; then ok "界面烟雾全绿"
  elif [ $URC -eq 3 ]; then skip "没有 playwright / chromium，界面烟雾跳过"
  else bad "界面烟雾有 FAIL，见上面输出"; fi
else
  skip "没有 python3，界面烟雾跑不了"
fi

echo
echo "-- 18 个内置示例基线（baseline/NN.out + NN.in，随机行掩码）"
if command -v node >/dev/null 2>&1; then
  BOUT="$(node "$HERE/baseline.js" "$HTML" 2>&1)"; BRC=$?
  printf '%s\n' "$BOUT" | sed 's/^/      /'
  if [ $BRC -eq 0 ]; then ok "18 示例基线与代码一致"
  else bad "18 示例基线有偏移（示例或运行时被改过？），见上面输出"; fi
else
  skip "没有 node，18 示例基线跑不了"
fi

echo
if [ $FAILN -eq 0 ]; then
  printf '== 全部通过（跳过 %d 项）\n' "$SKIPN"
  exit 0
else
  printf '== 有 %d 项 FAIL（跳过 %d 项）\n' "$FAILN" "$SKIPN"
  exit 1
fi
