#!/usr/bin/env python3
"""从 Enclavis 工作台 HTML 中提取「权威函数面」与版本信息。

用法:
    python3 extract_api.py <workbench.html> [--out DIR] [--json PATH]

输出:
    <out>/signatures.md   按库分组的人/AI 可读签名表
    <out>/api_surface.json 机器可读: 版本、库、函数签名、步数上限、示例标题
并在 stdout 打印摘要，便于与上一次的 api_surface.json 做漂移对比（--diff）。
"""
import argparse
import json
import os
import re
import sys

PARAM_RE = re.compile(r"\{name:'([^']*)'\s*,\s*type:'([^']*)'\s*\}")
TYPE_SET = {"int", "real", "str", "char", "bool", "array", "func", "closedshape", "font", "any"}


def balanced(text, start, open_ch="[", close_ch="]"):
    """返回从 start 处 open_ch 开始的配平子串内容（不含外层括号）。"""
    depth = 0
    i = start
    in_str = None
    while i < len(text):
        c = text[i]
        if in_str:
            if c == "\\":
                i += 2
                continue
            if c == in_str:
                in_str = None
        elif c in "\"'`":
            in_str = c
        elif c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return text[start + 1 : i]
        i += 1
    return None


def extract_functions(src):
    """解析 G('Name',[...],fn) 形式的库函数注册。"""
    out = []
    for m in re.finditer(r"G\('([A-Za-z0-9_]+)'\s*,\s*\[", src):
        name = m.group(1)
        body = balanced(src, m.end() - 1)
        if body is None:
            continue
        params = PARAM_RE.findall(body)
        out.append({"name": name, "params": [{"name": p[0], "type": p[1]} for p in params]})
    # 去重（同一名字可能在别名表里再次出现）
    seen, uniq = set(), []
    for f in out:
        key = (f["name"], tuple(p["type"] for p in f["params"]))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(f)
    return uniq


def extract_libraries(src):
    libs = {}
    for m in re.finditer(r"const LIB_(\w+)\s*=\s*\{", src):
        lib = m.group(1)
        # 该库的函数：从 lib 起点到下一个 LIB_ 之间
        start = m.start()
        nxt = src.find("const LIB_", m.end())
        chunk = src[start : nxt if nxt > 0 else len(src)]
        names = sorted(set(re.findall(r"G\('([A-Za-z0-9_]+)'", chunk)))
        if names:  # 跳过 LIB_UNSUPPORTED / LIB_OF 这类查表常量
            libs[lib] = names
    return libs


def extract_globals(src):
    """全局函数走 low==='xxx' 分支，这里按出现顺序抓名字，参数靠人工维护的签名表补齐。"""
    low = re.findall(r"low\s*===\s*'([a-z0-9_]+)'", src)
    up = re.findall(r"up\s*===\s*'([A-Z0-9_]+)'", src)
    return {"lower_branches": sorted(set(low)), "upper_branches": sorted(set(up))}


def extract_meta(src):
    vers = re.findall(r"v(\d+\.\d+\.\d+)", src)
    version = max(set(vers), key=vers.count) if vers else "unknown"
    step = re.search(r"(\d[\d_]*)", src[src.find("执行步数超过上限") - 200 : src.find("执行步数超过上限") + 10]) if "执行步数超过上限" in src else None
    step_limit = None
    for pat in (r"MAX_STEPS\s*=\s*([\d_]+)", r"default:\s*\{[^}]*?steps:\s*([\d_]+)", r"\bn\s*>\s*([\d_]{5,})", r"步数超过上限[^0-9]{0,40}([\d_]{5,})"):
        m = re.search(pat, src)
        if m:
            step_limit = int(m.group(1).replace("_", ""))
            break
    libs_in_load = sorted({"#" + k for k in extract_libraries(src)})
    return {"version": version, "step_limit": step_limit, "loadable_libraries": libs_in_load}


def fmt_sig(f):
    if not f["params"]:
        return f["name"] + "(—)"
    return f["name"] + "(" + ", ".join(f"{p['name'] or '_'}:{p['type']}" for p in f["params"]) + ")"


# 全局函数走 low==='xxx' 分支，没有 G() 注册表可供解析，这里人工维护（已按 v2.2.0 实测）。
GLOBALS = [
    ("Def(x)", "容器深度 <int>"),
    ("Div(a:int, b:int)", "整数除；Div(7,2)=3（不是运算符）"),
    ("Len(x)", "str/array 长度；Len(\"Hello\")=5"),
    ("Mod(a:int, b:int)", "取余；Mod(7,2)=1（不是运算符）"),
    ("Num(s:str)", "串转数"),
    ("Rand(a, b, digits:int)", "digits=小数位 0–12，不是种子，不可复现"),
    ("Round(x:real, d?:int)", "四舍五入到 d 位"),
    ("RoundDown(x:real, d?:int)", "向下取到 d 位"),
    ("RoundUp(x:real, d?:int)", "向上取到 d 位"),
    ("Str(x)", "数转串"),
    ("Cut<T>(源, 起始:int, 长度:int)", "通用切片，必须带类型参数，起始 1 基；Cut<str>(\"Hello\",2,1)=\"e\""),
]

LIB_TITLES = {
    "Engraphics": "图形 #Engraphics",
    "Engames": "交互与游戏 #Engames",
    "Enmusic": "音乐 #Enmusic",
    "Enfonts": "字体 #Enfonts",
    "Enfile": "虚拟文件 #Enfile",
    "Enmaths": "数学 #Enmaths",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--out", default=None, help="references 目录；给定则写文件")
    ap.add_argument("--json", default=None, help="额外导出一份完整 JSON")
    ap.add_argument("--diff", default=None, help="与旧 api_surface.json 比较，输出漂移")
    args = ap.parse_args()

    src = open(args.html, encoding="utf-8").read()
    funcs = extract_functions(src)
    libs = extract_libraries(src)
    meta = extract_meta(src)
    surface = {"meta": meta, "libraries": libs, "functions": funcs, "global_calls": extract_globals(src)}

    print(f"文件: {args.html}")
    print(f"版本: {meta['version']}  步数上限: {meta['step_limit']}  库函数: {len(funcs)}  库: {len(libs)}")
    for lib, names in libs.items():
        print(f"  LIB_{lib}: {len(names)} 个")

    if args.diff and os.path.exists(args.diff):
        old = json.load(open(args.diff, encoding="utf-8"))
        old_names = {(f["name"], len(f["params"])) for f in old.get("functions", [])}
        new_names = {(f["name"], len(f["params"])) for f in funcs}
        added, removed = sorted(new_names - old_names), sorted(old_names - new_names)
        print("\n漂移对比:")
        print("  新增:", added or "无")
        print("  移除/改参:", removed or "无")
        if old.get("meta", {}).get("version") != meta["version"]:
            print(f"  版本: {old['meta'].get('version')} -> {meta['version']}")

    if args.out:
        os.makedirs(args.out, exist_ok=True)
        json.dump(surface, open(os.path.join(args.out, "api_surface.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        lines = [f"# Enclavis 函数签名表（由 extract_api.py 从工作台 v{meta['version']} 直接导出）", "",
                 f"> 库函数 {len(funcs)} 个；`?` 表示可选；参数按顺序传。生成用脚本，不要手改。", ""]
        by_lib = {}
        for lib, names in libs.items():
            for f in funcs:
                if f["name"] in names:
                    by_lib.setdefault(lib, []).append(f)
        for lib, items in by_lib.items():
            lines.append(f"## {LIB_TITLES.get(lib, lib)}")
            lines.append("")
            lines.append("| 签名 |")
            lines.append("|---|")
            for f in sorted(items, key=lambda x: x["name"].lower()):
                lines.append(f"| `{fmt_sig(f)}` |")
            lines.append("")
        lines.append("## 全局函数（不需 Load，人工维护，已实测）")
        lines.append("")
        lines.append("| 签名 | 说明 |")
        lines.append("|---|---|")
        for sig, desc in GLOBALS:
            lines.append(f"| `{sig}` | {desc} |")
        lines.append("")
        open(os.path.join(args.out, "signatures.md"), "w", encoding="utf-8").write("\n".join(lines))
        print(f"\n已写入 {args.out}/signatures.md 与 api_surface.json")

    if args.json:
        json.dump(surface, open(args.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    sys.exit(main())
