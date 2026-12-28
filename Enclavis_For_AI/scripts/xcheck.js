#!/usr/bin/env node
/* 跨目标执行比对：同一段 Enclavis 代码，解释器 / JS / Python / C++ / Java / C# 真跑一遍，逐字比对。
   用例在 xcases/*.encl（来自独立审查的 R1–R12 最小复现；R8 是图形接口，属「非 JS 目标应当报错」，
   不参与等价比较，见 README）。

   用法:
     node xcheck.js <工作台.html> [--json] [--keep]
   退出码: 0 全部一致; 1 有 DIFF; 2 参数/结构问题
   依赖: node（本脚本）、python3、g++、javac（或 ECJ：$ENCL_ECJ 或 ~/.local/ecj.jar）、dotnet（缺了就 SKIP 对应目标，不算失败）
   环境变量: ENCL_ECJ=<ecj.jar 路径>  ENCL_DOTNET=<dotnet 可执行文件路径>
*/
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync, spawnSync } = require('child_process');

const here = __dirname;
const args = process.argv.slice(2);
const htmlPath = args.find(a => !a.startsWith('--'));
const asJson = args.includes('--json');
if (!htmlPath) { console.error('用法: node xcheck.js <工作台.html> [--json]'); process.exit(2); }

const html = fs.readFileSync(htmlPath, 'utf8');

/* ---- 1. 解释器核心 ---- */
const ca = html.indexOf('/*@CORE-START*/'), cb = html.indexOf('/*@CORE-END*/');
if (ca < 0 || cb < 0) { console.error('FAIL 找不到 /*@CORE-START*/ … /*@CORE-END*/'); process.exit(2); }
eval(html.slice(ca, cb + '/*@CORE-END*/'.length));

/* ---- 2. 转译器 IIFE ---- */
global.window = globalThis;
const anchor = html.indexOf('const EN = window.Enclavis;');
if (anchor < 0) { console.error('FAIL 找不到转译器入口'); process.exit(2); }
const s0 = html.lastIndexOf('(function', anchor), e0 = html.indexOf('})();', anchor);
global.document = { getElementById: () => null, querySelector: () => null, addEventListener: () => {} };
global.localStorage = { getItem: () => null, setItem: () => {} };
eval(html.slice(s0, e0 + 5));

function runtimeText(lang) {
  const id = 't-rt' + (lang === 'cpp' ? 'cpp' : lang);
  const m = html.match(new RegExp('<script type="text/plain" id="' + id + '">([\\s\\S]*?)<\\/script>'));
  return m ? m[1] : '';
}

/* ---- 3. 归一化：抹掉端差异（行号、错误前缀、栈） ---- */
function norm(t) {
  return String(t || '')
    .replace(/\r/g, '')
    .split('\n')
    .map(l => l
      .replace(/^\[错误\]\s*(第 \d+ 行：)?/, '')
      .replace(/^(语法错误|参数错误|类型错误|语义错误|运行错误|输入错误|系统错误)：/, '')
      .replace(/^(Err:|Error:|what\(\):)\s*/, '')
      .replace(/^\s*at .*/, '')
      .replace(/^\s*\^+\s*$/, '')
      .replace(/\s+$/, ''))
    .filter(l => l
      && !/^\[程序结束/.test(l)
      && !/^\[步数/.test(l)
      && !/^\[steps/.test(l)
      && !/^Node\.js/.test(l)
      && !/^Traceback/.test(l)
      && !/^terminate called/.test(l)
      && !/^\s*(File|raise|rt\.|err\(|function err)/.test(l))
    .join('\n')
    .trim();
}

function which(bin) { const r = spawnSync('sh', ['-c', 'command -v ' + bin]); return r.status === 0; }
function findEcj() {
  if (process.env.ENCL_ECJ && fs.existsSync(process.env.ENCL_ECJ)) return process.env.ENCL_ECJ;
  const home = os.homedir() + '/.local/ecj.jar';
  if (fs.existsSync(home)) return home;
  return null;
}
function findDotnet() {
  for (const c of [process.env.ENCL_DOTNET, '/home/user/.local/dotnet/dotnet', '/usr/share/dotnet/dotnet', '/usr/bin/dotnet'])
    if (c && fs.existsSync(c)) return c;
  if (which('dotnet')) return 'dotnet';
  return null;
}
const ECJ = findEcj(), DOTNET = findDotnet();
const has = { js: true, py: which('python3'), cpp: which('g++'),
              java: which('javac') || (ECJ && which('java')),
              cs: !!DOTNET };

const TARGETS = ['js', 'py', 'cpp', 'java', 'cs'];
const CS_PROJ = [
  '<Project Sdk="Microsoft.NET.Sdk">',
  '  <PropertyGroup>',
  '    <OutputType>Exe</OutputType>',
  '    <TargetFramework>net8.0</TargetFramework>',
  '    <ImplicitUsings>disable</ImplicitUsings>',
  '    <Nullable>disable</Nullable>',
  '    <AssemblyName>Main</AssemblyName>',
  '    <NoWarn>CS0168;CS0219;CS0414</NoWarn>',
  '  </PropertyGroup>',
  '</Project>', ''].join('\n');
const work = fs.mkdtempSync(path.join(os.tmpdir(), 'encl-xcheck-'));
const files = fs.readdirSync(path.join(here, 'xcases')).filter(f => f.endsWith('.encl')).sort();
const rows = [];

for (const f of files) {
  const id = f.split('-')[0];
  const src = fs.readFileSync(path.join(here, 'xcases', f), 'utf8');
  /* 用例可以用 `// xcheck: js` 限定只比某些目标（图形 / 音频类只在 JS 有实现） */
  const onlyM = src.match(/\/\/\s*xcheck:\s*([a-z\s,]+)/i);
  let only = onlyM ? onlyM[1].split(/[\s,]+/).filter(Boolean) : null;
  /* v2.4.2：`// xcheck: reject …` = 这个程序必须被拒绝（解释器报错 + 每个目标转译期就拒绝）。
     用来锁「类型明确不符」这类契约：不允许某一端静默算出 TRUE / 1x / NaN。 */
  const reject = !!(only && only.indexOf("reject") >= 0);
  if (only) only = only.filter(x => x !== "reject" && x !== "all");
  if (only && !only.length) only = null;
  const base = Enclavis.interpret(src, '');
  const want = norm(base.output + '\n' + (base.error || ''));
  const row = { id, name: f, targets: {} };
  if (reject) {
    /* 契约：解释器报错 + 五个目标都在转译期拒绝；文案不要求逐字相同（一端运行期、一端转译期） */
    row.targets.interp = base.error ? 'OK' : 'FAIL(解释器放行)';
    if (!base.error) row.diff = { interp: { want: '解释器报错', got: want.slice(0, 300) } };
  }

  for (const lang of TARGETS) {
    if (only && only.indexOf(lang) < 0) { row.targets[lang] = 'N/A'; continue; }
    if (!has[lang]) { row.targets[lang] = 'SKIP'; continue; }
    let code;
    try {
      const r = window.EN_TRANSPILE(src, lang);
      if (r.error) { row.targets[lang] = reject ? 'OK(已拒绝)' : '转译失败'; continue; }
      if (reject) { row.targets[lang] = 'FAIL(放行)'; row.diff = row.diff || {}; row.diff[lang] = { want: '转译期拒绝', got: '生成了代码' }; continue; }
      code = runtimeText(lang) + '\n' + r.code;
    } catch (err) { row.targets[lang] = '转译抛异常：' + err.message; continue; }
    const fp = path.join(work, id + '.' + (lang === 'py' ? 'py' : lang === 'cpp' ? 'cpp' : 'js'));
    fs.writeFileSync(fp, code, 'utf8');
    let out = '';
    if (lang === 'js') out = spawnSync('node', [fp], { encoding: 'utf8', timeout: 60000 });
    else if (lang === 'py') out = spawnSync('python3', [fp], { encoding: 'utf8', timeout: 60000 });
    else if (lang === 'cpp') {
      const bin = path.join(work, id + '.bin');
      const cc = spawnSync('g++', ['-std=c++17', '-O1', '-o', bin, fp], { encoding: 'utf8', timeout: 180000 });
      if (cc.status !== 0) { row.targets[lang] = '编译失败'; continue; }
      out = spawnSync(bin, [], { encoding: 'utf8', timeout: 60000 });
    }
    else if (lang === 'java') {
      const dir = path.join(work, 'j' + id); fs.mkdirSync(dir, { recursive: true });
      fs.writeFileSync(path.join(dir, 'Main.java'), code, 'utf8');
      /* 统一编到 class 55（Java 11）：11 / 17 / 25 的 JRE 都能直接跑 */
      const cc = which('javac')
        ? spawnSync('javac', ['-nowarn', '--release', '11', '-encoding', 'UTF-8', 'Main.java'], { cwd: dir, encoding: 'utf8', timeout: 180000 })
        : spawnSync('java', ['-jar', ECJ, '-nowarn', '-source', '11', '-target', '11', '-encoding', 'UTF-8', 'Main.java'], { cwd: dir, encoding: 'utf8', timeout: 180000 });
      if (cc.status !== 0) { row.targets[lang] = '编译失败' + (asJson ? '：' + String(cc.stderr || cc.stdout).slice(0, 300) : ''); continue; }
      out = spawnSync('java', ['-cp', dir, 'Main'], { encoding: 'utf8', timeout: 60000 });
    }
    else {
      const dir = path.join(work, 'c' + id); fs.mkdirSync(dir, { recursive: true });
      fs.writeFileSync(path.join(dir, 'Main.cs'), code, 'utf8');
      fs.writeFileSync(path.join(dir, 'Main.csproj'), CS_PROJ, 'utf8');
      const env = Object.assign({}, process.env, { DOTNET_CLI_TELEMETRY_OPTOUT: '1', DOTNET_NOLOGO: '1', DOTNET_CLI_HOME: dir, DOTNET_SKIP_FIRST_TIME_EXPERIENCE: '1' });
      const cc = spawnSync(DOTNET, ['build', '-v', 'q', '--nologo', '-o', path.join(dir, 'bin')], { cwd: dir, env, encoding: 'utf8', timeout: 240000 });
      if (cc.status !== 0) { row.targets[lang] = '编译失败' + (asJson ? '：' + String(cc.stdout || cc.stderr).slice(-400) : ''); continue; }
      out = spawnSync(DOTNET, [path.join(dir, 'bin', 'Main.dll')], { env, encoding: 'utf8', timeout: 60000 });
    }
    const got = norm((out.stdout || '') + '\n' + (out.stderr || ''));
    row.targets[lang] = got === want ? 'OK' : 'DIFF';
    if (got !== want && row.targets[lang] === 'DIFF') row.diff = row.diff || {};
    if (row.targets[lang] === 'DIFF') row.diff[lang] = { want: want.slice(0, 400), got: got.slice(0, 400) };
  }
  row.verdict = Object.values(row.targets).some(v => !/^OK/.test(v) && v !== 'SKIP' && v !== 'N/A') ? 'FAIL' : 'OK';
  rows.push(row);
}

const bad = rows.filter(r => r.verdict === 'FAIL').length;
if (asJson) console.log(JSON.stringify({ rows, fail: bad }, null, 2));
else {
  for (const r of rows) {
    const t = TARGETS.map(l => l + ':' + (r.targets[l] || '-')).join('|');
    console.log((r.verdict === 'OK' ? 'OK   ' : 'FAIL ') + r.id.padEnd(3) + ' ' + t);
    if (r.diff) for (const l of Object.keys(r.diff)) {
      console.log('      ' + l + ' 期望: ' + JSON.stringify(r.diff[l].want));
      console.log('      ' + l + ' 实际: ' + JSON.stringify(r.diff[l].got));
    }
  }
  console.log('-- 跨目标执行比对：' + (rows.length - bad) + '/' + rows.length + ' 组一致');
}
process.exit(bad ? 1 : 0);
