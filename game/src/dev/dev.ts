// DEV ONLY developer menu. Loaded exclusively via `if (__DEV_TOOLS__) import('./dev/dev')` in main.ts.
// In production builds __DEV_TOOLS__ is the literal `false`, Rollup drops the import, and this chunk is never emitted.
// scripts/verify-prod.mjs fails the production build if any of these markers leak into dist-prod.
import { reliefTargets, reliefGap, lostWaves, nextArrival } from '../core/relief';
import { Game, DT } from '../core/game';
import { UI } from '../ui/ui';
import { Scene } from '../render/scene';
import { Post } from '../render/post';
import { newGame, migrate, GameState } from '../core/state';
import { wipe, exportSave, importSave, SAVE_NS } from '../core/save';
import { RELICS, REGIONS, RESEARCH, Res, WAVES_PER_REGION } from '../core/content';
import { fmt, fmtTime } from '../core/format';
import { providers } from '../platform/monetization';
import { audio } from '../platform/audio';
import { FakeBilling, FakeAds } from './fake';
import { bot } from './bot';
import PROFILES from './profiles.json';

interface Ctx { g: Game; ui: UI; scene: Scene; runtime: { speed: number; paused: boolean; fps: number; frameMs: number; steps: number }; persist: () => void; layout: () => void; post: () => Post | null }

const CSS = `
#devbtn{position:absolute;z-index:40;right:6px;top:calc(env(safe-area-inset-top) + 64px);font:12px monospace;background:#3a0d12;color:#ff9a9a;border:1px solid #ff5a5a;padding:3px 6px;border-radius:3px;opacity:.85}
#devpanel{position:absolute;inset:0;z-index:60;background:rgba(6,7,10,.94);color:#cfd6e0;font:12px/1.35 monospace;display:none;flex-direction:column}
#devpanel.show{display:flex}
#devpanel header{display:flex;align-items:center;gap:8px;padding:calc(env(safe-area-inset-top) + 8px) 10px 6px;border-bottom:1px solid #402028}
#devpanel header b{color:#ff6a6a;letter-spacing:1px}
#devpanel header .x{margin-left:auto}
#devpanel nav{display:flex;flex-wrap:wrap;gap:4px;padding:6px 10px}
#devpanel nav button.on{background:#4a1820;border-color:#ff6a6a;color:#fff}
#devpanel section{flex:1;overflow:auto;padding:4px 10px 30px}
#devpanel button{font:12px monospace;background:#1a1e26;color:#dfe6ee;border:1px solid #39414e;border-radius:3px;padding:6px 8px;margin:2px}
#devpanel button.on{border-color:#6effcd;color:#6effcd}
#devpanel h4{margin:12px 0 4px;color:#ff9a9a;font-weight:normal;text-transform:uppercase;letter-spacing:1px}
#devpanel .mute{color:#7a8290}
#devpanel pre{white-space:pre-wrap;word-break:break-all;background:#0e1116;padding:6px;border:1px solid #232a34;margin:4px 0;max-height:none}
#devpanel textarea{width:100%;height:90px;background:#0e1116;color:#cfd6e0;border:1px solid #39414e;font:11px monospace}
#devpanel .bar{height:4px;background:#232a34;margin:6px 0}#devpanel .bar i{display:block;height:100%;background:#ff6a6a;width:0}
#devpanel .grid{display:grid;grid-template-columns:auto 1fr;gap:1px 12px}
.devsheet{position:fixed;inset:0;z-index:90;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;font:13px monospace}
.devcard{background:#14171d;border:1px solid #ff5a5a;color:#dfe6ee;padding:14px;max-width:300px;border-radius:4px}
.devcard h3{margin:4px 0 8px;font-weight:normal}.devcard p{margin:4px 0;color:#9aa2ae}
.devtag{color:#ff6a6a;font-size:11px;letter-spacing:1px}
.devbtns{display:flex;flex-direction:column;gap:6px;margin-top:10px}.devbtns button{font:13px monospace;padding:8px;background:#1a1e26;color:#fff;border:1px solid #39414e;border-radius:3px}
#devhud{position:absolute;z-index:39;left:6px;bottom:calc(env(safe-area-inset-bottom) + 4px);font:10px monospace;color:#ff9a9a;background:rgba(20,6,8,.6);padding:2px 4px;pointer-events:none}
`;

// ------------------------------------------------------------ QA log
const qa: string[] = [];
function log(s: string) { const t = new Date().toISOString().slice(11, 19); qa.push(`${t} ${s}`); if (qa.length > 600) qa.shift(); }

export function install(c: Ctx) {
  const { g, ui, scene, runtime } = c;
  const fakeBilling = new FakeBilling(), fakeAds = new FakeAds();
  // the real AdMob SDK (with test ads) stays in charge when the Android shell has it; the fake covers the browser
  providers.billing = fakeBilling; if (providers.ads.name === 'none') providers.ads = fakeAds;
  const style = document.createElement('style'); style.textContent = CSS; document.head.appendChild(style);

  // capture errors and game events into the QA log
  window.addEventListener('error', e => log(`ERROR ${e.message} @ ${e.filename}:${e.lineno}`));
  window.addEventListener('unhandledrejection', e => log(`REJECT ${String((e as PromiseRejectionEvent).reason)}`));
  const oe = console.error.bind(console), ow = console.warn.bind(console);
  console.error = (...a: unknown[]) => { log('console.error ' + a.map(String).join(' ')); oe(...a); };
  console.warn = (...a: unknown[]) => { log('console.warn ' + a.map(String).join(' ')); ow(...a); };
  g.on((k, d) => { if (k !== 'change' && k !== 'cast') log(`game ${k} ${d ?? ''}`); });
  log(`boot dev build ${__BUILD_TIME__} ns=${SAVE_NS} ua=${navigator.userAgent}`);

  const hud = document.createElement('div'); hud.id = 'devhud'; document.getElementById('app')!.appendChild(hud);
  const panel = document.createElement('div'); panel.id = 'devpanel'; document.getElementById('app')!.appendChild(panel);
  ui.devHook = () => open();
  // screenshots without a test driver: ?shot=<profile>,<view>[,cata] where view = battle | drawer | halls | hall-<id>
  // (headless Chrome --screenshot; the dev badge and chip are hidden so the shot shows the game as players see it)
  const shot = new URLSearchParams(location.search).get('shot');
  if (shot) {
    const [pid, view, extra] = shot.split(',');
    setTimeout(() => {
      const p = (PROFILES as any[]).find(x => x.id === pid); if (p) loadState(p.state, p.name);
      if (extra === 'cata') { g.st.unl.catacombs = 1; g.st.cata.keys = 3; }
      document.title = `shot ${innerWidth}x${innerHeight} dpr ${devicePixelRatio}`; hud.style.display = 'none'; const db = document.querySelector('[data-a="dev"]') as HTMLElement | null; if (db) db.style.display = 'none';
      document.getElementById('toast')!.style.display = 'none'; ui.closeModal(); ui.coach(null); if ((ui as any).halls) (ui as any).halls.seen = null;
      if (view === 'drawer') ui.setOpen(true);
      else if (view === 'halls') ui.act('halls', true);
      else if (view?.startsWith('hall-')) ui.act('hall:' + view.slice(5), true);
    }, 1500);
  }

  let tab = 'time', busy = '', autoBot = false, botT = 0;
  const TABS = ['time', 'profiles', 'grants', 'store', 'diag', 'state', 'qa'];
  function open() { panel.classList.add('show'); render(); }
  function close() { panel.classList.remove('show'); }

  // -------------------------------------------------------- helpers
  const B = (a: string, label: string, on = false) => `<button data-d="${a}" class="${on ? 'on' : ''}">${label}</button>`;
  async function skip(secs: number) {
    if (busy) return;
    busy = `simulating ${fmtTime(secs)} of real battle…`; render();
    const before = { ...g.st.res }, gw0 = g.st.maxGw, t0 = performance.now();
    const kills = await g.simulate(secs, f => { const bar = panel.querySelector('.bar i') as HTMLElement | null; if (bar) bar.style.width = Math.round(f * 100) + '%'; });
    const gains = (Object.keys(before) as Res[]).map(k => `${k} ${g.st.res[k] - before[k] >= 0 ? '+' : ''}${fmt(g.st.res[k] - before[k])}`).join(', ');
    busy = '';
    const msg = `skip ${fmtTime(secs)}: ${kills} kills, gw ${gw0}->${g.st.maxGw}, ${gains} (${((performance.now() - t0) / 1000).toFixed(1)}s real)`;
    log(msg); ui.toast('DEV ' + msg.split(',').slice(0, 2).join(',')); c.persist(); render();
  }
  function offline(secs: number) {
    const rep = g.computeOffline(secs); log(`offline test ${fmtTime(secs)} used ${fmtTime(rep.used)}`);
    close(); ui.showOffline(rep);
  }
  function loadState(st: GameState, label: string) {
    const s = migrate(JSON.parse(JSON.stringify(st)));
    s.lastSeen = Date.now(); s.tut.done = true;
    g.replaceState(s); ui.applySettings(); ui.applyCosmetics(); ui.renderPane(true); c.persist();
    log(`profile loaded: ${label}`); ui.toast(`DEV profile: ${label}`); render();
  }
  function grant(r: Partial<Record<Res, number>>) { g.grant(r); log('test grant ' + JSON.stringify(r)); }
  function download(name: string, text: string) {
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' })); a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }
  async function copy(text: string) { try { await navigator.clipboard.writeText(text); ui.toast('DEV copied'); } catch { ui.toast('DEV copy failed, use the text box'); } }
  function qaText() {
    const st = g.st, b = g.battle;
    return [`necro imperium QA log · dev build ${__BUILD_TIME__}`, `screen ${innerWidth}x${innerHeight} dpr ${devicePixelRatio} k=${scene.k} view ${scene.vw}x${scene.vh}`,
      `region ${st.region} wave ${st.wave} maxGw ${st.maxGw} farming ${st.farming} succession ${st.prestige.count}`,
      `units ${b.units.length} foes ${b.foes.length} fps ${runtime.fps.toFixed(0)} frame ${runtime.frameMs.toFixed(1)}ms`, '', ...qa, '', 'state:', exportSave(st)].join('\n');
  }

  // -------------------------------------------------------- render
  function render() {
    if (!panel.classList.contains('show')) return;
    const st = g.st, b = g.battle, m = g.m;
    let body = '';
    if (busy) body = `<p>${busy}</p><div class="bar"><i></i></div>`;
    else if (tab === 'time') body = `
      <h4>game speed</h4>${[.25, 1, 5, 10, 100].map(s => B('speed:' + s, s + 'x', runtime.speed === s && !runtime.paused)).join('')}${B('pause', runtime.paused ? 'resume' : 'pause', runtime.paused)}
      <p class="mute">runs the real fixed-step simulation faster. 100x may drop frames on slow phones.</p>
      <h4>time skip (real simulation)</h4>${B('skip:60', '+1m')}${B('skip:600', '+10m')}${B('skip:3600', '+1h')}${B('skip:28800', '+8h')}
      <p class="mute">plays the actual battle headlessly for that long: waves, deaths, retreats, research and expedition timers all advance.</p>
      <h4>offline return (offline-earnings path)</h4>${B('off:600', 'away 10m')}${B('off:3600', 'away 1h')}${B('off:28800', 'away 8h')}${B('off:86400', 'away 24h')}
      <p class="mute">runs the same calculation as returning to the app: live-measured rates × time × ${Math.round(m.offlineEff * 100)}% efficiency, capped at ${fmtTime(m.offlineCap)}.</p>
      <h4>unit looks (preview)</h4>${['A', 'B', 'C'].map((n, i) => B('form:' + i, n + (i ? '' : ' base'), ui.scene.formIdx === i)).join('')}
      <p class="mute">shows every undead unit in its A, B or C design. A is the base unit; B and C are the future upgrade variants. look only, no stats change.</p>
      <h4>rim light</h4>${['current', 'soft', 'tinted', 'outer edge', 'glow only'].map((n, i) => B('rim:' + i, n + (i === 4 ? ' (default)' : ''), ui.scene.rimStyle === i)).join('')}
      <p class="mute">edge light from the key light and nearby fires. glow only shows on medium and high quality (it lives in the bloom layer).</p>
      <h4>relief armies</h4>${B('relief:now', 'arrival now (all held)')}${B('relief:away', 'away 24h (offline)')}${B('relief:free', 'refill free seal')}${B('relief:pack', '+3 seals')}${B('relief:clear', 'clear lost waves')}
      <p class="mute">${reliefTargets(g.st).map(({ r, i }) => `${r.name}: ${lostWaves(g.st, r.id)}/30 lost, next ${Math.round(nextArrival(g.st, i) / 360) / 10}h`).join(' · ') || 'no held region can be retaken yet (conquer the ashen hamlet).'}</p>
      <h4>glimpse (preview)</h4>${B('glimpse:peek', 'peek now')}${B('glimpse:startle', 'startle + keepsake')}${B('glimpse:idle', 'clear')}
      <p class="mute">plays the innkeeper at the frostgrave inn door. the real click and zoom come later.</p>
      <h4>autoplay</h4>${B('bot', autoBot ? 'bot on' : 'bot off', autoBot)}<p class="mute">greedy bot that spends resources every 2s. useful with 100x to soak-test.</p>`;
    else if (tab === 'profiles') body = `
      <h4>test profiles</h4><p class="mute">snapshots made by letting the bot play the real sim. loading one replaces the dev save (namespace ${SAVE_NS}). production saves are never touched.</p>
      ${B('fresh', 'fresh game (with tutorial)')}<br>${(PROFILES as any[]).map(p => `${B('prof:' + p.id, p.name)} <span class="mute">${p.desc} · ~${p.hours}h bot time</span><br>`).join('')}
      <h4>save</h4>${B('reset', 'reset test save')}${B('corrupt', 'corrupt main save + reload (backup test)')}${B('reload', 'save + reload page')}
      <h4>crash reporting</h4>${B('jserr', 'send test error (non-fatal)')}${B('crash', 'force native crash')}
      <h4>export / import</h4>${B('export', 'copy save')}${B('import', 'import from box')}<textarea id="devio" placeholder="paste a save string"></textarea>`;
    else if (tab === 'grants') body = `
      <h4>test grants (dev save only)</h4>
      ${B('g:souls', '+souls ×1000 wave')}${B('g:gold', '+gold ×1000 wave')}${B('g:corpses', '+500 corpses')}${B('g:bones', '+5k bones')}${B('g:essence', '+500 essence')}${B('g:shards', '+200 shards')}${B('g:sigils', '+25 sigils')}${B('g:vials', '+50 blood vials')}${B('g:lore', '+30 dark knowledge')}
      <h4>progress</h4>${B('relics', 'all relics')}${B('regions', 'unlock all regions')}${B('wave:5', 'wave +5')}${B('boss', 'jump to next boss')}${B('research', 'finish research')}${B('exps', 'finish expeditions')}${B('throne', 'unlock throne')}
      <h4>battle</h4>${B('killall', 'kill all foes')}${B('heal', 'heal crypt')}${B('crypt0', 'crypt to 1 hp')}${B('cd', 'reset spell cooldowns')}
      <h4>sound test</h4>${['hit', 'bone', 'soul', 'crypt', 'explode', 'burst', 'raise', 'wall', 'plague', 'summon', 'level', 'relic', 'boss', 'victory', 'retreat'].map(k => B('sfx:' + k, k)).join('')}
      <h4>ui</h4>${B('tut', 'restart tutorial')}${B('day', 'new day (ads/chest reset)')}${B('toastt', 'test toast')}${B('bannert', 'test banner')}`;
    else if (tab === 'store') body = `
      <h4>store providers</h4><div class="grid"><span>billing</span><span>${providers.billing.name}</span><span>ads</span><span>${providers.ads.name}</span></div>
      ${B('adfill', fakeAds.fill ? 'ad fill: on' : 'ad fill: off (no video)', fakeAds.fill)}${B('ent', 'clear entitlements')}
      <p class="mute">purchases and ads open a simulated sheet. production builds use the real google play billing / no-ads defaults instead and have no fake providers.</p>
      <h4>entitlements</h4><pre>${JSON.stringify(st.ent)}</pre><h4>ads used today</h4><pre>${JSON.stringify(st.ads)}</pre>`;
    else if (tab === 'diag') body = `<pre id="devdiag"></pre>`;
    else if (tab === 'state') body = `<h4>state inspector</h4>${['res', 'units', 'structs', 'research', 'relics', 'exps', 'prestige', 'rates', 'settings', 'tut', 'codex', 'stats', 'ads', 'daily'].map(k => B('sect:' + k, k, sect === k)).join('')}
      <pre>${esc(JSON.stringify((st as any)[sect], null, 1))}</pre><h4>mods (computed)</h4><pre>${esc(JSON.stringify(m))}</pre>`;
    else if (tab === 'qa') body = `<h4>QA log</h4>${B('qacopy', 'copy log')}${B('qadl', 'download .txt')}${B('qaclear', 'clear')}<pre>${esc(qa.slice(-200).join('\n'))}</pre>`;
    panel.innerHTML = `<header><b>DEV MENU</b><span class="mute">dev build · ${__BUILD_TIME__.slice(0, 16)}</span>${B('x', 'close').replace('<button', '<button class="x"')}</header>
      <nav>${TABS.map(t => B('tab:' + t, t, tab === t)).join('')}</nav><section>${body}</section>`;
    diag(); void b;
  }
  let sect = 'res';
  const esc = (s: string) => s.replace(/[<&]/g, ch => ch === '<' ? '&lt;' : '&amp;');
  function diag() {
    const el = panel.querySelector('#devdiag'); if (!el) return;
    const st = g.st, b = g.battle, r = st.rates;
    el.textContent = [
      `fps ${runtime.fps.toFixed(0)}  frame ${runtime.frameMs.toFixed(2)}ms  sim steps/frame ${runtime.steps}  speed ${runtime.speed}x${runtime.paused ? ' paused' : ''}`,
      `screen ${innerWidth}x${innerHeight} @${devicePixelRatio}  k=${scene.k}  view ${scene.vw}x${scene.vh}  webgl ${c.post() ? 'yes' : 'no (2d fallback)'}`,
      `units ${b.units.length}  foes ${b.foes.length}  proj ${b.projs.length}  corpses ${b.corpses.length}  zones ${b.zones.length}  particles ${scene.parts.length}  texts ${scene.texts.length}`,
      `region ${st.region} (${REGIONS[st.region].name})  wave ${st.wave}/${WAVES_PER_REGION}  gw ${b.waveGw}  maxGw ${st.maxGw}  farming ${st.farming}  boss ${b.bossWave ? b.bossId + ' ' + b.bossT.toFixed(0) + 's' : '-'}`,
      `crypt ${fmt(b.crypt.hp)}/${fmt(b.crypt.max)}  cap ${g.capFree()} free of ${g.m.cap}  retreats ${st.stats.retreats}  kills ${st.stats.kills}`,
      `clock ${fmtTime(st.clock)}  play ${fmtTime(st.stats.play)}  succession ${st.prestige.count}`,
      '', 'resources and measured rates (/s, EMA, used for offline):',
      ...(Object.keys(st.res) as Res[]).map(k => `  ${k.padEnd(8)} ${fmt(st.res[k]).padStart(9)}  ${k in r ? fmt((r as any)[k]) + '/s' : ''}`),
      `  kills/s ${r.kps.toFixed(2)}  waves/s ${r.wps.toFixed(3)}`,
      '', `offline now would give for 1h: ${Object.entries(g.computeOffline(3600).gains).map(([k, v]) => `${k} ${fmt(v!)}`).join(', ')}`,
    ].join('\n');
  }

  // -------------------------------------------------------- actions
  panel.addEventListener('click', async e => {
    const t = (e.target as HTMLElement).closest('[data-d]') as HTMLElement | null; if (!t) return;
    e.stopPropagation();
    const [k, v] = t.dataset.d!.split(':'); const st = g.st, b = g.battle;
    switch (k) {
      case 'x': close(); return;
      case 'tab': tab = v; break;
      case 'speed': runtime.speed = Number(v); runtime.paused = false; log(`speed ${v}x`); break;
      case 'pause': runtime.paused = !runtime.paused; break;
      case 'skip': await skip(Number(v)); return;
      case 'off': offline(Number(v)); return;
      case 'bot': autoBot = !autoBot; log('bot ' + autoBot); break;
      case 'glimpse': for (const r of ui.scene.fxRun.values()) { r.g.mode = v as any; r.g.t = 0; r.g.next = 40 + Math.random() * 50; } if (v === 'startle') setTimeout(() => { for (const r of ui.scene.fxRun.values()) if (r.g.mode === 'startle') r.g.mode = 'done'; }, 2400); close(); return;
      case 'rim': ui.scene.rimStyle = Number(v); log('rim style ' + v); break;
      case 'relief': {
        const R = g.st.relief;
        if (v === 'now') { for (const { r, i } of reliefTargets(g.st)) { const e = R.regions[r.id] ??= { lost: 0, prog: 0, sealFrom: 0, sealTo: 0 }; e.prog = reliefGap(i); e.sealTo = Math.min(e.sealTo, g.st.clock); } R.t = g.st.clock; g.st.clock += .001; g.relief(); }
        else if (v === 'away') { const rep = g.computeOffline(86400); g.applyOffline(rep); }
        else if (v === 'free') { R.free = 1; R.freeAt = 0; }
        else if (v === 'pack') g.grantSeals(3);
        else if (v === 'clear') { for (const k of Object.keys(R.regions)) R.regions[k].lost = 0; g.recompute(); }
        log('relief ' + v); break;
      }
      case 'form': ui.scene.formIdx = Number(v); log('unit looks ' + 'ABC'[Number(v)]); break;
      case 'fresh': { const s = newGame(); loadState(s, 'fresh'); const s2 = g.st; s2.tut.done = false; s2.tut.step = 0; break; }
      case 'prof': { const p = (PROFILES as any[]).find(x => x.id === v); if (p) loadState(p.state, p.name); break; }
      case 'reset': wipe(); g.replaceState(newGame()); c.persist(); log('save reset'); ui.toast('DEV save reset'); break;
      case 'corrupt': c.persist(); c.persist(); localStorage.setItem(SAVE_NS + 'save', '{"c":"bad","body":"{}"}'); log('main save corrupted, reloading'); location.reload(); return;
      case 'reload': c.persist(); location.reload(); return;
      case 'jserr': (window as any).NecroNative?.jsError?.('Necro test error (dev menu)', new Error('test').stack ?? ''); break;
      case 'crash': (window as any).NecroNative?.testCrash?.(); break;
      case 'export': { const s = exportSave(st); (panel.querySelector('#devio') as HTMLTextAreaElement).value = s; copy(s); break; }
      case 'import': { const s = importSave((panel.querySelector('#devio') as HTMLTextAreaElement).value); if (s) loadState(s, 'imported'); else ui.toast('DEV invalid save string'); return; }
      case 'g': { const rw = Math.pow(1.09, Math.max(1, st.maxGw)) * 1000;
        const map: Record<string, Partial<Record<Res, number>>> = { souls: { souls: rw }, gold: { gold: rw }, corpses: { corpses: 500 }, bones: { bones: 5000 }, essence: { essence: 500 }, shards: { shards: 200 }, sigils: { sigils: 25 }, vials: { vials: 50 }, lore: { lore: 30 } };
        grant(map[v]); break; }
      case 'relics': for (const r of RELICS) st.relics.owned[r.id] = Math.max(1, st.relics.owned[r.id] ?? 0); g.recompute(); log('all relics'); break;
      case 'regions': st.regionUnlocked = REGIONS.length - 1; st.maxGw = Math.max(st.maxGw, WAVES_PER_REGION * (REGIONS.length - 1)); g.recompute(); log('regions unlocked'); break;
      case 'wave': g.st.wave = Math.min(WAVES_PER_REGION, st.wave + Number(v)); st.farming = false; b.advanceTo(st.region, st.wave); g.notify('change'); break;
      case 'boss': { const nw = st.wave < 15 ? 15 : 30; st.wave = nw; st.farming = false; b.advanceTo(st.region, nw); g.notify('change'); break; }
      case 'research': for (const a of st.research.active) a.left = 0; g.economy(0); log('research finished'); break;
      case 'exps': for (const x of st.exps) x.end = st.clock; g.economy(0); break;
      case 'throne': st.codex.bosses.lantern = Math.max(1, st.codex.bosses.lantern ?? 0); g.notify('change'); break;
      case 'killall': for (const f of [...b.foes]) if (f.state !== 'dead') b.kill(f, null); break;
      case 'heal': b.crypt.hp = b.crypt.max; break;
      case 'crypt0': b.crypt.hp = 1; break;
      case 'cd': for (const s of Object.keys(b.cd) as (keyof typeof b.cd)[]) b.cd[s] = 0; break;
      case 'tut': st.tut = { step: 0, done: false, seen: {} }; break;
      case 'day': st.ads = { day: '', used: {} }; st.daily.day = ''; g.rollDay(); break;
      case 'toastt': ui.toast('test toast: the dead are restless'); break;
      case 'bannert': ui.banner('sir aldren, the last guard', 'amber'); break;
      case 'adfill': fakeAds.fill = !fakeAds.fill; break;
      case 'ent': st.ent = {}; g.recompute(); break;
      case 'sect': sect = v; break;
      case 'sfx': audio.start(); audio.play(v); return;
      case 'qacopy': copy(qaText()); return;
      case 'qadl': download(`necro-qa-${Date.now()}.txt`, qaText()); return;
      case 'qaclear': qa.length = 0; break;
    }
    c.persist(); ui.renderPane(true); render();
  });

  // live diagnostics + bot + on-screen dev readout
  setInterval(() => {
    hud.textContent = `DEV ${runtime.speed}x${runtime.paused ? ' ⏸' : ''} · ${runtime.fps.toFixed(0)}fps · gw${g.battle.waveGw}${autoBot ? ' · bot' : ''}`;
    if (panel.classList.contains('show') && tab === 'diag') diag();
  }, 250);
  const tick = () => { if (autoBot && !busy) { botT += 1; bot(g); } };
  setInterval(tick, 2000 / 10);
  void DT; void RESEARCH; void botT;
}
