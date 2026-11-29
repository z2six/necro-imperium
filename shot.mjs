import { chromium } from 'playwright';
const [,, url, out, w, h, dpr, script] = process.argv;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: +w, height: +h }, deviceScaleFactor: +dpr, hasTouch: true, isMobile: true });
const p = await ctx.newPage();
const logs = [];
p.on('console', m => logs.push(m.type() + ': ' + m.text())); p.on('pageerror', e => logs.push('PAGEERROR ' + e.message));
await p.goto(url); await p.waitForTimeout(3500);
if (script) { const steps = JSON.parse(script); for (const s of steps) {
  if (s.click) { try { await p.click(s.click, { timeout: 2000 }); } catch (e) { logs.push('click fail ' + s.click); } }
  if (s.eval) { try { logs.push('eval: ' + JSON.stringify(await p.evaluate(s.eval))); } catch (e) { logs.push('eval fail ' + e.message); } }
  if (s.wait) await p.waitForTimeout(s.wait);
  if (s.shot) await p.screenshot({ path: s.shot });
} }
await p.screenshot({ path: out });
console.log(logs.join('\n'));
await b.close();
