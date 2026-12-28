#!/usr/bin/env python3
"""在无头 Chromium 里跑一段 Enclavis 代码，把输出面板原文打回 stdout。

用法:
    python3 run_enclavis.py <workbench.html> <code.encl> [--timeout SEC] [--raw]

退出码:
    0  运行结束（含程序自己报的语言错误；错误原文会出现在输出里）
    1  环境问题（找不到 chromium / 页面加载失败 / 超时）
    2  参数问题

要点:
    * 必须给页面注入 `*{transition:none!important}`，否则读到的可能是过渡中间态。
    * 代码里不要放 `While TRUE` 这类无出口循环，会拖死进程；要测死循环请调小 --timeout。
    * 输出面板末尾会带 `[程序结束 · 共 N 步]` 或 `[程序结束 · 共 N 行]`，用它做 golden 比对。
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


def build_page(html_path, code):
    src = open(html_path, encoding="utf-8").read()
    payload = json.dumps(code)
    inject = """
<style>*{transition:none!important}</style>
<script>
(function(){
  var CODE = %s;
  function go(){
    try{
      var ed = document.querySelector('#editor');
      ed.value = CODE;
      ed.dispatchEvent(new Event('input', {bubbles:true}));
      document.querySelector('#btnRun').click();
    }catch(e){ document.title = 'RUNERR|' + String(e); return; }
    var t0 = Date.now();
    var tick = setInterval(function(){
      var stopped = document.querySelector('#btnStop');
      var running = stopped && !stopped.disabled;
      if(!running || Date.now()-t0 > 60000){
        clearInterval(tick);
        var out = document.querySelector('.out');
        var text = out ? out.innerText : 'NOOUT';
        document.title = 'RUN|' + btoa(unescape(encodeURIComponent(text)));
      }
    }, 120);
  }
  if(document.readyState === 'complete') setTimeout(go, 200); else window.addEventListener('load',function(){setTimeout(go,200)});
})();
</script>
""" % payload
    return src.replace("</body>", inject + "</body>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("code_file")
    ap.add_argument("--timeout", type=int, default=90)
    ap.add_argument("--raw", action="store_true", help="连 title 标记一起打印")
    args = ap.parse_args()

    chrome = find_chromium()
    if not chrome:
        print("[环境错误] 找不到 chromium/chrome，无法运行验证", file=sys.stderr)
        return 1
    code = open(args.code_file, encoding="utf-8").read()
    page = build_page(args.html, code)
    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    tmp.write(page)
    tmp.close()
    try:
        proc = subprocess.run(
            [chrome, "--headless=new", "--no-sandbox", "--disable-gpu",
             "--window-size=1440,900",
             f"--virtual-time-budget={min(args.timeout, 120) * 1000}",
             "--dump-dom", "file://" + tmp.name],
            capture_output=True, text=True, timeout=args.timeout + 30,
        )
    except subprocess.TimeoutExpired:
        print("[环境错误] 运行超时（代码可能有无法退出的循环）", file=sys.stderr)
        return 1
    finally:
        os.unlink(tmp.name)

    m = re.search(r"<title>(RUN\|[^<]*|RUNERR\|[^<]*)</title>", proc.stdout)
    if not m:
        print("[环境错误] 页面没有回传结果，检查 HTML 是否是完整工作台", file=sys.stderr)
        return 1
    title = m.group(1)
    if title.startswith("RUNERR|"):
        print("[环境错误] 注入脚本失败: " + title[7:], file=sys.stderr)
        return 1
    text = base64.b64decode(title[4:]).decode("utf-8")
    if args.raw:
        print(repr(title))
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
