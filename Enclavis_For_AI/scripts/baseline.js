#!/usr/bin/env node
/* 18 个内置示例的「刀口基线」：直接从 HTML 里取 SAMPLES 逐个跑，和 baseline/NN.out 逐字比对。
   需要预设输入的示例把输入放在 baseline/NN.in（与 .out 同名）。

   用法:
     node baseline.js <工作台.html>              # 比对
     node baseline.js <工作台.html> --write      # 用当前输出重写 baseline（改示例后才会用到）
     node baseline.js <工作台.html> --json

   退出码: 0 全部一致（随机类示例按 SKIP 计）; 1 有不一致; 2 参数/结构问题
*/
const fs = require('fs');
const path = require('path');

const here = __dirname;
const BASE = path.join(here, 'baseline');
const args = process.argv.slice(2);
const htmlPath = args.find(a => !a.startsWith('--'));
const doWrite = args.includes('--write');
const asJson = args.includes('--json');
if (!htmlPath) { console.error('用法: node baseline.js <工作台.html> [--write] [--json]'); process.exit(2); }

const html = fs.readFileSync(htmlPath, 'utf8');

/* ---- 1. 解释器核心（CORE 标记之间） ---- */
const ca = html.indexOf('/*@CORE-START*/'), cb = html.indexOf('/*@CORE-END*/');
if (ca < 0 || cb < 0) { console.error('FAIL 找不到 /*@CORE-START*/ … /*@CORE-END*/'); process.exit(2); }
eval(html.slice(ca, cb + '/*@CORE-END*/'.length));

/* ---- 2. SAMPLES（字符串感知的括号扫描，避免把示例代码里的 ] 当结构） ---- */
function extractSamples(src) {
  const anchor = src.indexOf('const SAMPLES = [');
  if (anchor < 0) throw new Error('找不到 const SAMPLES = [');
  let i = src.indexOf('[', anchor), depth = 0, q = null, esc = false;
  const start = i;
  for (; i < src.length; i++) {
    const c = src[i];
    if (q) {
      if (esc) { esc = false; continue; }
      if (c === '\\') { esc = true; continue; }
      if (c === q) q = null;
      continue;
    }
    if (c === '"' || c === "'" || c === '`') { q = c; continue; }
    if (c === '[') depth++;
    else if (c === ']') { depth--; if (depth === 0) return JSON.parse(src.slice(start, i + 1)); }
  }
  throw new Error('SAMPLES 数组没有闭合');
}
const SAMPLES = extractSamples(html);

/* 随机类示例：步数/输出每次都不一样，只做「能跑完」检查 */
const NONDET = {
  11: '随机驱动（步数每次不同）',
  13: '交互循环（Frames 永不退出，无头跑到 120 万步上限）',
  18: '末行含随机数（只比步数之外的前缀，见下方 PREFIX 标记）'
};

function norm(s) {
  return String(s || '')
    .replace(/\r/g, '')
    .replace(/[ \t]+$/gm, '')
    .replace(/\n+$/, '');
}

if (!fs.existsSync(BASE)) fs.mkdirSync(BASE, { recursive: true });

const rows = [];
for (const s of SAMPLES) {
  const id = String(s.n || '').slice(0, 2) || String(SAMPLES.indexOf(s) + 1);
  const name = s.n || '';
  const inpFile = path.join(BASE, id + '.in');
  const outFile = path.join(BASE, id + '.out');
  const inp = fs.existsSync(inpFile) ? fs.readFileSync(inpFile, 'utf8') : '';
  let r;
  try { r = Enclavis.interpret(s.c, inp); }
  catch (e) { rows.push({ id, name, status: 'FAIL', why: '解释器抛异常：' + (e && e.message) }); continue; }
  const body = norm(r.output);
  const err = r.error ? norm(r.error) : '';

  const forced = (process.env.BASE_FORCE || '').split(',').includes(id);
  if (!forced && (NONDET[id] || NONDET[String(Number(id))])) {
    /* 随机 / 交互类：有 .out 就比「除最后一行之外的前缀」，没有就只要求能跑完 */
    let extra = '';
    let bad = false;
    if (fs.existsSync(outFile)) {
      const want = fs.readFileSync(outFile, 'utf8');
      const m = want.match(/^steps=(\d+)([\s\S]*?)\n---\n([\s\S]*)$/);
      if (m) {
        /* 含随机数的行（Rand / 掷骰子）不比；其余逐字比 */
        const keep = (t) => norm(t).split('\n').filter(l => !/Rand|掷骰子/.test(l));
        const wl = keep(m[3]), gl = keep(body);
        const wSteps2 = Number(m[1]);
        if (wl.join('\n') !== gl.join('\n')) { bad = true; extra = '｜前缀不同'; }
        else if (wSteps2 !== r.steps) { extra = '｜步数 ' + r.steps + '/' + wSteps2; }
        else extra = '｜除随机行外逐字一致';
      }
    }
    rows.push(bad
      ? { id, name, status: 'FAIL', why: NONDET[id] + extra }
      : { id, name, status: 'SKIP', why: NONDET[id] + extra + (err ? '｜仍报错：' + err : '') });
    continue;
  }

  if (doWrite) {
    fs.writeFileSync(outFile, 'steps=' + r.steps + (err ? '\n#error\n' + err : '') + '\n---\n' + body + '\n', 'utf8');
    rows.push({ id, name, status: 'WRITE', why: 'steps=' + r.steps + (err ? '（含错误）' : '') });
    continue;
  }

  if (!fs.existsSync(outFile)) { rows.push({ id, name, status: 'FAIL', why: '缺 baseline/' + id + '.out（先 --write）' }); continue; }
  const want = fs.readFileSync(outFile, 'utf8');
  const m = want.match(/^steps=(\d+)([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!m) { rows.push({ id, name, status: 'FAIL', why: 'baseline/' + id + '.out 格式坏了' }); continue; }
  const wSteps = Number(m[1]);
  const wErrRaw = m[2].replace(/^\n+/, '');
  const wErr = (wErrRaw.match(/^#error\n([\s\S]*)$/) || [, ''])[1];
  const wBody = norm(m[3]);
  const same = wSteps === r.steps && wBody === body && norm(wErr) === err;
  rows.push(same ? { id, name, status: 'OK', why: 'steps=' + r.steps }
                 : { id, name, status: 'FAIL', why: 'steps ' + r.steps + '/' + wSteps + (wBody === body ? '' : '｜输出不同') + (norm(wErr) === err ? '' : '｜错误行不同') });
}

const bad = rows.filter(r => r.status === 'FAIL').length;
const okN = rows.filter(r => r.status === 'OK').length;
const skipN = rows.filter(r => r.status === 'SKIP').length;

if (asJson) console.log(JSON.stringify({ rows, ok: okN, fail: bad, skip: skipN }, null, 2));
else {
  for (const r of rows) console.log((r.status === 'OK' ? 'OK   ' : r.status === 'SKIP' ? 'SKIP ' : r.status === 'WRITE' ? 'WROTE' : 'FAIL ') + String(r.id).padStart(2, '0') + '  ' + r.why);
  console.log('-- 18 示例基线：' + okN + ' 一致 · ' + bad + ' 不一致 · ' + skipN + ' 跳过');
}
process.exit(bad ? 1 : 0);
