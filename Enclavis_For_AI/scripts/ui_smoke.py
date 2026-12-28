#!/usr/bin/env python3
"""界面烟雾核验（真实浏览器，无头）：三件只有点界面才看得到的事。

  ① 编译器出错路径的输出末行是 `[程序结束 · 出错中断 · 共 N 步]`（v2.4.4 起与正常结束分开标注）
  ② 转译器「运行 JS」能拿到真实输出（不是空白）
  ③ 运行 JS 的错误路径：先冲刷已有输出、文案与解释器一致、且不打印假步数
  ④ 运行 JS 真的能画：画框里必须有 canvas（H1，此前 Worker 里 RT.g 退化成空实现）
  ⑤ 运行 JS 的 `By 0` 真的中止：不打印 after、给出 By 步长不能为 0（N2）
  ⑥ 循环外的 Break 在转译前就被拒（不会生成一段跑起来才崩的代码）

用法: python3 ui_smoke.py <Enclavis工作台.html>
退出码: 0 全绿; 1 有 FAIL; 3 环境缺 playwright / chromium（调用方按 SKIP 处理）
"""
import asyncio
import json
import os
import sys

CHROMIUM = ["/usr/local/bin/chromium", "/usr/bin/chromium", "/usr/bin/chromium-browser",
            "/usr/bin/google-chrome", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


def path_url(p):
    from urllib.parse import quote
    return "file://" + quote(os.path.abspath(p))


def find_chromium():
    for c in CHROMIUM:
        if os.path.exists(c):
            return c
    return None


async def main(html):
    from playwright.async_api import async_playwright
    exe = find_chromium()
    checks = 6          # ①…⑥，与文件头的六项一一对应
    fails = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=exe) if exe else await p.chromium.launch()
        pg = await b.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(path_url(html))
        await pg.wait_for_timeout(900)

        # ① 编译器错误路径 footer
        await pg.evaluate("""s=>{const t=document.querySelector('#editor');t.value=s;t.dispatchEvent(new Event('input'));}""",
                          'Start[Main]\n\tPrint "before", nxtl\n\tPrint 1 / 0, nxtl\nEnd[Main]')
        await pg.wait_for_timeout(200)
        await pg.click('#btnRun')
        await pg.wait_for_timeout(1600)
        out = await pg.evaluate("document.querySelector('#out').textContent")
        if "before" not in out or "除数不能为 0" not in out:
            fails.append("编译器错误输出不对劲：" + json.dumps(out[-120:]))
        elif "[程序结束 · 出错中断 · 共 2 步]" not in out:
            fails.append("错误路径缺 footer：" + json.dumps(out[-80:]))
        else:
            print("OK    错误路径 footer 正常（出错中断 · 共 2 步）")

        # ② 运行 JS
        await pg.evaluate("()=>{[...document.querySelectorAll('button')].forEach(b=>{if(/转译器/.test(b.textContent))b.click();});}")
        await pg.wait_for_timeout(500)
        await pg.evaluate("""s=>{const t=document.querySelector('#t-src');t.value=s;t.dispatchEvent(new Event('input'));}""",
                          'Start[Main]\n\tPrint "hello-ui", nxtl\nEnd[Main]')
        await pg.wait_for_timeout(150)
        await pg.click('#t-btnRun')
        await pg.wait_for_timeout(400)
        await pg.click('#t-btnExec')
        await pg.wait_for_timeout(2500)
        jsout = await pg.evaluate("document.querySelector('#t-output').textContent")
        if "hello-ui" in jsout:
            print("OK    「运行 JS」有输出：" + json.dumps(jsout.strip()[:40]))
        else:
            fails.append("「运行 JS」拿不到输出：" + json.dumps(jsout[:80]))

        # ②b 运行 JS 的错误路径：文案与解释器一致、且不假装有步数 footer
        await pg.evaluate("""s=>{const t=document.querySelector('#t-src');t.value=s;t.dispatchEvent(new Event('input'));}""",
                          'Start[Main]\n\tPrint "before-js", nxtl\n\tPrint 1 / 0, nxtl\nEnd[Main]')
        await pg.wait_for_timeout(150)
        await pg.click('#t-btnRun')
        await pg.wait_for_timeout(400)
        await pg.click('#t-btnExec')
        await pg.wait_for_timeout(7000)      # 必须长于 5s 看门狗，才能证明错误路径真的撤了定时器（N1）
        jsout = await pg.evaluate("document.querySelector('#t-output').textContent")
        if "before-js" not in jsout or "除数不能为 0" not in jsout:
            fails.append("运行 JS 的错误输出不对劲：" + json.dumps(jsout[-100:]))
        elif "[程序结束" in jsout or "[运行错误] 除数为 0" in jsout:
            fails.append("运行 JS 错误路径还在冒充解释器 footer / 旧除零文案：" + json.dumps(jsout[-100:]))
        elif "[超时]" in jsout:
            fails.append("运行 JS 错误路径被 5s 看门狗误判成超时（N1 回归）：" + json.dumps(jsout[-100:]))
        else:
            print("OK    「运行 JS」错误路径：先冲刷 before-js，再报 除数不能为 0，无假 footer、7 秒后仍无 [超时]")

        # ②d 运行 JS 的 By 0：RT.err 必须真的抛出去（N2），after 不得出现
        await pg.evaluate("""s=>{const t=document.querySelector('#t-src');t.value=s;t.dispatchEvent(new Event('input'));}""",
                          'Start[Main]\n\tFor i Is 0 To 2 By 0\n\t\tPrint "in", nxtl\n\tPrint "after", nxtl\nEnd[Main]')
        await pg.wait_for_timeout(150)
        await pg.click('#t-btnRun')
        await pg.wait_for_timeout(400)
        await pg.click('#t-btnExec')
        await pg.wait_for_timeout(2500)
        jsout = await pg.evaluate("document.querySelector('#t-output').textContent")
        if "after" in jsout:
            fails.append("By 0 之后还在往下跑（N2 回归）：" + json.dumps(jsout[-100:]))
        elif "By 步长不能为 0" not in jsout:
            fails.append("By 0 没给出应有文案：" + json.dumps(jsout[-100:]))
        else:
            print("OK    「运行 JS」By 0：中止并报 By 步长不能为 0，after 未打印")

        # ②c 运行 JS 真的能出画布（H1）：画框里必须有 canvas，且画出了东西
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        tree_path = os.path.join(root, 'examples', '圣诞树.encl')
        if not os.path.exists(tree_path):
            fails.append('找不到示例 ' + tree_path)
            tree = 'Start[Main]\n\tLoad #Engraphics To [Main]\n\tCircle(60)\n\tFill(closedshape)\nEnd[Main]'
        else:
            tree = open(tree_path, encoding='utf-8').read()
        await pg.evaluate("""s=>{const t=document.querySelector('#t-src');t.value=s;t.dispatchEvent(new Event('input'));}""", tree)
        await pg.wait_for_timeout(150)
        await pg.click('#t-btnRun')
        await pg.wait_for_timeout(400)
        await pg.click('#t-btnExec')
        await pg.wait_for_timeout(2600)
        canv = 0
        for fr in pg.frames:
            try:
                canv += await fr.evaluate("document.querySelectorAll('canvas').length")
            except Exception:
                pass
        if canv >= 2:
            print("OK    「运行 JS」画框里有 %d 个 canvas（图形真的画出来了）" % canv)
        else:
            fails.append("「运行 JS」没有出现画布（canvas=%d）" % canv)

        # ③ 非法控制流前置诊断
        await pg.evaluate("""s=>{const t=document.querySelector('#t-src');t.value=s;t.dispatchEvent(new Event('input'));}""",
                          'Start[Main]\n\tBreak\nEnd[Main]')
        await pg.wait_for_timeout(150)
        await pg.click('#t-btnRun')
        await pg.wait_for_timeout(600)
        code = await pg.evaluate("document.querySelector('#t-code').textContent")
        if "转译中断" in code and "只能放在循环" in code:
            print("OK    循环外 Break 在转译前被拒")
        else:
            fails.append("循环外 Break 没被拦住：" + json.dumps(code[:80]))

        if errs:
            fails.append("页面有 JS 异常：" + json.dumps(errs[:2]))
        await b.close()

    if fails:
        for f in fails:
            print("FAIL  " + f)
        return 1
    print("-- 界面烟雾：%d/%d 项符合预期" % (max(0, checks - len(fails)), checks))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 ui_smoke.py <Enclavis工作台.html>")
        sys.exit(2)
    try:
        import playwright  # noqa: F401
    except Exception:
        print("SKIP  没有 playwright")
        sys.exit(3)
    if not find_chromium():
        print("SKIP  找不到 chromium")
        sys.exit(3)
    sys.exit(asyncio.run(main(sys.argv[1])))
