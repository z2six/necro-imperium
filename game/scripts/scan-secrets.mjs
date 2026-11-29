// Fails if anything secret-looking is in the source tree (guidelines 5.7, checklist M8). Run from game/: node scripts/scan-secrets.mjs ..
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';
const root = process.argv[2] ?? '..';
const SKIP_DIR = new Set(['node_modules', '.git', '.gradle', 'build', 'dist', 'dist-dev', 'dist-prod', 'out', 'shots', 'art', 'public']);
const SKIP_FILE = new Set(['.env', 'local.properties', 'package-lock.json']); // .env/local.properties are never packaged (see AGENTS.md)
const BAD_FILES = /\.(keystore|jks|p12|pem|pk8)$|service[-_]?account.*\.json$/i;
const PATTERNS = [
  [/-----BEGIN [A-Z ]*PRIVATE KEY-----/, 'private key block'],
  [/"private_key"\s*:/, 'service-account key'],
  [/hk_[a-z0-9-]+_[A-Za-z0-9]{12,}/, 'hub app key'],
  [/storePassword\s+['"][^'"]+['"]/, 'hard-coded keystore password'],
  [/--ks-pass\s+pass:/, 'keystore password on a command line'],
  [/ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}/, 'GitHub token'],
  [/sk-ant-[A-Za-z0-9-]{20,}/, 'Anthropic key'],
];
// Firebase/Google API keys (AIza...) are public client identifiers; they are allowed only in the shipped config files.
const API_KEY = /AIza[0-9A-Za-z_-]{35}/; const API_KEY_OK = /google-services\.json$/;
let bad = 0, files = 0;
const walk = d => { for (const f of readdirSync(d)) {
  const p = join(d, f), s = statSync(p);
  if (s.isDirectory()) { if (!SKIP_DIR.has(f)) walk(p); continue; }
  if (SKIP_FILE.has(f)) continue;
  const rel = relative(root, p);
  if (BAD_FILES.test(f)) { console.error(`secret file in source tree: ${rel}`); bad++; continue; }
  if (s.size > 2e6 || /\.(png|jpg|webp|ttf|ogg|mp3|wav|zip|aab|apk|jar)$/i.test(f)) continue;
  files++; const t = readFileSync(p, 'utf8');
  for (const [re, what] of PATTERNS) if (re.test(t)) { console.error(`${what} in ${rel}`); bad++; }
  if (API_KEY.test(t) && !API_KEY_OK.test(f)) { console.error(`API key outside google-services.json: ${rel}`); bad++; }
} };
walk(root);
if (bad) { console.error(`scan-secrets: FAILED (${bad})`); process.exit(1); }
console.log(`scan-secrets: OK — ${files} files scanned, nothing secret found`);
