#!/usr/bin/env node
/* 非法控制流的前置诊断核验：转译器必须在翻译前就拒绝「循环外的 Break/Continue」和「函数外的 Return」，
   而不是把问题留给 JS/Python 的原生 SyntaxError。合法用法不能被误杀。
   用法: node ctlcheck.js <工作台.html>
   退出码: 0 全绿; 1 有 FAIL; 2 参数/结构问题
*/
const fs = require('fs');
const htmlPath = process.argv[2];
if (!htmlPath) { console.error('用法: node ctlcheck.js <工作台.html>'); process.exit(2); }
const html = fs.readFileSync(htmlPath, 'utf8');

const ca = html.indexOf('/*@CORE-START*/'), cb = html.indexOf('/*@CORE-END*/');
if (ca < 0 || cb < 0) { console.error('FAIL 找不到 CORE 标记'); process.exit(2); }
eval(html.slice(ca, cb + '/*@CORE-END*/'.length));
global.window = globalThis;
const anchor = html.indexOf('const EN = window.Enclavis;');
if (anchor < 0) { console.error('FAIL 找不到转译器入口'); process.exit(2); }
const s0 = html.lastIndexOf('(function', anchor), e0 = html.indexOf('})();', anchor);
global.document = { getElementById: () => null, querySelector: () => null, addEventListener: () => {} };
global.localStorage = { getItem: () => null, setItem: () => {} };
eval(html.slice(s0, e0 + 5));

const cases = [
  ['循环外 Break 必须被拒', 'Start[Main]\n\tBreak\nEnd[Main]', true],
  ['循环外 Exit 必须被拒', 'Start[Main]\n\tExit\nEnd[Main]', true],
  ['循环外 Continue 必须被拒', 'Start[Main]\n\tContinue\nEnd[Main]', true],
  ['函数外 Return 必须被拒', 'Start[Main]\n\tReturn 1\nEnd[Main]', true],
  ['循环里的 Break 必须放行', 'Start[Main]\n\tClaim i\n\t\tType <int>\n\tFor i Is 0 To 3\n\t\tPrint i, nxtl\n\t\tBreak\nEnd[Main]', false],
  ['函数里的 Return 必须放行', 'Start[Main]\n\tClaim f\n\t\tType <func>\n\t\tStructure (x <int>)\n\t\tReturntype <int>\n\t\tReturn x\n\tPrint f(3), nxtl\nEnd[Main]', false],
];

let fail = 0;
for (const [name, src, shouldFail] of cases) {
  let rejected = false, msg = '';
  for (const lang of ['js', 'py', 'cpp']) {
    let r;
    try { r = window.EN_TRANSPILE(src, lang); } catch (e) { r = { error: e, code: '' }; }
    const bad = !!r.error;
    if (lang === 'js') rejected = bad;
    if (bad !== shouldFail) { console.log('FAIL  ' + name + '（' + lang + '）' + (bad ? '被拒：' + (r.error.message || r.error) : '被放行')); fail++; }
    msg = bad ? (r.error.message || String(r.error)) : 'ok';
  }
  if (rejected === shouldFail) console.log('OK    ' + name + ' → ' + msg);
}
console.log('-- 非法控制流前置诊断：' + (cases.length - fail) + '/' + cases.length + ' 组符合预期');
process.exit(fail ? 1 : 0);
