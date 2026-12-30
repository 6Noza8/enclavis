#!/usr/bin/env python3
"""无头跑一遍工作台的「批量自检」，把版本号和自检基线打回 stdout。

用途：升级工作台（换新 HTML）后，用一条命令确认
  ① 版本号变了没有；
  ② 转译器 6 示例 × 5 语言是否仍然 0 错误、0 语法异常、0 往返失败。
它不修改 HTML，也不依赖界面截图。

用法:
    python3 audit_workbench.py <workbench.html> [--timeout SEC] [--json] [--lang en]

退出码:
    0  自检跑完（表里有错误也返回 0，看输出判断）
    1  环境问题（找不到 chromium / 页面没有回传）
    2  参数问题

基线（v2.4.3 实测）:
    版本 2.4.3 ｜ 6 个示例 × 5 种目标语言 = 30 次转译 · 错误 0 · 提示 60 · 语法/括号异常 0 · 往返失败 0
    （提示数必须等于 VERSION.json 的 baselines.audit.notices；06 行四个非 JS 目标各 okw15）
"""
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

CHROMIUM_CANDIDATES = [
    "/usr/local/bin/chromium", "/usr/bin/chromium", "/usr/bin/chromium-browser",
    "/usr/bin/google-chrome", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_chromium():
    for c in CHROMIUM_CANDIDATES:
        if os.path.exists(c):
            return c
    for name in ("chromium", "chromium-browser", "google-chrome", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    return None


def build_page(html_path, lang):
    src = open(html_path, encoding="utf-8").read()
    inject = """
<style>*{transition:none!important;animation:none!important}</style>
<script>
(function(){
  try{ localStorage.setItem("enclavis:lang", %s); }catch(e){}
  function pack(o){ return 'AUD|' + btoa(unescape(encodeURIComponent(JSON.stringify(o)))); }
  function go(){
    try{ if(%s === 'en' && typeof window.setLang === 'function') window.setLang('en'); }catch(e){}
    var ver = (document.querySelector('.ver')||{}).textContent || '?';
    var btn = document.querySelector('.wbmodes button[data-view="trans"]');
    if(!btn){ document.title = pack({err:'找不到 Transpiler 切换按钮 .wbmodes [data-view=trans]'}); return; }
    btn.click();
    setTimeout(function(){
      var audit = document.getElementById('t-btnAudit');
      if(!audit){ document.title = pack({err:'找不到自检按钮 #t-btnAudit'}); return; }
      audit.click();
      var t0 = Date.now(), last = '', stable = 0;
      var tick = setInterval(function(){
        var out = document.getElementById('t-output');
        var txt = out ? out.innerText : '';
        if(txt && txt === last) stable++; else stable = 0;
        last = txt;
        var done = /往返失败|round-trip failures/i.test(txt) && stable >= 2;
        if(done || Date.now() - t0 > 40000){
          clearInterval(tick);
          document.title = pack({ver: ver.trim(), audit: txt.trim()});
        }
      }, 150);
    }, 350);
  }
  if(document.readyState === 'complete') setTimeout(go, 250);
  else window.addEventListener('load', function(){ setTimeout(go, 250); });
})();
</script>
""" % (json.dumps(lang), json.dumps(lang))
    return src.replace("</body>", inject + "</body>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--json", action="store_true", help="输出原始 JSON")
    ap.add_argument("--lang", default="zh", choices=["zh", "en"], help="界面语言（默认 zh）")
    args = ap.parse_args()

    chrome = find_chromium()
    if not chrome:
        print("[环境错误] 找不到 chromium/chrome", file=sys.stderr)
        return 1

    page = build_page(args.html, args.lang)
    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    tmp.write(page)
    tmp.close()
    try:
        proc = subprocess.run(
            [chrome, "--headless=new", "--no-sandbox", "--disable-gpu",
             "--window-size=1440,1000",
             f"--virtual-time-budget={int(args.timeout) * 1000}",
             "--dump-dom", "file://" + tmp.name],
            capture_output=True, text=True, timeout=args.timeout + 30,
        )
    except subprocess.TimeoutExpired:
        print("[环境错误] 超时：自检没跑完", file=sys.stderr)
        return 1
    finally:
        os.unlink(tmp.name)

    m = re.search(r"<title>(AUD\|[^<]*)</title>", proc.stdout)
    if not m:
        print("[环境错误] 页面没有回传结果，检查 HTML 是否是完整工作台", file=sys.stderr)
        return 1
    data = json.loads(base64.b64decode(m.group(1)[4:]).decode("utf-8"))
    if data.get("err"):
        print("[环境错误] " + data["err"], file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0

    banner = data["audit"].splitlines()[0] if data["audit"] else "(空)"
    print("版本：" + data["ver"])
    print("自检：" + banner)
    body = [l for l in data["audit"].splitlines()[1:] if l.strip()]
    for line in body:
        print(line)
    bad = re.search(r"错误\s*(\d+)", banner)
    if bad and bad.group(1) != "0":
        print("\n[注意] 自检出现错误，逐行看上面的表", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
