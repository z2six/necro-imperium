// npm run check:content — validates src/content against itself and the sprite atlas.
import { readFileSync, existsSync } from 'node:fs';
import { validateContent } from '../src/content/validate';
const metaPath = new URL('../public/assets/atlas.json', import.meta.url);
let sprites: Set<string> | undefined;
if (existsSync(metaPath)) { const m = JSON.parse(readFileSync(metaPath, 'utf8')); sprites = new Set(Object.keys(m.sprites ?? m)); }
const errs = validateContent(sprites);
if (errs.length) { console.error('content check FAILED:\n- ' + errs.join('\n- ')); process.exit(1); }
console.log(`content check OK${sprites ? ` (${sprites.size} sprites)` : ''}`);
