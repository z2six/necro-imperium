import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';
const profiles = JSON.parse(readFileSync('game/src/dev/profiles.json', 'utf8'));
const pick = process.argv[2] ?? 'r3';
const st = profiles.find(p => p.id === pick).state; st.tut.done = true; st.lastSeen = Date.now(); st.settings.autoHide = false;
function checksum(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); }
const body = JSON.stringify(st); const packed = JSON.stringify({ c: checksum(body), body });
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3, hasTouch: true, isMobile: true });
await ctx.addInitScript(([k, v]) => { if (!sessionStorage.getItem('seeded')) { localStorage.setItem(k, v); sessionStorage.setItem('seeded', '1'); } }, ['necro.prod.save', packed]);
const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto('http://localhost:8765/'); await p.waitForTimeout(6000);
const out = process.argv[3];
await p.screenshot({ path: `${out}-1-battle.png` });
for (const [i, t] of [[2, 'legion'], [3, 'relics'], [4, 'throne'], [5, 'shop']]) {
  await p.evaluate(() => { const a = document.getElementById('app'); if (!a.classList.contains('open')) document.getElementById('handle').click(); });
  await p.waitForTimeout(600); await p.click('#tab-' + t).catch(e => errs.push('tab ' + t));
  await p.waitForTimeout(1500); await p.screenshot({ path: `${out}-${i}-${t}.png` });
}
console.log(errs.join('\n') || 'ok'); await b.close();
