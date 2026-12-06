import { Game, OfflineReport } from '../core/game';
import { KEEPSAKE } from '../content/keepsakes';
import { revealKeepsake } from './reveal';
import { keepsakeValue } from '../core/glimpses';
import { GameState } from '../core/state';
import { Scene, ZOOM_HOLD } from '../render/scene';
import { Assets } from '../render/assets';
import { UNITS, UNIT, STRUCTS, STRUCT, RESEARCH, RELICS, RELIC, SLOTS, EXPEDITIONS, EXP, SIGILS, SPELLS, PRODUCTS, REGIONS, ENEMIES, BOSSES, ENEMY,
  RARITY_COLOR, Cost, Res, SpellId, Slot, WAVES_PER_REGION, AdPlacement } from '../core/content';
import { lvlCost, summonCost, structCost, canAfford, unitStats, unitCap, usedCap, awayCount, sigilsForSuccession, sigilNodeCost, relicValue, gwOf } from '../core/mods';
import { fmt, fmtTime } from '../core/format';
import { providers, AdMobAds } from '../platform/monetization';
import { audio } from '../platform/audio';
import { native } from '../platform/native';
import { cloud, CLOUD_CONFIG } from '../platform/cloud';
import { SAVE_NS } from '../core/save';
import { track } from '../platform/telemetry';
import { $, RES_ICON, TABS } from './shared';
import type { Tab } from './shared';
import * as P from './panes';
import * as M from './menus';
import * as W from './worldmap';
import { cataCard } from './catacombs';
import { HallsView, openHall, closeHalls, hallsBack, hallsFrame, renderHalls, anyHallOpen, anyHallDot } from './halls';
import { DOOR } from '../content/catacombs';
import { FORM_STATS } from '../content/forms';
import { talentCard } from './talents';
import { TALENT } from '../content/talents';
import { UNLOCK, isOpen } from '../core/unlocks';
import { TRAIT_INFO } from '../content/traits';
import { pointsFree } from '../core/necro';
import { CHALLENGE, CONTRACT, TIERS, challengeReward } from '../content/challenges';
import { objText } from '../content/objectives';
import { SEAL_PACK, RELIEF_STEP } from '../core/relief';


export class UI {
  open = false; tab: Tab = 'legion'; idle = 0; paneT = 0; land = false; k = 4; dpr = 1; p = 1;
  hud = $('#hud'); drawer = $('#drawer'); stage = $('#stage'); modal = $('#modal'); app = $('#app');
  expanded: string | null = null; coachStep = -1; holdTimer = 0; lastPaneHtml = '';
  devHook: (() => void) | null = null;
  /** the crypt halls layer (ui/halls.ts) */
  halls: HallsView = { shown: false, id: null, t: 0, seen: null, last: '' };
  onSave: () => void = () => {};

  constructor(public g: Game, public scene: Scene, public A: Assets) {
    this.buildHud(); this.buildDrawer();
    g.on((k, d) => this.onGame(k, d));
    // swipe gestures on the scene
    let sx = 0, sy = 0, st = 0, lx = 0, panning = false, down = false, onScene = false;
    // pinch-zoom: two fingers on the battlefield zoom smoothly; the point between them stays under the fingers
    const touches = new Map<number, { x: number; y: number }>(); let pinchD = 0, pinched = false, z0 = 1, Lx = 0, Ly = 0;
    const spread = () => { const [a, b] = [...touches.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
    const mid = () => { const [a, b] = [...touches.values()]; return [(a.x + b.x) / 2, (a.y + b.y) / 2]; };
    const box = () => { const r = this.stage.getBoundingClientRect(); return [r.left, r.top + this.scene.css.top]; };
    const pinchStart = () => { const [mx, my] = mid(), [bx, by] = box(), S = this.scene; pinchD = spread(); z0 = S.zoom; Lx = (mx - bx - S.tx) / S.zoom; Ly = (my - by - S.ty) / S.zoom; };
    this.app.addEventListener('pointerdown', e => {
      if (down) {   // a second finger: a pinch when both are on the battlefield
        if (onScene && touches.size === 1) { touches.set(e.pointerId, { x: e.clientX, y: e.clientY }); pinchStart(); pinched = true; panning = false; }
        return;
      }
      touches.clear(); touches.set(e.pointerId, { x: e.clientX, y: e.clientY }); pinched = false;
      sx = lx = e.clientX; sy = e.clientY; st = performance.now(); audio.start(); down = true; panning = false;
      const t = e.target as HTMLElement;
      // drags that start on the battlefield (not on the drawer, buttons or the right-edge drawer zone in landscape) pan the camera
      onScene = !t.closest('#drawer, button, [data-a], #modal, #coach, #halls') && !(this.land && sx > window.innerWidth - 48);
    }, { passive: true });
    this.app.addEventListener('pointermove', e => {
      if (!down || !onScene || this.modal.classList.contains('show')) return;
      if (touches.has(e.pointerId)) touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pinched) {
        if (touches.size < 2) return;
        const S = this.scene, z = Math.max(1, Math.min(Scene.MAX_ZOOM, z0 * spread() / Math.max(1, pinchD))), [mx, my] = mid(), [bx, by] = box();
        S.setView(z, mx - bx - z * Lx, my - by - z * Ly); S.zoomHold = ZOOM_HOLD;
        return;
      }
      const dx = e.clientX - sx, dy = e.clientY - sy;
      if (!panning && Math.abs(dx) > 10 && Math.abs(dx) > Math.abs(dy) * 1.2) panning = true;
      if (panning) { this.scene.pan(-(e.clientX - lx) / (this.scene.k / this.dpr * this.scene.zoom)); lx = e.clientX; }
    }, { passive: true });
    this.app.addEventListener('pointercancel', e => { touches.delete(e.pointerId); if (touches.size === 0) { down = false; panning = false; } }, { passive: true });
    this.app.addEventListener('pointerup', e => {
      touches.delete(e.pointerId);
      if (pinched) { if (touches.size === 0) down = false; else if (touches.size === 1) { const [p] = [...touches.values()]; sx = lx = p.x; sy = p.y; } return; }   // a pinch never opens or closes the drawer
      down = false; if (panning) { panning = false; return; }
      const dx = e.clientX - sx, dy = e.clientY - sy; const fast = performance.now() - st < 600;
      // a still tap on the battlefield while zoomed in may catch a Glimpse (MGDD §18b)
      if (onScene && Math.abs(dx) < 12 && Math.abs(dy) < 12 && this.scene.zoomed && !this.modal.classList.contains('show')) {
        const r = this.sceneRect(), fx = (e.clientX - r.left) / r.width, fy = (e.clientY - r.top) / r.height;
        if (this.scene.glimpseTap(fx, fy)) { this.g.catchGlimpse(); return; }
      }
      if (!fast || this.modal.classList.contains('show') || this.halls.shown) return;
      const inDrawer = (e.target as HTMLElement).closest('#drawer');
      if (!this.land) {
        if (dy < -40 && Math.abs(dy) > Math.abs(dx) && !inDrawer) this.setOpen(true);
        if (dy > 50 && Math.abs(dy) > Math.abs(dx) * 1.3 && (!inDrawer || (e.target as HTMLElement).closest('.head'))) this.setOpen(false);
      } else {
        if (dx < -40 && Math.abs(dx) > Math.abs(dy) && !inDrawer && sx > window.innerWidth - 48) this.setOpen(true);
        if (dx > 50 && Math.abs(dx) > Math.abs(dy) && (!inDrawer || (e.target as HTMLElement).closest('.head'))) this.setOpen(false);
      }
    }, { passive: true });
    this.drawer.addEventListener('pointerdown', () => { this.idle = 0; }, { passive: true });
    this.drawer.addEventListener('scroll', () => { this.idle = 0; }, { passive: true, capture: true });
    document.addEventListener('click', e => this.click(e));
    document.addEventListener('pointerdown', e => this.holdStart(e));
    for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) document.addEventListener(ev, () => { clearInterval(this.holdTimer); this.holdTimer = 0; });
  }

  /** the Keepsake reveal (ui/reveal.ts), above the game and the UI */
  showReveal(id: string, d: { rank: number; up: boolean }) { const ks = KEEPSAKE[id]; if (!ks) return; void revealKeepsake(ks, { ...d, effect: ks.desc.split('. ').pop()!.replace('{v}', String(Math.round(keepsakeValue(id, d.rank) * 100))) }, this.g.st.settings.reduceMotion); }
  /** the battle canvas on screen (CSS px, with the zoom transform), for pinch focus and Glimpse taps */
  sceneRect() { const r = this.stage.getBoundingClientRect(), S = this.scene; return { left: r.left + S.tx, top: r.top + S.css.top + S.ty, width: S.css.w * S.zoom, height: S.css.h * S.zoom }; }

  // ------------------------------------------------------------------ layout
  layout() {
    const W = window.innerWidth, H = window.innerHeight; this.dpr = window.devicePixelRatio || 1;
    this.land = W > H;
    const devW = Math.round(W * this.dpr), devH = Math.round(H * this.dpr);
    this.scene.layout(devW, devH);
    this.k = this.scene.k; this.p = this.k / this.dpr;
    const r = document.documentElement.style;
    r.setProperty('--p', this.p + 'px');
    const dh = Math.round(H * .52), dw = Math.round(Math.min(W * .56, 262 * this.p));
    r.setProperty('--dh', dh + 'px'); r.setProperty('--dw', dw + 'px');
    this.app.classList.toggle('land', this.land);
    this.applyOpen();
    const crypt = $('#crypthp'); if (crypt) crypt.style.top = ((404 - this.scene.camY) * this.p - 20 * this.p) + 'px';
  }
  setOpen(v: boolean) { if (this.open === v) return; this.open = v; this.idle = 0; this.applyOpen(); if (v) this.renderPane(true); audio.play('click'); this.coachCheck(); }
  applyOpen() {
    this.app.classList.toggle('open', this.open);
    const H = window.innerHeight, W = window.innerWidth;
    if (!this.open) this.stage.style.transform = '';
    else if (!this.land) {
      // push the scene up so the battle line sits just above the sheet
      const dh = H * .52; const fieldTop = (360 - this.scene.camY) * this.p;
      const shift = Math.min(dh - 6 * this.p, Math.max(0, fieldTop - 40 * this.p));
      this.stage.style.transform = `translateY(${-Math.round(shift)}px)`;
    } else {
      const dw = Math.min(W * .56, 262 * this.p); const shift = Math.min(dw * .5, 120 * this.p);
      this.stage.style.transform = `translateX(${-Math.round(shift)}px)`;
    }
  }

  // ------------------------------------------------------------------ helpers
  ico(name: string, extra = '') {
    const m = this.A.meta['i_' + name]; if (!m) return '';
    return `<i class="ico ${extra}" style="background-position:calc(var(--p)*${-m.x}) calc(var(--p)*${-m.y})"></i>`;
  }
  portrait(sprite: string) {
    const m = this.A.meta[sprite]; if (!m) return '<div class="pt"></div>';
    const big = m.h > 46; const ox = 14 - m.cx + (big ? -4 : 0); const oy = big ? -4 : 1;
    return `<div class="pt"><i style="width:calc(var(--p)*${m.w});height:calc(var(--p)*${m.h});left:calc(var(--p)*${ox});top:calc(var(--p)*${oy});background-position:calc(var(--p)*${-m.x}) calc(var(--p)*${-m.y})"></i></div>`;
  }
  costs(c: Cost, mult = 1) {
    return `<span class="costs">${Object.entries(c).filter(([, v]) => v).map(([r, v]) => {
      const ok = (this.g.st.res[r as Res] ?? 0) >= v! * mult; return `${this.ico(RES_ICON[r])}<span class="${ok ? '' : 'red'}">${fmt(v! * mult)}</span>`;
    }).join(' ')}</span>`;
  }
  toast(s: string) { const t = document.createElement('div'); t.className = 't'; t.innerHTML = s; $('#toast').appendChild(t); setTimeout(() => t.remove(), 3300); while ($('#toast').children.length > 3) $('#toast').firstChild!.remove(); }
  banner(s: string, cls = '') { const b = $('#banner'); b.innerHTML = `<div class="mid t ${cls}">${s}</div>`; b.classList.remove('show'); void b.offsetWidth; b.classList.add('show'); }

  // ------------------------------------------------------------------ HUD
  buildHud() {
    this.hud.innerHTML = `
      <div class="tl t"><div class="region"></div><div class="wave"><span class="big" id="wv">1</span><span class="mute">wave</span></div><div class="wbar"><i id="wp"></i></div>
        <div class="chips"><button class="chip warn" id="farm" data-a="advance" style="display:none">farming · advance ▸</button><span class="chip on" id="surge" style="display:none"></span><button class="chip" id="mapb" data-a="map">map</button><button class="chip" id="hallb" data-a="halls" style="display:none">halls</button><button class="chip on" id="ordb" data-a="orders" style="display:none"></button><button class="chip on" id="talbtn" data-a="talents" style="display:none"></button><button class="chip warn" id="chalb" data-a="chalquit" style="display:none">leave challenge</button><button class="chip warn" id="reclb" data-a="reclaimquit" style="display:none">back to the front</button></div></div>
      <div class="tr t"><div class="res" id="r-souls"></div><div class="rest"><div class="res mute" id="r-gold"></div><div class="res mute" id="r-corpses"></div><div class="res mute" id="r-bones"></div><div class="res mute" id="r-essence"></div><div class="res mute" id="r-vials"></div><div class="res mute" id="r-lore"></div></div>
        <div class="rate jade" id="rate"></div></div>
      <div id="boss" class="t"><div class="bh"><span class="amber" id="bn"></span><span id="bl"></span></div><div class="bar"><i id="bh"></i><b style="left:25%"></b><b style="left:50%"></b><b style="left:75%"></b></div><div class="sub mute" id="bt"></div></div>
      <div id="rail"><button class="chip on" data-a="auto" id="autochip">auto</button>${SPELLS.map(s => this.skillHtml(s.id, true)).join('')}</div>
      <div id="crypthp" class="t"><span>crypt</span><div class="bar"><i id="ch"></i></div></div>
      <div class="bl t"><span id="legion"></span></div>
      <div class="br"><button class="chip" data-a="settings">menu</button>${__DEV_TOOLS__ ? '<button class="chip warn" data-a="dev">dev</button>' : ''}</div>
      <button id="handle" data-a="toggle" class="t"><span>swipe up</span><i></i></button>`;
  }
  skillHtml(id: SpellId, label: boolean) {
    const s = SPELLS.find(x => x.id === id)!;
    return `<div class="sk"><button class="skill" data-a="cast:${id}" id="${label ? 'r' : 'd'}-${id}"><svg viewBox="-14 -14 28 28"><circle r="13" fill="none" stroke="#3c424c" stroke-width=".9"/><circle class="arc" r="13" fill="none" stroke="#6effcd" stroke-width="1" transform="rotate(-90)" stroke-dasharray="81.7" stroke-dashoffset="0"/></svg>${this.ico(s.icon)}</button><span class="t lbl" id="${label ? 'r' : 'd'}l-${id}">${s.id}</span></div>`;
  }
  updateHud() {
    const ch = document.getElementById('crypthp'); if (ch) { ch.style.transform = `translateX(${-Math.round(this.scene.camX) * this.p}px)`; ch.style.visibility = this.scene.zoomed ? 'hidden' : ''; }
    const g = this.g, st = g.st, b = g.battle, reg = REGIONS[st.region];
    const set = (id: string, h: string) => { const e = document.getElementById(id); if (e && e.innerHTML !== h) e.innerHTML = h; };
    const chl = st.challenge, cdef = chl ? CHALLENGE[chl.id] : null;
    set('wv', chl ? `${chl.wave}/${cdef!.waves}` : String(st.wave));
    const rg = this.hud.querySelector('.region') as HTMLElement; const rn = cdef ? `challenge · ${cdef.name} · ${TIERS[chl!.tier].name}` : st.reclaim ? `reclaim · ${reg.name}` : reg.name + (st.wave > WAVES_PER_REGION ? ' · endless' : ''); if (rg.textContent !== rn) rg.textContent = rn;
    const inR = ((st.wave - 1) % WAVES_PER_REGION) + 1;
    ($('#wp')).style.width = (cdef ? (chl!.wave - 1) / cdef.waves * 100 : st.wave > 30 ? 100 : inR / WAVES_PER_REGION * 100) + '%';
    const cb = $('#chalb'); cb.style.display = chl ? '' : 'none'; const rb = $('#reclb'); rb.style.display = st.reclaim ? '' : 'none';
    set('r-souls', `<span>${fmt(st.res.souls)}</span>${this.ico('soul')}`);
    set('r-gold', `<span>${fmt(st.res.gold)}</span>${this.ico('gold')}`);
    set('r-corpses', `<span>${fmt(st.res.corpses)}</span>${this.ico('corpse')}`);
    set('r-bones', `<span>${fmt(st.res.bones)}</span>${this.ico('bone')}`);
    set('r-vials', st.res.vials > 0 ? `<span>${fmt(st.res.vials)}</span>${this.ico('blood')}` : '');
    set('r-lore', st.res.lore > 0 && st.unl.darkknow ? `<span>${fmt(st.res.lore)}</span>${this.ico('scroll')}` : '');
    set('r-essence', st.res.essence > 0 || st.structs.well ? `<span>${fmt(st.res.essence)}</span>${this.ico('essence')}` : '');
    set('rate', st.rates.souls > 0 ? `+${fmt(st.rates.souls)}/s` : '');
    const farm = $('#farm'); farm.style.display = st.farming ? '' : 'none';
    $('#mapb').classList.toggle('locked', !isOpen(st, 'map'));
    { const hb = $('#hallb'), on = anyHallOpen(this), html = 'halls' + (on && anyHallDot(this) ? '<span class="dot"></span>' : ''); hb.style.display = on ? '' : 'none'; if (hb.innerHTML !== html) hb.innerHTML = html; }
    const tb = $('#talbtn'), tp = pointsFree(st); tb.style.display = tp > 0 ? '' : 'none'; if (tp > 0 && tb.textContent !== `grimoire ${tp}`) tb.textContent = `grimoire ${tp}`;
    const ordb = $('#ordb'); const oc = g.claimable(); ordb.style.display = oc > 0 ? '' : 'none'; if (oc > 0 && ordb.textContent !== `orders ${oc}`) ordb.textContent = `orders ${oc}`;
    const surge = $('#surge'); const sl = st.surgeUntil - st.clock; surge.style.display = sl > 0 ? '' : 'none'; if (sl > 0) surge.textContent = `soul surge ${fmtTime(sl)}`;
    // boss
    const boss = b.foes.find(f => f.boss && f.state !== 'dead');
    const bx = $('#boss');
    if (boss) {
      const d = ENEMY[boss.key]; bx.style.display = 'block';
      set('bn', (boss.elite ? `<span class="amber">elite</span> ${d.name}` : `${d.name}${d.title ? ', ' + d.title : ''}`) + (d.trait ? ` <span style="color:${TRAIT_INFO[d.trait].col}">· ${d.trait}</span>` : '')); set('bl', `lv ${gwOf(st.region, st.wave) + 1}`);
      ($('#bh')).style.width = (boss.hp / boss.maxHp * 100) + '%';
      set('bt', boss.enraged ? '<span class="red">enraged</span>' : `${Math.max(0, Math.ceil(b.bossT))}s`);
    } else bx.style.display = 'none';
    // crypt hp
    ($('#ch')).style.width = (b.crypt.hp / b.crypt.max * 100) + '%';
    const used = usedCap(st, g.m); set('legion', `legion ${used}/${g.m.cap}`);
    // skills
    const autoOk = g.m.autoCast;
    for (const pre of ['r', 'd']) {
      const ac = document.getElementById(pre === 'r' ? 'autochip' : 'dautochip');
      if (ac) { ac.style.display = autoOk ? '' : 'none'; ac.classList.toggle('on', st.spellAuto); ac.textContent = pre === 'd' ? (st.spellAuto ? 'auto on' : 'auto off') : 'auto'; }
      for (const s of SPELLS) {
        const btn = document.getElementById(`${pre}-${s.id}`); if (!btn) continue;
        const locked = !b.spellKnown(s.id); const cd = b.cd[s.id];
        const wrap = btn.parentElement as HTMLElement; const hide = !!s.crypt && locked; if (wrap.style.display !== (hide ? 'none' : '')) wrap.style.display = hide ? 'none' : ''; const frac = locked ? 1 : cd / s.cd;
        btn.classList.toggle('locked', locked); btn.classList.toggle('cd', cd > 0); btn.classList.toggle('ready', !locked && cd <= 0 && b.castable(s.id));
        (btn.querySelector('.arc') as SVGElement).setAttribute('stroke-dashoffset', String(81.7 * frac));
        const lb = document.getElementById(`${pre}l-${s.id}`); if (lb) { const t = locked ? `wave ${s.unlockGw + 1}` : cd > 0 ? `${Math.ceil(cd)}s` : s.id; if (lb.textContent !== t) lb.textContent = t; lb.className = 't lbl ' + (cd > 0 || locked ? 'mute' : ''); }
      }
    }
  }

  // ------------------------------------------------------------------ drawer
  buildDrawer() {
    this.drawer.innerHTML = `<div class="head"><div class="grab"></div><span class="mute" id="hidetxt"></span><button class="chip" data-a="pin" id="pin">pin</button></div>
      <div class="skills">${SPELLS.map(s => this.skillHtml(s.id, false)).join('')}<button class="chip on auto" data-a="auto" id="dautochip">auto on</button></div>
      <div id="tabs">${TABS.map(t => `<button data-a="tab:${t}" id="tab-${t}">${t}</button>`).join('')}<button data-a="halls" id="tab-halls" class="halls">halls ▸</button></div><div id="pane"></div>`;
  }
  updateDrawerHead() {
    const s = this.g.st.settings;
    const ht = $('#hidetxt'); const t = s.autoHide ? `hides after ${s.hideDelay}s idle` : 'pinned open';
    if (ht.textContent !== t) ht.textContent = t;
    const pin = $('#pin'); pin.classList.toggle('on', !s.autoHide); pin.textContent = s.autoHide ? 'pin' : 'pinned';
    for (const t of TABS) {
      const b = document.getElementById('tab-' + t)!; b.classList.toggle('on', t === this.tab);
      const dot = this.tabDot(t); const html = t + (dot ? '<span class="dot"></span>' : '');
      if (b.innerHTML !== html) b.innerHTML = html;
    }
    const hb = $('#tab-halls'), on = anyHallOpen(this), hh = 'halls ▸' + (on && anyHallDot(this) ? '<span class="dot"></span>' : '');
    hb.style.display = on ? '' : 'none'; if (hb.innerHTML !== hh) hb.innerHTML = hh;
  }
  tabDot(t: Tab) {
    const g = this.g, st = g.st;
    if (t === 'rites') return st.exps.some(e => e.end <= st.clock);
    if (t === 'shop') return !st.daily.claimed;
    return false;
  }
  renderPane(force = false) {
    const fn: Record<Tab, () => string> = {
      legion: () => this.paneLegion(), crypt: () => this.paneCrypt(), rites: () => this.paneRites(), codex: () => this.paneCodex(), shop: () => this.paneShop(),
    };
    const html = fn[this.tab]();
    if (force || html !== this.lastPaneHtml) { const p = $('#pane'); const sc = p.scrollTop; p.innerHTML = html; p.scrollTop = force ? 0 : sc; this.lastPaneHtml = html; }
  }
  paneLegion() { return P.paneLegion(this); }
  paneCrypt() { return P.paneCrypt(this); }
  paneResearch() { return P.paneResearch(this); }
  paneRelics() { return P.paneRelics(this); }
  relicList(can: boolean) { return P.relicList(this, can); }
  paneRites() { return P.paneRites(this); }
  paneThrone() { return P.paneThrone(this); }
  paneCodex() { return P.paneCodex(this); }
  adButton(p: AdPlacement, action: string, label: string) { return P.adButton(this, p, action, label); }
  paneShop() { return P.paneShop(this); }

  // ------------------------------------------------------------------ actions
  holdStart(e: PointerEvent) {
    const t = (e.target as HTMLElement).closest('[data-hold]') as HTMLElement | null; if (!t) return;
    clearInterval(this.holdTimer); let n = 0;
    this.holdTimer = window.setInterval(() => { n++; if (n > 3) this.act(t.dataset.a!, true); }, 110);
  }
  click(e: MouseEvent) {
    const t = (e.target as HTMLElement).closest('[data-a]') as HTMLElement | null; if (!t) return;
    this.idle = 0; this.act(t.dataset.a!, false);
  }
  act(a: string, repeat: boolean) {
    const g = this.g, st = g.st; const [k, v, w, x4] = a.split(':');
    if (!repeat) audio.play('click');
    switch (k) {
      case 'toggle': this.setOpen(!this.open); break;
      case 'tab': this.tab = v as Tab; this.expanded = null; track('tab_open', { tab: v }); this.renderPane(true); this.coachCheck(); break;
      case 'pin': st.settings.autoHide = !st.settings.autoHide; this.toast(st.settings.autoHide ? 'drawer hides when idle' : 'drawer pinned open'); break;
      case 'mult': st.settings.buyMult = Number(v); break;
      case 'expand': this.expanded = this.expanded === v ? null : v; break;
      case 'psave': if (g.savePreset(+v)) this.toast(`preset ${+v + 1} saved`); break;
      case 'pload': this.toast(g.loadPreset(+v) ? `preset ${+v + 1} loaded` : `preset ${+v + 1} is empty`); break;
      case 'row': { const r = g.setRow(v); if (r) this.toast(`${UNIT[v].name}: ${r} row`); break; }
      case 'lvl': if (g.levelUp(v)) { audio.play('level'); native.vibrate(8); } break;
      case 'raise': { const r = g.summon(v); if (r === 'ok') { audio.play('summon'); native.vibrate(12); } else if (!repeat) this.toast(r === 'capacity' ? 'legion is at capacity. upgrade the crypt heart.' : r === 'cost' ? 'not enough corpses or souls' : r === 'unique' ? 'only one can be raised each reign' : 'locked'); break; }
      case 'build': if (g.upgradeStruct(v)) { audio.play('level'); native.vibrate(10); } break;
      case 'refine': st.refine = !st.refine; break;
      case 'study': if (g.startResearch(v)) audio.play('level'); break;
      case 'equip': if (!g.equipRelic(v)) this.toast('no free relic slot. upgrade the reliquary.'); break;
      case 'unequip': g.unequip(v as Slot); break;
      case 'relicup': if (g.upgradeRelic(v)) audio.play('relic'); break;
      case 'send': if (!g.sendExpedition(v)) this.toast(st.exps.length >= g.m.expSlots ? 'all parties are out' : 'not enough free units for that squad'); else audio.play('summon'); break;
      case 'claim': { const r = g.claimExpedition(Number(v)); if (r) { audio.play('victory'); this.toast('expedition returned: ' + Object.entries(r.rw).map(([a, b]) => `${fmt(b!)} ${a}`).join(', ')); if (r.relic) this.relicFound(r.relic); } break; }
      case 'succeed': this.confirmSuccession(); break;
      case 'ascend': this.confirmAscend(); break;
      case 'confirmascend': { const n = g.ascend(); this.closeModal(); if (n) { this.banner(`dominion · +${n} dominion shards`, 'amber'); audio.play('victory'); native.vibrate(40); openHall(this, 'throne'); } break; }
      case 'doctrine': if (g.chooseDoctrine(v)) audio.play('relic'); break;
      case 'drank': if (g.rankDoctrine(v)) audio.play('relic'); break;
      case 'edict': if (g.buyEdict(v)) audio.play('relic'); break;
      case 'sigil': if (g.buySigil(v)) audio.play('relic'); break;
      case 'cast': if (g.cast(v as SpellId)) { audio.play(v); native.vibrate(15); } break;
      case 'auto': if (g.m.autoCast) { st.spellAuto = !st.spellAuto; } break;
      case 'advance': g.advance(); break;
      case 'settings': this.settings(); break;
      case 'dev': this.devHook?.(); break;
      case 'close': this.closeModal(); break;
      case 'chest': if (!st.daily.claimed) { st.daily.claimed = true; const r = g.chestReward(); g.grant(r); audio.play('relic'); this.toast('dark chest: ' + Object.entries(r).map(([a, b]) => `${fmt(b!)} ${a}`).join(', ')); } break;
      case 'ad': this.pendingIdx = Number(x4 ?? 0); this.rewarded(v as AdPlacement, w); break;
      case 'buy': this.purchase(v); break;
      case 'cosmetic': if (v === 'moonlit') st.cosmetic.crypt = st.cosmetic.crypt === 'moonlit' ? 'default' : 'moonlit'; if (v === 'spectral') st.cosmetic.vfx = st.cosmetic.vfx === 'spectral' ? 'jade' : 'spectral'; this.applyCosmetics(); break;
      case 'set': { const s = st.settings as any; if (v === 'hideDelay') s.hideDelay = s.hideDelay === 6 ? 10 : s.hideDelay === 10 ? 3 : 6; else if (v === 'quality') s.quality = s.quality === 'high' ? 'med' : s.quality === 'med' ? 'low' : 'high'; else s[v] = !s[v];
        if (v === 'reminders' && s.reminders) native.notify.request();
        this.applySettings(); this.settings(); break; }
      case 'travel': g.travel(Number(v)); this.closeModal(); break;
      case 'seal': { const kind = (w === 'bought' ? 'bought' : 'free') as 'free' | 'bought'; const i = Number(v);
        if (g.seal(i, kind)) { audio.play('relic'); track('relief_seal', { region: REGIONS[i].id, kind }); this.toast(`${REGIONS[i].name} is sealed for ${kind === 'free' ? 6 : 12} more hours`); W.worldMap(this, i); }
        else this.toast(kind === 'free' ? 'the free seal is used. it comes back 24 hours after you used it.' : 'no bought seals left. the seal pack is in the store.'); break; }
      case 'sealpack': this.buySeals(); break;
      case 'reclaimquit': g.leaveReclaim(); this.toast('the legion marches back to the front.'); break;
      case 'orders': this.tab = 'codex'; this.setOpen(true); this.renderPane(true); break;
      case 'oclaim': { const r = g.claimObjective(v); if (r) { audio.play('relic'); this.toast('reward: ' + Object.entries(r).map(([a, b]) => `${fmt(b!)} ${a}`).join(', ')); track('objective_claim', { id: v }); } break; }
      case 'obonus': { const r = g.claimBonus(v === 'w'); if (r) { audio.play('victory'); this.toast(`${v === 'w' ? 'weekly' : 'daily'} set complete: ` + Object.entries(r).map(([a, b]) => `${fmt(b!)} ${a}`).join(', ')); track('objective_set', { kind: v === 'w' ? 'weekly' : 'daily' }); } break; }
      case 'talents': talentCard(this); break;
      case 'halls': openHall(this, null); track('tab_open', { tab: 'halls' }); break;
      case 'hall': openHall(this, v); if (this.halls.id) track('tab_open', { tab: 'hall_' + v }); break;
      case 'hallsclose': closeHalls(this); break;
      case 'cata': openHall(this, 'catacombs'); break;
      case 'door': this.cataShow(v); break;
      case 'dooropen': if (g.openDoor(v)) { audio.play('level'); native.vibrate(14); this.toast(`the door groans open: ${DOOR[v].name}`); } this.cataShow(v); break;
      case 'pick': if (g.pickForm(v, Number(w))) { audio.play('summon'); native.vibrate(20); this.toast(`the ${UNIT[v].name} rises anew as ${FORM_STATS[v][Number(w) - 1].name}`); } this.cataShow(); break;
      case 'exhume': if (g.exhume(v)) this.toast(`the ${UNIT[v].name} is exhumed. choose its form again.`); this.cataShow(); break;
      case 'dual': g.setDual(v, w === 'off' ? null : Number(w)); this.cataShow(); break;
      case 'chal': { const [id, t] = v.split('.'); if (g.startChallenge(id, Number(t))) { this.setOpen(false); audio.play('summon'); track('challenge_start', { id, tier: Number(t) }); } break; }
      case 'chalquit': g.abandonChallenge(); this.toast('you left the challenge. back to the campaign.'); break;
      case 'pact': if (g.signContract(v)) { audio.play('relic'); this.toast(`${CONTRACT[v].name} signed: ${CONTRACT[v].reward}`); track('contract_sign', { id: v }); } break;
      case 'unpact': { const id = st.contract; g.cancelContract(); this.toast('the pact is broken. its reward is lost.'); track('contract_cancel', { id }); break; }
      case 'talb': talentCard(this, v); break;
      case 'learn': if (g.learnTalent(v)) { audio.play('relic'); track('talent', { id: v, rank: st.necro.talents[v] }); talentCard(this); } break;
      case 'respec': if (g.respecTalents()) { track('talent_respec', {}); talentCard(this); } else this.toast('not enough relic shards'); break;
      case 'map': if (!isOpen(st, 'map')) { this.toast(`the world map opens when you ${UNLOCK.map.tease}.`); break; } (this as any).mapSel = undefined; W.worldMap(this); break;
      case 'wmreg': W.worldMap(this, Number(v)); break;
      case 'crypt': if (g.upgradeCrypt(v)) { audio.play('relic'); track('eternal_crypt', { region: v, level: st.realm.crypts[v] }); W.worldMap(this, (this as any).mapSel); } else this.toast('not enough relic shards'); break;
      case 'raisecrypt': this.closeModal(); this.banner(`crypt raised · ${REGIONS[Number(v)].name}`, 'amber'); audio.play('summon'); break;
      case 'offline': this.claimOffline(Number(v)); break;
      case 'skiptut': st.tut.done = true; this.coach(null); break;
      case 'coachok': st.tut.step++; this.coach(null); this.coachCheck(); break;
      case 'cloud': this.cloudMenu(); break;
      case 'csignin': case 'csignup': this.cloudAuth(k === 'csignup'); break;
      case 'cgoogle': this.cloudAuth(false, 'google'); break;
      case 'cplay': this.cloudAuth(false, 'play'); break;
      case 'feedback': this.feedback(); break;
      case 'update': native.openStore(); this.closeModal(); break;
      case 'adprivacy': this.closeModal(); native.ads.privacy(); break;
      case 'privpolicy': native.openUrl('https://z2six.dev/en/apps/necro-imperium/privacy'); break;
      case 'privmail': native.openUrl('mailto:privacy@z2six.dev?subject=Necro%20Imperium%20data%20deletion'); break;
      case 'restore': providers.billing.owned().then(skus => { const n = PRODUCTS.filter(p => skus.includes(p.sku)).length; this.toast(n ? `restored ${n} purchase${n > 1 ? 's' : ''}` : 'no purchases found on this google account'); this.renderPane(true); }); break;
      case 'fbkind': this.fbKind = v === 'feedback' ? 'feedback' : 'bug'; this.feedback(true); break;
      case 'fbsend': this.feedbackSend(); break;
      case 'redeem': M.redeem(this); break;
      case 'redeemsend': M.redeemSend(this); break;
      case 'creset': this.cloudDo(async () => { await cloud.resetPassword(this.inp('cmail')); return 'password reset email sent'; }); break;
      case 'cup': this.cloudDo(async () => { await cloud.upload(st); return 'uploaded to the cloud'; }); break;
      case 'cdown': this.cloudDo(async () => { const r = await cloud.download(); if (!r) return 'no cloud save yet'; this.cloudOffer(r.st, r.meta, true); return ''; }); break;
      case 'cuse': if (this.pendingCloud) { this.g.replaceState(this.pendingCloud); this.pendingCloud = null; this.applySettings(); this.applyCosmetics(); this.closeModal(); this.toast('cloud save loaded'); this.renderPane(true); } break;
      case 'ckeep': this.pendingCloud = null; this.closeModal(); this.cloudDo(async () => { await cloud.upload(this.g.st); return 'this device\'s save is now in the cloud'; }, false); break;
      case 'cout': cloud.signOut(); this.cloudMenu(); break;
      case 'cdel': this.modalCard(`<h2>delete your account?</h2><div class="mute">this permanently deletes your necro imperium account and its cloud save. your progress on this device stays, and purchases stay with your google play account (use restore purchases).</div>
        <div class="mute" id="cmsg"></div><div class="btns"><button class="cta" data-a="cloud"><span class="l">keep it</span></button><button class="cta ok" data-a="cdelok"><span class="l red">delete</span></button></div>`); break;
      case 'cdelok': this.deleteAccount(); break;
      case 'remindon': st.settings.reminders = true; native.notify.request(); this.closeModal(); this.toast('reminders on'); track('reminders_on'); break;
      case 'cdelpw': this.deleteAccount(this.inp('cpass')); break;
      case 'cdelg': this.deleteAccount(undefined, 'google'); break;
      case 'cdelp': this.deleteAccount(undefined, 'play'); break;
      case 'confirmsucc': { const n = g.succession(); this.closeModal(); this.banner(`a new reign · +${n} sigils`, 'amber'); audio.play('victory'); this.renderPane(true); break; }
    }
    if (this.open) this.renderPane();
    this.onSave();
  }
  applySettings() {
    const s = this.g.st.settings; this.scene.reduce = s.reduceMotion; this.scene.quality = s.quality; this.scene.numbers = s.numbers;
    this.app.classList.toggle('reduce', s.reduceMotion); audio.setOn(s.sound);
  }
  applyCosmetics() { this.scene.vfxCol = this.g.st.cosmetic.vfx === 'spectral' ? '#c0a0ff' : '#6effcd'; this.scene.vfxDim = this.g.st.cosmetic.vfx === 'spectral' ? '#8a60ff' : '#2be0a6'; }

  async rewarded(p: AdPlacement, action: string) {
    const g = this.g; if (g.adLeft(p) <= 0) return;
    let ok = !!g.st.ent.patronage;
    if (!ok) { track('ad_start', { placement: p }); ok = await providers.ads.show(p); if (ok) track('ad_reward_granted', { placement: p }); }
    else track('patron_claim', { placement: p });
    if (!ok) { this.toast('no video available right now'); return; }
    g.useAd(p);
    if (action === 'surge') { g.surge(); this.toast('soul surge: double souls for 30 minutes'); }
    else if (action === 'chest2') { const r = g.chestReward(); g.grant(r); this.toast('dark chest opened'); }
    else if (action === 'hasten') { g.hasten(Number(this.pendingIdx)); }
    else if (action.startsWith('off')) { this.claimOffline(2); }
    this.renderPane(true);
  }
  pendingIdx = 0;
  /** the seal pack is a consumable: granted on each confirmed purchase (store stub until Play consumables are wired) */
  async buySeals() {
    track('purchase_start', { product_id: SEAL_PACK.sku }); const r = await providers.billing.purchase(SEAL_PACK.sku);
    track('purchase_result', { product_id: SEAL_PACK.sku, result: r });
    if (r === 'ok') { this.g.grantSeals(); track('purchase_granted', { product_id: SEAL_PACK.sku }); audio.play('victory'); this.toast('a 12 hour seal is ready. use it on the world map.'); if ((this as any).mapSel !== undefined && document.querySelector('.wmv')) W.worldMap(this, (this as any).mapSel); else this.renderPane(true); }
    else if (r === 'unavailable') this.modalCard(`<h2>store not connected</h2><div class="mute">the seal pack goes through google play billing, which connects when the game is listed on google play. nothing was charged.</div><div class="btns"><button class="cta ok" data-a="close"><span class="l">ok</span></button></div>`);
  }
  async purchase(id: string) {
    const p = PRODUCTS.find(x => x.id === id)!; track('purchase_start', { product_id: p.sku }); const r = await providers.billing.purchase(p.sku);
    track('purchase_result', { product_id: p.sku, result: r });
    // prod: main.ts grants (and logs purchase_granted) after the backend confirmed it; this covers the DEV fake store
    if (r === 'ok' && this.g.grantEntitlement(id)) track('purchase_granted', { product_id: p.sku });
    if (r === 'ok') { audio.play('victory'); this.toast(`${p.name}: thank you`); this.renderPane(true); }
    else if (r === 'pending') this.toast('payment pending. it unlocks as soon as google play confirms it.');
    else if (r === 'taken') this.modalCard(`<h2>linked to another account</h2><div class="mute">this purchase is linked to another account. sign in to cloud save with the account that bought it, then use restore purchases.</div><div class="btns"><button class="cta ok" data-a="close"><span class="l">ok</span></button></div>`);
    else if (r === 'refused') this.modalCard(`<h2>purchase not confirmed</h2><div class="mute">google play could not confirm this purchase, so nothing was unlocked. if you were charged, try restore purchases later or write to privacy@z2six.dev and we'll sort it out.</div><div class="btns"><button class="cta ok" data-a="close"><span class="l">ok</span></button></div>`);
    else if (r === 'unavailable') this.modalCard(`<h2>store not connected</h2><div class="mute">purchases go through google play billing, which connects when the game is listed on google play. nothing was charged.</div><div class="btns"><button class="cta ok" data-a="close"><span class="l">ok</span></button></div>`);
  }

  // ------------------------------------------------------------------ modals
  /** redraw the Catacombs where they are shown: their hall, else the old card */
  cataShow(sel?: string) {
    if (sel !== undefined) (this as any).cataSel = sel;
    if (this.halls.shown && this.halls.id === 'catacombs') renderHalls(this, false); else cataCard(this, sel);
  }
  hallsBack() { return hallsBack(this); }
  modalCard(html: string) { this.modal.innerHTML = `<div class="card">${html}</div>`; this.modal.classList.add('show'); }
  closeModal() {
    this.modal.classList.remove('show'); this.modal.innerHTML = '';
    if (this.later.length) setTimeout(() => this.nextLater(), 0);
  }
  /** cards that must not replace one the player is reading (a conquest right after a relic drop) */
  later: (() => void)[] = [];
  whenFree(f: () => void) { if (this.modal.classList.contains('show')) this.later.push(f); else f(); }
  nextLater() { if (this.modal.classList.contains('show')) return; const f = this.later.shift(); f?.(); }
  pendingOffline: OfflineReport | null = null;
  showOffline(rep: OfflineReport) {
    this.pendingOffline = rep;
    const rows = Object.entries(rep.gains).filter(([, v]) => (v ?? 0) >= 1).map(([k, v]) => `<div class="kv"><span>${this.ico(RES_ICON[k])} ${k}</span><span class="jade">+${fmt(v!)}</span></div>`).join('');
    const capped = rep.used < rep.elapsed;
    const ad = this.g.st.ent.patronage || providers.ads.ready('offline2x') ? (this.g.adLeft('offline2x') > 0 ? `<button class="cta ok" data-a="ad:offline2x:off2"><span class="l">${this.g.st.ent.patronage ? '' : this.ico('ad')} claim x2</span></button>` : '') : '';
    this.modalCard(`<h2>while you slept</h2><div class="mute">away ${fmtTime(rep.elapsed)}${capped ? ` · counted ${fmtTime(rep.used)} (cap)` : ''} · the legion held ${REGIONS[rep.region].name} wave ${rep.wave} at ${Math.round(this.g.m.offlineEff * 100)}% efficiency</div>
      <div class="kv"><span>${this.ico('skull')} the living slain</span><span>${fmt(rep.kills)}</span></div>${rows}
      ${rep.research.length ? `<div class="kv"><span>${this.ico('scroll')} research finished</span><span>${rep.research.length}</span></div>` : ''}${rep.exps.length ? `<div class="kv"><span>${this.ico('map')} expeditions returned</span><span>${rep.exps.length}</span></div>` : ''}
      <div class="btns">${ad}<button class="cta ok" data-a="offline:1"><span class="l">claim</span></button></div>`);
  }
  claimOffline(mult: number) {
    if (!this.pendingOffline) return;
    const away = this.pendingOffline.elapsed;
    this.g.applyOffline(this.pendingOffline, mult); this.pendingOffline = null; this.closeModal(); audio.play('victory'); this.onSave();
    track('offline_claim', { away_min: Math.round(away / 60), mult });
    // ask once, at the moment reminders make sense: right after a long absence
    const st = this.g.st;
    if (away >= 3600 && !st.settings.reminders && !st.tut.seen.reminders && native.notify.available()) {
      st.tut.seen.reminders = true;
      this.modalCard(`<h2>want a nudge?</h2><div class="mute">we can remind you when your crypt is full, an expedition returns, or your daily chest is ready. a few a day at most. you can turn this off in the menu.</div>
        <div class="btns"><button class="cta" data-a="close"><span class="l">no thanks</span></button><button class="cta ok" data-a="remindon"><span class="l">remind me</span></button></div>`);
    }
  }
  confirmSuccession() {
    const g = this.g; if (!g.canSucceed()) { this.toast('the throne is not ready'); return; }
    const n = sigilsForSuccession(g.st, g.m);
    this.modalCard(`<h2>throne succession</h2><div>seal your power and begin a new reign with <span class="jade">${n} sigils</span>.</div><div class="mute">your legion, crypt, resources and regions reset. relics, shards, sigils, permanent research and the codex remain.</div>
      <div class="btns"><button class="cta" data-a="close"><span class="l">not yet</span></button><button class="cta amb ok" data-a="confirmsucc"><span class="l">succeed</span></button></div>`);
  }
  confirmAscend() {
    const g = this.g; if (!g.canAscend()) { this.toast('the dominion is not ready'); return; }
    const n = g.dominionGain(), keep = Math.floor(g.dominionSigils() * .1 * (g.st.dominion.edicts.inherit ?? 0));
    this.modalCard(`<h2>dominion ascension</h2><div>seal the throne itself and rise with <span class="jade">${n} dominion shards</span>.</div><div class="mute">everything a succession resets, plus your sigils and the whole sigil tree${keep ? ` (you keep ${keep} sigils)` : ''}. relics, shards, your level and talents, edicts, banners and eternal crypts remain. you choose a new doctrine after.</div>
      <div class="btns"><button class="cta" data-a="close"><span class="l">not yet</span></button><button class="cta amb ok" data-a="confirmascend"><span class="l">ascend</span></button></div>`);
  }
  relicFound(id: string) {
    const r = RELIC[id]; audio.play('relic');
    this.modalCard(`<h2 style="color:${RARITY_COLOR[r.rarity]}">${r.name}</h2><div class="mute">${r.rarity} ${r.slot} relic</div><div>${r.desc.replace('{v}', (r.base * 100).toFixed(0)).replace('{v2}', '0')}</div>
      <div class="btns"><button class="cta ok" data-a="close"><span class="l">claim</span></button></div>`);
  }
  settings() { return M.settings(this); }

  // ------------------------------------------------------------------ feedback / bug report (studio hub)
  fbKind: 'bug' | 'feedback' = 'bug'; fbMsg = ''; fbMail = ''; fbShot = false; fbNote = ''; fbBusy = false;
  feedback(keep = false) { return M.feedback(this, keep); }
  fbKeep() { return M.fbKeep(this); }
  async feedbackSend() { return M.feedbackSend(this); }

  // ------------------------------------------------------------------ cloud save
  pendingCloud: GameState | null = null; cloudMsg = '';
  inp(id: string) { return ((document.getElementById(id) as HTMLInputElement | null)?.value ?? '').trim(); }
  cloudMenu() { return M.cloudMenu(this); }
  async cloudDo(fn: () => Promise<string>, reopen = true) { return M.cloudDo(this, fn); }
  /** account deletion; Firebase wants a recent sign-in, so on 'REAUTH' the player confirms who they are first */
  async deleteAccount(password?: string, via?: 'google' | 'play') { return M.deleteAccount(this, password, via); }
  async cloudAuth(create: boolean, via: '' | 'google' | 'play' = '') { return M.cloudAuth(this, create, via); }
  /** a cloud save that differs from this device: let the player pick */
  cloudOffer(st: GameState, meta: { savedAt: number; maxGw: number; play: number; succession: number }, manual: boolean) { return M.cloudOffer(this, st, meta, manual); }

  // ------------------------------------------------------------------ game events
  onGame(k: string, d: any) {
    if (k === 'research') { this.toast(`research complete: ${RESEARCH.find(r => r.id === d)!.name}`); audio.play('relic'); }
    if (k === 'objdone') { this.toast(`order complete: ${objText(d, this.g.st.obj.daily.concat(this.g.st.obj.weekly).find(s => s.id === d)?.target ?? 0)}`); audio.play('relic'); track('objective_complete', { id: d }); }
    if (k === 'levelup') { this.banner(`the necromancer reaches level ${d}`, 'jade'); this.toast('a grimoire point to spend: legion tab, grimoire'); audio.play('victory'); track('necro_level', { level: Number(d) }); }
    // seal analytics (Balance, 2026-12-02): free seal used, region sealed, relief arrival
    if (k === 'seal') { const id = REGIONS[d.i]?.id ?? String(d.i); if (d.kind === 'free') track('free_seal_used', { region: id }); track('region_sealed', { region: id, kind: d.kind, hours: d.kind === 'free' ? 6 : 12 }); }
    if (k === 'relief') track('relief_arrival', { region: REGIONS[d.i]?.id ?? String(d.i), waves: d.waves, fell: d.fell });
    if (k === 'relief') { const r = REGIONS[d.i]; this.toast(d.fell ? `the crown has retaken all of ${r.name}. your banner fell.` : `a relief army retook ${d.waves} waves of ${r.name}. its tithe shrinks.`); audio.play('retreat'); track('relief_arrival', { region: r.id, waves: d.waves, fell: d.fell }); }
    if (k === 'unlock') { const u = UNLOCK[d]; if (u) { this.banner(`new: ${u.name}`, 'jade'); audio.play('relic'); track('system_unlocked', { id: d, play_min: Math.round(this.g.st.stats.play / 60) }); } }
    if (k === 'expready') this.toast(`${EXP[d].name}: the party has returned`);
    if (k === 'keepsake') { const ks = KEEPSAKE[d.keepsake]; this.showReveal(d.keepsake, d); this.toast(d.up ? (d.rank > 1 ? `${ks.name} rank ${d.rank}/${ks.cap}` : `new keepsake: ${ks.name}`) : `${ks.name} is at its highest rank`); audio.play('relic'); native.vibrate(20); track('glimpse_caught', { keepsake: ks.id, rank: d.rank }); }
    if (k === 'change' && this.open) this.renderPane();
  }
  battleEvents() {
    for (const e of this.g.battle.events) {
      if (e.t === 'wave' && e.big) { const b = ENEMY[e.s!]; this.banner(`${b.name}`, 'amber'); audio.play('boss'); }
      else if (e.t === 'region') { this.banner(REGIONS[e.v!].name); audio.play('victory'); }
      else if (e.t === 'conquer') { const i = e.v!; audio.play('victory'); native.vibrate(30); this.whenFree(() => W.conquest(this, i)); }
      else if (e.t === 'bosskill') { audio.play('victory'); this.toast(e.v ? `${ENEMY[e.s!].name} falls · +${e.v} essence · +${e.r} shards` : `the elite ${ENEMY[e.s!].name} falls${e.id ? ' · it carried a relic' : ''}`); }
      else if (e.t === 'relic') this.relicFound(e.s!);
      else if (e.t === 'chalwon') { const r = challengeReward(this.g.st.prestige.best, e.v!); audio.play('victory'); this.banner(`${CHALLENGE[e.s!].name} · ${TIERS[e.v!].name} won`, 'amber'); this.toast(`challenge won: ${fmt(r.shards)} shards, ${fmt(r.essence)} essence, ${fmt(r.xp)} experience`); track('challenge_won', { id: e.s!, tier: e.v! }); }
      else if (e.t === 'chalfail') { audio.play('retreat'); this.toast(`${CHALLENGE[e.s!].name}: the legion broke. back to the campaign.`); track('challenge_failed', { id: e.s! }); }
      else if (e.t === 'reclaimed') { audio.play('victory'); this.banner(`${REGIONS[e.v!].name} is yours again`, 'amber'); track('relief_reclaimed', { region: REGIONS[e.v!].id }); }
      else if (e.t === 'reclaimfail') { audio.play('retreat'); this.toast(`${e.s}. the legion falls back to the front. waves you retook stay yours.`); }
      else if (e.t === 'bounty' && e.v) this.toast(`wave retaken · bounty +${fmt(e.v)} gold, +${fmt(e.r ?? 0)} souls`);
      else if (e.t === 'retreat') { this.toast(`${e.s}. the legion falls back to farm wave ${this.g.st.wave}.`); audio.play('retreat'); }
      else if (e.t === 'hit' && e.side === 1) audio.play(Math.random() < .5 ? 'hit' : 'bone');
      else if (e.t === 'fdeath') audio.play('soul');
      else if (e.t === 'crypthit') audio.play('crypt');
      else if (e.t === 'explode') audio.play('explode');
      else if (e.t === 'spell' && this.g.st.spellAuto) audio.play(e.s!);
    }
  }

  // ------------------------------------------------------------------ tutorial
  coach(target: string | null, text?: string) {
    const c = $('#coach'), p = $('#pulse');
    if (!target || !text) { c.dataset.t = ''; c.classList.remove('show'); p.style.display = 'none'; this.coachStep = -1; return; }
    const el = document.querySelector(target) as HTMLElement | null; if (!el || !el.offsetParent) { c.classList.remove('show'); p.style.display = 'none'; return; }
    if (c.dataset.t !== text && el.closest('#pane')) el.scrollIntoView({ block: 'nearest' });   // the target must be on screen
    const r = el.getBoundingClientRect();
    if (c.dataset.t !== text) { c.dataset.t = text; c.innerHTML = `<div>${text}</div><div class="skip"><span data-a="coachok">ok</span> · <span data-a="skiptut">skip tutorial</span></div>`; }
    c.classList.add('show');
    const cw = c.offsetWidth, ch = c.offsetHeight;
    let top = r.top - ch - 10; if (top < 10) top = r.bottom + 10;
    c.style.left = Math.max(8, Math.min(window.innerWidth - cw - 8, r.left + r.width / 2 - cw / 2)) + 'px'; c.style.top = top + 'px';
    p.style.display = 'block'; p.style.left = r.left - 3 + 'px'; p.style.top = r.top - 3 + 'px'; p.style.width = r.width + 6 + 'px'; p.style.height = r.height + 6 + 'px';
  }
  coachCheck() {
    const st = this.g.st, t = st.tut; if (t.done) return this.coach(null);
    const g = this.g;
    const steps: [() => boolean, string, string][] = [
      [() => true, '#hud .tl', 'the living climb the pass to burn your crypt. your legion fights on its own. every kill gives souls.'],
      [() => st.res.souls >= lvlCost(UNIT.thrall, st.units.thrall.lvl) && !this.open, this.land ? '#handle' : '#handle', 'souls gathered. swipe up (or tap here) to open the drawer.'],
      [() => this.open && this.tab === 'legion', '#pane [data-a="lvl:thrall"]', 'level up your thralls. hold the button to buy repeatedly.'],
      [() => this.open && this.tab === 'legion' && st.res.corpses >= 3, '#pane [data-a="raise:thrall"]', 'fallen enemies leave corpses. raise them into new skeletons.'],
      [() => this.open && st.res.gold >= 40, '#tab-crypt', 'gold builds your crypt. the crypt heart raises your legion capacity.'],
      [() => this.open, '#pin', 'the pin keeps the drawer open until you swipe it down. unpin it to let it hide on its own.'],
      [() => g.battle.castable('burst'), this.open ? '#d-burst' : '#r-burst', 'cast soul burst on a crowd. kills from it give extra souls.'],
    ];
    if (t.step >= steps.length) { t.done = true; return this.coach(null); }
    const [cond, sel, txt] = steps[t.step];
    if (cond()) { this.coachStep = t.step; this.coach(sel, txt); } else this.coach(null);
  }

  // ------------------------------------------------------------------ per frame
  frame(dt: number) {
    this.updateHud();
    if (this.open) {
      this.updateDrawerHead();
      const s = this.g.st.settings;
      if (s.autoHide && !this.modal.classList.contains('show')) { this.idle += dt; if (this.idle > s.hideDelay) this.setOpen(false); }
      this.paneT += dt; if (this.paneT > .25) { this.paneT = 0; this.renderPane(); }
    }
    hallsFrame(this, dt);
    this.battleEvents();
    if (!this.g.st.tut.done) { this.coachT += dt; if (this.coachT > .4) { this.coachT = 0; this.coachCheck(); } }
  }
  coachT = 0;
}
