// World map (vertical, scrolls up) and the conquest ceremony.
import { REGIONS, ENEMY, WAVES_PER_REGION, CRYPT_MAX, cryptCost, RULES_FROM_REIGN, ETERNAL_AFTER } from '../content';
import { eternalUnlocked } from '../core/mods';
import { track } from '../platform/telemetry';
import type { UI } from './ui';

const pct = (x: number) => `+${Math.round(x * 100)}%`;

export function worldMap(ui: UI) {
  const g = ui.g, st = g.st, reign = st.prestige.count + 1, cur = st.region * WAVES_PER_REGION + st.wave - 1;
  const rulesOn = reign >= RULES_FROM_REIGN, eternal = eternalUnlocked(st);
  let body = '';
  REGIONS.forEach((r, i) => {
    const base = i * WAVES_PER_REGION;
    const nodes: [number, string][] = [[0, 'the gate'], [14, ENEMY[r.midBoss].name], [WAVES_PER_REGION - 1, ENEMY[r.boss].name]];
    // the legion between two landmarks gets its own marker on the road
    if (st.region === i && !nodes.some(([w]) => w === Math.min(st.wave, WAVES_PER_REGION) - 1)) nodes.push([Math.min(st.wave, WAVES_PER_REGION) - 1, 'your legion']);
    nodes.sort((a, b) => a[0] - b[0]);
    nodes.forEach(([w, label], k) => {
      const gw = base + w;
      const s = st.region === i && Math.min(st.wave, WAVES_PER_REGION) - 1 === w ? 'cur' : st.maxGw > gw ? 'done' : 'lock';
      const wave = st.region === i && s === 'cur' && st.wave > WAVES_PER_REGION ? `endless · wave ${st.wave}` : `wave ${w + 1}`;
      body += `<div class="wm-n s-${s} ${k % 2 ? 'r' : 'l'}${s === 'cur' ? ' wm-cur' : ''}"><i></i><span>${s === 'lock' && w ? '???' : label}${s === 'cur' ? ' · you are here' : ''}<br><b class="mute">${wave}</b></span></div>`;
    });
    // between bosses the marker sits on the path when the legion is mid-region
    const held = !!st.realm.held[r.id], rec = st.realm.record[r.id], crypt = st.realm.crypts[r.id] ?? 0;
    const reached = i <= st.regionUnlocked;
    const status = held ? `<div class="jade">${ui.ico('crown')} ruled · ${r.title} · ${pct(r.tithe.held)} ${r.tithe.label}</div>`
      : rec ? `<div class="wm-faded">${ui.ico('crown')} held in reign ${rec} · the villagers took it back</div>`
      : `<div class="dim">unconquered</div>`;
    const rule = !reached && !rec ? '' : rulesOn ? `<div><span class="amber">${r.rule.name}:</span> <span class="mute">${r.rule.desc}</span></div>`
      : `<div class="dim">from your second reign the land fights back: ${r.rule.name}</div>`;
    const crow = eternal && rec ? `<div class="kv"><span>eternal crypt lv ${crypt}/${CRYPT_MAX}${crypt ? ` · ${pct(crypt * r.tithe.perCrypt)} ${r.tithe.label}, every reign` : ''}</span>${crypt < CRYPT_MAX
        ? `<button class="cta sm amb ${st.res.shards >= cryptCost(crypt) ? 'ok' : ''}" data-a="crypt:${r.id}"><span>${crypt ? 'deepen' : 'raise'}</span>${ui.ico('relic')}${cryptCost(crypt)}</button>` : '<span class="jade">max</span>'}</div>`
      : rec && st.prestige.count > 0 ? `<div class="dim">eternal crypts survive succession. they wake after your ${ETERNAL_AFTER}${ETERNAL_AFTER === 3 ? 'rd' : 'th'} succession.</div>` : '';
    const go = reached && st.region !== i ? `<div class="btns"><button class="cta sm ok" data-a="travel:${i}"><span>march here</span></button></div>` : '';
    body += `<div class="wm-r ${held ? 'held' : rec ? 'faded' : ''}"><div class="wm-h"><span class="${reached ? '' : 'dim'}">${r.name}</span></div>
      <div class="mute">${r.desc}</div>${status}${rule}${crow}${go}</div>`;
  });
  body += `<div class="wm-fog">beyond the wall · uncharted</div>`;
  ui.modalCard(`<h2>the world</h2><div class="mute">reign ${reign} · ${Object.keys(st.realm.held).length} of ${REGIONS.length} regions ruled</div>
    <div class="wm">${body}</div><div class="btns"><button class="cta ok" data-a="close"><span class="l">close</span></button></div>`);
  const c = document.querySelector('.wm-cur') as HTMLElement | null; c?.scrollIntoView({ block: 'center' });
  track('map_open', { reign, gw: cur });
}

export function conquest(ui: UI, i: number) {
  const g = ui.g, st = g.st, r = REGIONS[i], next = REGIONS[i + 1];
  track('region_conquered', { region: r.id, reign: st.prestige.count + 1 });
  ui.modalCard(`<h2 class="amber">${r.name} is yours</h2>
    <div>${ENEMY[r.boss].name} has fallen. you are now <span class="amber">${r.title}</span>.</div>
    <div class="mute">while you hold it: ${pct(r.tithe.held)} ${r.tithe.label}.</div>
    <div class="mute">${next ? `the villagers of ${next.name} are already marching on you.` : 'the kingdom will not stop coming. hold the wall.'}</div>
    <div class="dim">when your reign ends the villagers take it back. your banner stays on the map.</div>
    <div class="btns"><button class="cta amb ok" data-a="raisecrypt:${i}"><span class="l">raise your crypt here</span></button></div>`);
}
