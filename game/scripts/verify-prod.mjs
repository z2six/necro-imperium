// Fails the production build if any developer tooling leaked into the output.
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
const dir = process.argv[2] ?? 'dist-prod';
const MARKERS = ['DEV MENU', 'DEV ONLY', 'FakeBilling', 'FakeAds', 'fake billing', 'fake rewarded', 'devpanel', 'devbtn', 'test grants', 'SIMULATED', 'make-profiles', 'r1boss', 'presucc', 'sourceMappingURL'];
const files = []; const walk = d => { for (const f of readdirSync(d)) { const p = join(d, f); statSync(p).isDirectory() ? walk(p) : files.push(p); } }; walk(dir);
let bad = 0;
for (const f of files) {
  if (!/\.(js|html|css|json|map)$/.test(f)) continue;
  if (f.endsWith('.map')) { console.error('source map in prod output:', f); bad++; continue; }
  const s = readFileSync(f, 'utf8');
  for (const m of MARKERS) if (s.includes(m)) { console.error(`dev marker "${m}" found in ${f}`); bad++; }
  if (/assets\/dev-[\w-]+\.js/.test(s)) { console.error('reference to a dev chunk in', f); bad++; }
}
const js = files.filter(f => f.endsWith('.js'));
if (js.some(f => /dev|fake|profiles/i.test(f.split('/').pop()))) { console.error('dev chunk emitted:', js); bad++; }
if (bad) { console.error(`verify-prod: FAILED (${bad})`); process.exit(1); }
console.log(`verify-prod: OK — ${files.length} files, ${js.length} js chunk(s), no dev tooling present`);
