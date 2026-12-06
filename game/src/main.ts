import { Game, DT } from './core/game';
import { load, save, SAVE_NS } from './core/save';
import { REGIONS } from './core/content';
import { loadAssets } from './render/assets';
import { Scene, HZ } from './render/scene';
import { Post } from './render/post';
import { UI } from './ui/ui';
import { native } from './platform/native';
import { cloud, CLOUD_CONFIG, NOAUTO } from './platform/cloud';
import { scheduleReminders, clearReminders } from './platform/reminders';
import { installErrorReporting, watchProgress, flushEconomy, loadConfig, track } from './platform/telemetry';
import { verifyPurchase, voidedOrders, recheck } from './platform/verify';
import { providers, PlayBilling, AdMobAds } from './platform/monetization';
import { PRODUCTS, UNITS } from './core/content';

const $ = (s: string) => document.querySelector(s) as HTMLElement;

/** shared runtime knobs; the dev menu (dev builds only) changes `speed`. */
export const runtime = { speed: 1, paused: false, fps: 60, frameMs: 0, steps: 0 };

async function boot() {
  const bar = $('#loading .lb > i'), txt = $('#ldtext');
  const A = await loadAssets(f => { bar.style.width = Math.round(f * 100) + '%'; });
  try { await (document as any).fonts?.load?.('16px Vesper'); } catch { /* font optional */ }

  const { st, recovered } = load();
  const g = new Game(st ?? undefined);
  g.rollDay();

  const glc = $('#gl') as HTMLCanvasElement, ovc = $('#ov') as HTMLCanvasElement;
  const scene = new Scene(A, g, ovc);
  let post: Post | null = null;
  let ctx2d: CanvasRenderingContext2D | null = null;
  try { post = new Post(glc); } catch (e) {
    // WebGL unavailable: draw the low-res scene straight to a 2D canvas (no bloom/fog)
    console.warn(e);
    const c2 = document.createElement('canvas'); c2.id = 'gl'; glc.replaceWith(c2); ctx2d = c2.getContext('2d');
  }
  const ui = new UI(g, scene, A);
  const persist = () => save(g.st);
  let lastSave = 0;
  ui.onSave = () => { const t = performance.now(); if (t - lastSave > 1500) { lastSave = t; persist(); } };

  // ------------------------------------------------------------ layout
  const layout = () => {
    ui.layout();
    const dpr = window.devicePixelRatio || 1, H = window.innerHeight;
    const cw = scene.vw * scene.k, ch = scene.vh * scene.k;
    const top = Math.round(H * dpr) - ch; // align the bottom of the scene with the bottom of the screen
    const canv = [document.getElementById('gl') as HTMLCanvasElement, ovc];
    for (const c of canv) {
      c.width = cw; c.height = ch;
      Object.assign(c.style, { width: cw / dpr + 'px', height: ch / dpr + 'px', top: top / dpr + 'px', left: '0px' });
    }
    scene.css = { top: top / dpr, w: cw / dpr, h: ch / dpr, W: window.innerWidth, H }; scene.setView(1, 0, 0); viewKey = '';
    if (post) post.resize(scene.vw, scene.vh);
    if (ctx2d) ctx2d.imageSmoothingEnabled = false;
  };
  // pinch-zoom: the scene's view transform goes onto both battle canvases
  let viewKey = '';
  const applyView = () => {
    const k = `${scene.zoom.toFixed(4)},${scene.tx.toFixed(1)},${scene.ty.toFixed(1)}`; if (k === viewKey) return; viewKey = k;
    const tf = scene.zoom === 1 ? '' : `translate(${scene.tx}px, ${scene.ty}px) scale(${scene.zoom})`;
    for (const c of [document.getElementById('gl') as HTMLElement, ovc]) { c.style.transformOrigin = '0 0'; c.style.transform = tf; }
  };
  layout();
  let rz = 0;
  window.addEventListener('resize', () => { clearTimeout(rz); rz = window.setTimeout(layout, 60); });
  window.addEventListener('orientationchange', () => setTimeout(layout, 200));
  ui.applySettings(); ui.applyCosmetics();

  // ------------------------------------------------------------ offline progress
  const checkOffline = (from: number) => {
    const elapsed = Math.max(0, (Date.now() - from) / 1000);
    if (elapsed < 60) return;
    const rep = g.computeOffline(elapsed);
    ui.showOffline(rep);
  };
  if (st) checkOffline(st.lastSeen);
  if (recovered) ui.toast('save restored from backup');
  let hiddenAt = 0;
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { hiddenAt = Date.now(); persist(); syncUp(); scheduleReminders(g); }
    else if (hiddenAt) { clearReminders(); g.rollDay(); checkOffline(hiddenAt); hiddenAt = 0; last = performance.now(); }
  });
  window.addEventListener('pagehide', persist);
  native.keepAwake(true);
  clearReminders(); // the player is here: drop anything still pending
  // analytics, crash reports, remote config (no-ops until the build carries the Firebase config)
  installErrorReporting();
  setInterval(() => watchProgress(g, ui.open ? ui.tab : 'battle'), 2000);
  document.addEventListener('visibilitychange', () => { if (document.hidden) flushEconomy(g); });
  loadConfig().then(l => {
    const vc = native.versionCode();
    if (vc && l.minVersion > vc) ui.modalCard(`<h2>update available</h2><div class="mute">this version of necro imperium is too old for the latest content. please update from google play.</div><div class="btns"><button class="cta" data-a="close"><span class="l">later</span></button><button class="cta ok" data-a="update"><span class="l">update</span></button></div>`);
    else if (l.config.banner) ui.toast(l.config.banner);
    if (ui.open) ui.renderPane(true);
  });
  // ------------------------------------------------------------ rewarded ads (AdMob; DEV builds always get Google's test ads)
  if (native.hasAds()) providers.ads = new AdMobAds(native.ads, native.ads.test(), () => { if (ui.open) ui.renderPane(); });
  // ------------------------------------------------------------ google play billing (store build; DEV uses the fake store)
  const takenShown = new Set<string>();
  if (__BUILD_FLAVOR__ === 'prod' && native.hasBilling()) {
    providers.billing = new PlayBilling(native.billing, PRODUCTS.map(p => p.sku),
      async items => {
        // refunded orders lose their item; new ones are checked with the studio backend before they unlock
        const voided = new Set(await voidedOrders(items.map(i => i.orderId)));
        for (const p of PRODUCTS) {
          const mine = items.filter(i => i.sku === p.sku);
          if (!mine.length) continue;
          if (mine.every(i => voided.has(i.orderId))) { if (g.st.ent[p.id]) { g.revokeEntitlement(p.id); ui.toast(`${p.name} was refunded`); track('purchase_revoked', { product_id: p.sku }); } continue; }
          const unacked = mine.filter(i => i.token && i.acked === false);
          if (g.st.ent[p.id] && !unacked.length) continue;
          const v = await verifyPurchase(unacked[0] ?? mine[0]);
          if (v === 'taken' && !takenShown.has(p.id)) { takenShown.add(p.id); ui.toast(`${p.name} belongs to another account. sign in with the account that bought it.`); }
          if (v !== 'ok') continue;
          // grant first, then acknowledge (studio guide 5a); an unconfirmed purchase is never acknowledged
          if (g.grantEntitlement(p.id)) { ui.toast(`${p.name} unlocked`); track('purchase_granted', { product_id: p.sku }); }
          for (const i of unacked) native.billing.ack(i.token);
        }
        persist(); ui.renderPane(true);
      },
      () => { if (ui.open) ui.renderPane(true); },
      verifyPurchase);
    recheck.run = () => native.billing.restore();
  }
  // ------------------------------------------------------------ cloud save (only when configured and signed in)
  const syncUp = () => { if (cloud.enabled && cloud.signedIn) cloud.upload(g.st).catch(e => console.warn('cloud upload', e)); };
  const startSync = () => cloud.download().then(r => {
    if (r && r.meta.play > g.st.stats.play + 30) ui.cloudOffer(r.st, r.meta, false); else syncUp();
  }).catch(e => console.warn('cloud download', e));
  if (cloud.enabled && cloud.signedIn) startSync();
  // store build: Play Games signs in silently. New players get a cloud save with no button; players already
  // signed in with Google or email get Play Games linked to that account once, so both lead to the same save.
  if (cloud.canPlayGames && !localStorage.getItem(NOAUTO)) {
    const LK = SAVE_NS + 'pglinked';
    if (!cloud.signedIn) {
      native.playGamesCode(CLOUD_CONFIG.googleClientId, false).then(c => cloud.playGames(c)).then(() => { localStorage.setItem(LK, '1'); startSync(); })
        .catch(e => console.warn('play games', e));
    } else if (!localStorage.getItem(LK)) {
      native.playGamesCode(CLOUD_CONFIG.googleClientId, false).then(c => cloud.playGames(c, true)).then(() => localStorage.setItem(LK, '1'))
        .catch(e => { if (String(e?.message).includes('ALREADY_LINKED')) localStorage.setItem(LK, '1'); console.warn('play games link', e); });
    }
  }
  setInterval(syncUp, 5 * 60 * 1000);
  // android back button: close a modal, then the drawer, before leaving the app
  (window as any).__back = () => {
    const m = document.getElementById('modal')!; if (m.classList.contains('show')) { ui.closeModal(); return true; }
    if (ui.hallsBack()) return true;
    if (ui.open) { ui.setOpen(false); return true; }
    persist(); return false;
  };

  // ------------------------------------------------------------ dev tools (stripped from production builds)
  if (__DEV_TOOLS__) {
    const dev = await import('./dev/dev');
    dev.install({ g, ui, scene, runtime, persist, layout, post: () => post });
  }

  // ------------------------------------------------------------ loop
  let last = performance.now(), acc = 0, fpsAcc = 0, fpsN = 0, saveT = 0;
  $('#loading').classList.add('gone');
  setTimeout(() => $('#loading').remove(), 600);
  void txt;
  const frame = (now: number) => {
    requestAnimationFrame(frame);
    let dt = (now - last) / 1000; last = now;
    if (dt > .25) dt = .25; if (dt < 0) dt = 0;
    const t0 = performance.now();
    if (!runtime.paused) {
      acc += dt * runtime.speed;
      let n = 0; const max = Math.max(20, runtime.speed * 6);
      while (acc >= DT && n < max) { g.step(DT); acc -= DT; n++; }
      if (n >= max) acc = 0;
      runtime.steps = n;
    }
    scene.consume(g.battle.events);
    ui.frame(dt);
    g.battle.events.length = 0;
    // slow motion (dev 0.25x) also slows effects and animation so they can be inspected
    scene.frame(dt * Math.min(1, runtime.speed), runtime.paused ? 1 : acc / DT); applyView();
    const reg = REGIONS[g.st.region].grade, q = g.st.settings.quality;
    if (post) {
      post.upload('sc', scene.sc); post.upload('em', scene.ec); post.upload('lt', scene.lc);
      post.render({
        time: scene.time, hz: HZ - scene.camY, amb: .6, lift: reg.lift, gain: reg.gain, sat: reg.sat,
        fog: reg.fog.map(v => v / 255), fogA: q === 'low' ? .25 : .5, bloom: q === 'low' ? .6 : .9,
        grain: g.st.settings.reduceMotion ? 0 : .03, flash: Math.min(.6, scene.flash), flashC: scene.flashC, camx: scene.camX, quality: q,
      });
    } else if (ctx2d) {
      ctx2d.drawImage(scene.sc, 0, 0, scene.vw * scene.k, scene.vh * scene.k);
    }
    scene.overlayFrame(dt, 0, 0);
    saveT += dt; if (saveT > 10) { saveT = 0; persist(); }
    fpsAcc += dt; fpsN++; if (fpsAcc >= .5) { runtime.fps = fpsN / fpsAcc; fpsAcc = 0; fpsN = 0; }
    runtime.frameMs = runtime.frameMs * .9 + (performance.now() - t0) * .1;
  };
  requestAnimationFrame(frame);
  (window as any).__necro = __DEV_TOOLS__ ? { g, ui, scene, runtime, UNITS } : undefined;
}

boot().catch(e => {
  console.error(e);
  const t = document.getElementById('ldtext'); if (t) t.textContent = 'failed to load: ' + (e?.message ?? e);
});
