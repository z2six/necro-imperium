import { GameState, newGame } from './state';
import { drawGlimpses, catchGlimpse } from './glimpses';
import { cycleRow, savePreset, loadPreset } from './formation';
import { REGIONS, UNIT, UNITS, STRUCT, RESEARCH_BY, RELIC, EXP, EXPEDITIONS, SIGIL, SpellId, Cost, Res, AdPlacement, AD_LIMITS, WAVES_PER_REGION, Slot, Rarity, RESEARCH, parseGift, CRYPT_MAX, cryptCost } from './content';
import { computeMods, Mods, lvlCost, summonCost, structCost, canAfford, pay, usedCap, unitCap, awayCount, sigilsForSuccession, sigilNodeCost, rewardMult, unitStats, eternalUnlocked } from './mods';
import { Battle, grantRandomRelic, tally } from './battle';
import { checkUnlocks, isOpen } from './unlocks';
import { GATES } from '../content/gates';
import { syncKeys, resetCata, openDoor, pickForm, exhume, setDual } from './catacombs';
import { WRITS } from '../content/catacombs';
import { reliefTick, useSeal, SEAL_PACK, lostWaves, newRelief } from './relief';
import { DAILY, WEEKLY, DAILY_COUNT, WEEKLY_COUNT, pickObjectives, objReward } from '../content/objectives';
import type { ObjState } from './state';
import { live } from './live';
import { Rng } from './rng';
import { gainXp, necroLevel, canLearn, rank, spentIn } from './necro';
import { XP, respecCost } from '../content/talents';
import { CHALLENGE, CONTRACT, CHALLENGES_FROM_GW, challengeGw, weekChallenges } from '../content/challenges';
import { DOMINION_GATE, DOCTRINE, DOCTRINE_MAX, EDICT, dominionShardsFor, doctrineRankCost } from '../content/dominion';

export const DT = 1 / 20;
/** dark knowledge (CONCEPT §06): kept forever; per finished research, per 5 necromancer levels, and at each new reign */
export const LORE = { research: 1, milestone: 3, reign: (sigils: number) => 3 + Math.floor(Math.sqrt(Math.max(0, sigils))) };
/** the rite of succession is a fixed night of real time: library and sigil speed-ups don't apply */
const researchSpeed = (id: string, k: number) => id === 'rite' ? 1 : k;
const RARITY_UP: Record<Rarity, number> = { common: 1, uncommon: 1.5, rare: 2, epic: 3, legendary: 4 };

export interface OfflineReport { elapsed: number; used: number; gains: Partial<Record<Res, number>>; kills: number; research: string[]; exps: string[]; wave: number; region: number }
export type Listener = (kind: string, data?: any) => void;

export class Game {
  st: GameState; m: Mods; battle: Battle; rng = new Rng(Date.now() & 0xffff);
  listeners: Listener[] = []; dirty = true; acc = 0; objT = 0;
  constructor(st?: GameState) {
    this.st = st ?? newGame();
    drawGlimpses(this.st, () => this.rng.next());   // new games and older saves get their Glimpse draw
    this.m = computeMods(this.st);
    this.battle = new Battle(this.st, this.m, (Date.now() & 0xffffff) + 1);
    this.battle.syncArmy();
  }
  on(l: Listener) { this.listeners.push(l); }
  notify(kind: string, data?: any) { for (const l of this.listeners) l(kind, data); }
  // ---------------------------------------------------------------- formation (MGDD §09)
  setRow(id: string) { const u = UNIT[id]; if (!u) return null; const r = cycleRow(this.st, id, u.role); this.battle.rehome(); this.notify('change'); return r; }
  savePreset(i: number) { return savePreset(this.st, i); }
  loadPreset(i: number) { if (!loadPreset(this.st, i, (u, v) => { const ok = setDual(this.st, u, v); if (ok) this.battle.reform(u); return ok; })) return false; this.battle.rehome(); this.recompute(); this.notify('change'); return true; }
  // ---------------------------------------------------------------- Glimpses (MGDD §18b)
  /** a Glimpse caught in the current region: Keepsake granted or ranked up */
  catchGlimpse() { const r = catchGlimpse(this.st, REGIONS[this.st.region].id); if (!r) return null; tally(this.st, 'glimpse'); this.recompute(); this.notify('keepsake', r); return r; }
  // ---------------------------------------------------------------- catacombs (MGDD §07b)
  openDoor(id: string) { if (!openDoor(this.st, id)) return false; tally(this.st, 'door'); this.recompute(); return true; }
  pickForm(unit: string, f: number) { if (!pickForm(this.st, unit, f)) return false; this.battle.reform(unit); this.recompute(); this.notify('form', unit); return true; }
  exhume(unit: string) { if (!exhume(this.st, unit)) return false; this.battle.reform(unit); this.recompute(); return true; }
  setDual(unit: string, splitB: number | null) { if (!setDual(this.st, unit, splitB)) return false; this.battle.reform(unit); this.recompute(); return true; }
  recompute() {
    this.m = computeMods(this.st); this.battle.m = this.m; this.battle.refreshStats(); this.battle.syncArmy(); this.dirty = true;
    this.notify('change');
  }

  // ---------------------------------------------------------------- simulation
  /** advance the whole game by dt seconds of simulated time (battle + economy). */
  step(dt: number) {
    const st = this.st;
    st.clock += dt; st.stats.play += dt;
    this.battle.step(dt);
    if (this.battle.conquered) { this.battle.conquered = false; this.recompute(); }
    this.economy(dt);
  }
  economy(dt: number) {
    const st = this.st, m = this.m;
    const gy = st.structs.graveyard ?? 0;
    if (gy) { const c = gy * 1.5 / 60 * dt * m.corpse; st.res.corpses += c; }
    // research desks
    if (st.research.active.length) {
      for (const r of st.research.active) r.left -= dt * researchSpeed(r.id, m.research);
      const done = st.research.active.filter(r => r.left <= 0);
      if (done.length) {
        st.research.active = st.research.active.filter(r => r.left > 0);
        for (const r of done) { st.research.done[r.id] = true; st.res.lore += LORE.research; gainXp(st, XP.research); this.notify('research', r.id); }
        this.recompute();
      }
    }
    this.objT += dt; if (this.objT >= 1) { this.objT = 0; this.checkObjectives(); this.checkLevel(); this.checkUnlocks(); syncKeys(this.st); this.relief(); }
    for (const e of st.exps) if (e.end <= st.clock && !(e as any).ready) { (e as any).ready = true; this.notify('expready', e.id); }
    if (st.surgeUntil > 0 && st.surgeUntil <= st.clock && st.surgeUntil > st.clock - dt) this.recompute();
  }
  /** run the live simulation headlessly for `secs` (used by dev time skips <= 1h). Returns kills. */
  simulate(secs: number, onChunk?: (frac: number) => void) {
    const b = this.battle; b.headless = true;
    const steps = Math.round(secs / DT); let i = 0;
    const k0 = this.st.stats.kills;
    return new Promise<number>(res => {
      const chunk = () => {
        const end = Math.min(steps, i + 4000);
        for (; i < end; i++) this.step(DT);
        onChunk?.(i / steps);
        if (i < steps) setTimeout(chunk, 0); else { b.headless = false; b.events.length = 0; this.notify('change'); res(this.st.stats.kills - k0); }
      };
      chunk();
    });
  }

  // ---------------------------------------------------------------- offline
  computeOffline(elapsed: number): OfflineReport {
    const st = this.st, m = this.m, r = st.rates;
    const used = Math.min(elapsed, m.offlineCap);
    const eff = m.offlineEff * (live.config.offline_mult ?? 1);
    const gains: Partial<Record<Res, number>> = {};
    // battle income: live EMA rates measured while you played, at the wave you held, scaled by offline efficiency
    let rates = { ...r };
    if (rates.kps <= 0) { // never measured: estimate from wave rewards (conservative)
      const kps = .25; const rw = rewardMult(st.region * 30 + st.wave - 1);
      rates = { ...rates, kps, gold: kps * 3 * rw, souls: kps * 3 * rw, corpses: kps * .4, bones: kps * .4 * (st.structs.yard ?? 0), essence: 0 };
    }
    gains.gold = rates.gold * used * eff; gains.souls = rates.souls * used * eff;
    gains.corpses = rates.corpses * used * eff + (st.structs.graveyard ?? 0) * 1.5 / 60 * used * m.corpse;
    gains.bones = rates.bones * used * eff; gains.essence = rates.essence * used * eff;
    const research: string[] = [];
    const sim = st.research.active.map(a => ({ ...a }));
    for (const a of sim) if (a.left - elapsed * researchSpeed(a.id, m.research) <= 0) research.push(a.id);
    const exps = st.exps.filter(e => e.end <= st.clock + elapsed).map(e => e.id);
    return { elapsed, used, gains, kills: Math.floor(rates.kps * used * eff), research, exps, wave: st.wave, region: st.region };
  }
  applyOffline(rep: OfflineReport, mult = 1) {
    const st = this.st;
    for (const [k, v] of Object.entries(rep.gains)) st.res[k as Res] += (v ?? 0) * mult;
    st.stats.kills += rep.kills; tally(st, 'kill', rep.kills); gainXp(st, Math.floor(rep.kills * XP.offlineKills));
    // timers advance by the full elapsed time (research and expeditions are not capped)
    st.clock += rep.elapsed;
    for (const a of st.research.active) a.left -= rep.elapsed * researchSpeed(a.id, this.m.research);
    this.economy(0);
    this.relief();
    this.recompute();
  }
  /** relief armies march on the game clock; arrivals shrink tithes (see core/relief.ts) */
  relief() {
    if (!isOpen(this.st, 'relief')) { this.st.relief.t = this.st.clock; return []; } // relief marches only after the second conquest
    const arr = reliefTick(this.st); if (!arr.length) return arr;
    for (const a of arr) { tally(this.st, 'relief', a.waves); this.notify('relief', a); }
    this.recompute(); return arr;
  }
  seal(i: number, kind: 'free' | 'bought' = 'free') { const ok = useSeal(this.st, i, kind); if (ok) { this.notify('seal', { i, kind }); this.notify('change'); } return ok; }
  /** the seal pack: consumable, granted per confirmed purchase */
  grantSeals(n = SEAL_PACK.seals) { this.st.relief.bought += n; this.notify('change'); }
  /** march to a region whose lost waves the crown holds: a reclaim siege from the lowest lost wave */
  startReclaim(i: number) {
    const st = this.st, r = REGIONS[i], lost = r ? lostWaves(st, r.id) : 0;
    if (!r || !lost || st.challenge || i > st.regionUnlocked) return false;
    if (st.reclaim) this.battle.leaveReclaim();
    st.reclaim = { region: i, back: { region: st.region, wave: st.wave, farming: st.farming } };
    st.farming = false; this.battle.resetCrypt(); this.battle.advanceTo(i, WAVES_PER_REGION - lost + 1); this.battle.syncArmy(); this.notify('change'); return true;
  }
  leaveReclaim() { if (!this.st.reclaim) return; this.battle.leaveReclaim(); this.notify('change'); }

  // ---------------------------------------------------------------- unlock rules
  unitUnlocked(id: string) { const u = UNIT[id]; return (u.unique ? isOpen(this.st, u.unique) : this.st.maxGw >= u.unlockGw) || this.st.units[id].n > 0; }
  structUnlocked(id: string) {
    if (id === 'throne') return !!this.st.codex.bosses.lantern && !!this.st.research.done.rite;
    if (id === 'library') return isOpen(this.st, 'research') || (this.st.structs.library ?? 0) > 0;
    return this.st.maxGw >= STRUCT[id].unlockGw || (this.st.structs[id] ?? 0) > 0;
  }
  researchAvailable(id: string) {
    const d = RESEARCH_BY[id]; const st = this.st;
    if (st.research.done[id] || st.research.active.some(a => a.id === id)) return false;
    if ((st.structs.library ?? 0) < 1) return false;
    if (d.gw && st.maxGw < d.gw) return false;
    if (id === 'rite' && (st.tally.conquer ?? 0) < GATES.riteAfterConquests) return false;
    if (d.cost.lore && !isOpen(st, 'darkknow')) return false;
    return (d.req ?? []).every(r => st.research.done[r]);
  }

  // ---------------------------------------------------------------- actions
  levelUpCount(id: string, mult = this.st.settings.buyMult) {
    const u = UNIT[id]; const s = this.st.units[id]; let souls = this.st.res.souls; let n = 0, cost = 0;
    const lim = mult === 0 ? 1000 : mult;
    while (n < lim) { const c = lvlCost(u, s.lvl + n); if (c > souls) break; souls -= c; cost += c; n++; }
    if (n === 0) return { n: mult === 0 ? 1 : mult, cost: Array.from({ length: mult === 0 ? 1 : mult }, (_, i) => lvlCost(u, s.lvl + i)).reduce((a, b) => a + b, 0), ok: false };
    if (mult !== 0 && n < mult) { let c = 0; for (let i = 0; i < mult; i++) c += lvlCost(u, s.lvl + i); return { n: mult, cost: c, ok: false }; }
    return { n, cost, ok: true };
  }
  /** currency spent since the last analytics flush, by resource then item (platform/telemetry.ts reads and clears it) */
  spent: Record<string, Record<string, number>> = {};
  note(c: Partial<Record<Res, number>>, item: string) { for (const [r, v] of Object.entries(c)) if (v) { const b = (this.spent[item] ??= {}); b[r] = (b[r] ?? 0) + v; } }
  levelUp(id: string) {
    const r = this.levelUpCount(id);
    if (!r.ok || !this.unitUnlocked(id) || this.st.units[id].n <= 0) return false;
    this.st.res.souls -= r.cost; this.note({ souls: r.cost }, 'unit_level'); this.st.units[id].lvl += r.n;
    this.recompute(); this.notify('levelup', id); return true;
  }
  /** a brand-new unit type joins the legion at 85% of your best legion level */
  joinLevel(id: string) {
    const us = this.st.units[id]; if (us.n > 0 || us.lvl > 1) return us.lvl;
    return Math.max(1, Math.floor(Math.max(...Object.values(this.st.units).filter(x => x.n > 0).map(x => x.lvl), 1) * .85));
  }
  capFree() { return this.m.cap - usedCap(this.st, this.m); }
  summon(id: string) {
    const u = UNIT[id];
    if (!this.unitUnlocked(id)) return 'locked';
    if (u.unique && this.st.units[id].n > 0) return 'unique';
    if (u.family === 'spirit' && CONTRACT[this.st.contract]?.noSpirit) return 'pact';
    if (this.capFree() < unitCap(this.m, u)) return 'capacity';
    const c = summonCost(this.st, this.m, u);
    if (!canAfford(this.st, c)) return 'cost';
    pay(this.st, c); this.note(c, 'summon'); tally(this.st, 'summon');
    const us = this.st.units[id];
    if (us.n === 0 && us.lvl === 1) us.lvl = this.joinLevel(id);
    us.n++;
    this.recompute(); this.notify('summoned', id); return 'ok';
  }
  release(id: string) {
    const s = this.st.units[id]; if (s.n - awayCount(this.st, id) <= 0 || (id === 'thrall' && s.n <= 1)) return false;
    s.n--; this.recompute(); return true;
  }
  upgradeStruct(id: string) {
    const lvl = this.st.structs[id] ?? 0; const d = STRUCT[id];
    if (lvl >= d.max || !this.structUnlocked(id)) return false;
    const c = structCost(id, lvl);
    if (!canAfford(this.st, c)) return false;
    pay(this.st, c); this.note(c, 'structure'); this.st.structs[id] = lvl + 1; tally(this.st, 'build');
    if (id === 'heart') this.battle.resetCrypt();
    this.recompute(); this.notify('struct', id); return true;
  }
  startResearch(id: string) {
    const d = RESEARCH_BY[id];
    if (!this.researchAvailable(id) || this.st.research.active.length >= this.m.desks) return false;
    if (!canAfford(this.st, d.cost)) return false;
    pay(this.st, d.cost); this.note(d.cost, 'research'); this.st.research.active.push({ id, left: d.time, total: d.time }); tally(this.st, 'research');
    this.notify('change'); return true;
  }
  relicUpCost(id: string) { const l = this.st.relics.owned[id] ?? 1; return Math.ceil(4 * l * RARITY_UP[RELIC[id].rarity]); }
  upgradeRelic(id: string) {
    if (!this.st.relics.owned[id]) return false;
    const c = this.relicUpCost(id); if (this.st.res.shards < c || this.st.relics.owned[id] >= 20) return false;
    this.st.res.shards -= c; this.note({ shards: c }, 'relic_upgrade'); this.st.relics.owned[id]++; tally(this.st, 'relic'); this.recompute(); return true;
  }
  equipRelic(id: string) {
    const d = RELIC[id]; if (!this.st.relics.owned[id] || this.m.slots <= 0) return false;
    const eq = this.st.relics.equipped;
    const usedSlots = Object.entries(eq).filter(([s, v]) => v && s !== d.slot).length;
    if (!eq[d.slot] && usedSlots >= this.m.slots) return false;
    eq[d.slot] = id; this.recompute(); return true;
  }
  unequip(slot: Slot) { delete this.st.relics.equipped[slot]; this.recompute(); }

  squadFor(id: string) {
    const d = EXP[id]; let need = d.cap; const squad: Record<string, number> = {}; let power = 0;
    const avail = UNITS.map(u => ({ u, free: this.st.units[u.id].n - awayCount(this.st, u.id) - (u.id === 'thrall' ? 1 : 0) }))
      .filter(a => a.free > 0).sort((a, b) => unitCap(this.m, a.u) - unitCap(this.m, b.u) || b.free - a.free);
    for (const a of avail) {
      const c = unitCap(this.m, a.u);
      while (need > 0 && a.free > 0 && c <= need + 1) {
        squad[a.u.id] = (squad[a.u.id] ?? 0) + 1; a.free--; need -= c; power += unitStats(this.st, this.m, a.u).dps;
      }
    }
    return { squad, ok: need <= 0, power };
  }
  sendExpedition(id: string) {
    const d = EXP[id];
    if (!isOpen(this.st, 'expeditions') || this.st.maxGw < d.gw || this.st.exps.length >= this.m.expSlots || this.st.exps.some(e => e.id === id)) return false;
    const q = this.squadFor(id); if (!q.ok) return false;
    const t = d.time / this.m.expSpeed;
    this.st.exps.push({ id, start: this.st.clock, end: this.st.clock + t, squad: q.squad, power: q.power });
    this.recompute(); return true;
  }
  expRewards(id: string) {
    const d = EXP[id]; const g = Math.max(this.st.maxGw, 1); const k = this.m.expReward; const out: Partial<Record<Res, number>> = {};
    const rw = rewardMult(g);
    for (const [r, v] of Object.entries(d.reward)) {
      if (r === 'relic') continue;
      const base = r === 'gold' || r === 'souls' ? 500 * rw : r === 'corpses' ? 25 * (1 + g / 8) : r === 'bones' ? 60 * (1 + g / 6) : r === 'essence' ? 4 + g / 5 : 4 + g / 12;
      out[r as Res] = Math.floor(base * v! * k * (r === 'shards' ? this.m.shards : 1));
    }
    return out;
  }
  claimExpedition(i: number) {
    const e = this.st.exps[i]; if (!e || e.end > this.st.clock) return null;
    const rw = this.expRewards(e.id); for (const [r, v] of Object.entries(rw)) this.st.res[r as Res] += v!;
    let relic = ''; const ch = EXP[e.id].reward.relic ?? 0;
    if (this.rng.next() < ch) relic = grantRandomRelic(this.st, this.rng);
    this.st.exps.splice(i, 1); tally(this.st, 'exp'); this.recompute();
    return { rw, relic };
  }
  hasten(i: number) { const e = this.st.exps[i]; if (!e) return; e.end = Math.max(this.st.clock, e.end - (e.end - this.st.clock) * .5); this.notify('change'); }

  canSucceed() { return (this.st.structs.throne ?? 0) > 0 && sigilsForSuccession(this.st, this.m) > 0; }
  succession() {
    if (!this.canSucceed()) return 0;
    const gain = sigilsForSuccession(this.st, this.m);
    this.rebirth(gain, false);
    this.notify('succession', gain); this.notify('change');
    return gain;
  }
  /** a new reign. Succession keeps the sigil tree; Dominion ascension seals it too (sigils, nodes, earned) */
  private rebirth(gain: number, ascend: boolean) {
    if (this.st.challenge) this.battle.leaveChallenge();
    if (this.st.reclaim) this.battle.leaveReclaim();
    const st = this.st;
    const keepResearch: Record<string, boolean> = {};
    for (const r of RESEARCH) if (r.permanent && st.research.done[r.id]) keepResearch[r.id] = true;
    const hoard = ascend ? 0 : st.prestige.nodes.hoard ?? 0;
    const fresh = newGame(st.created, {
      prestige: { count: st.prestige.count + 1, nodes: ascend ? {} : st.prestige.nodes, earned: ascend ? 0 : st.prestige.earned + gain, best: st.prestige.best },
      relics: st.relics, codex: st.codex, stats: st.stats, ent: st.ent, gifts: st.gifts,
      realm: { held: {}, record: st.realm.record, crypts: st.realm.crypts }, relief: { ...newRelief(), free: st.relief.free, freeAt: st.relief.freeAt, bought: st.relief.bought }, tally: { ...st.tally, succession: (st.tally.succession ?? 0) + 1 }, obj: st.obj, necro: st.necro, cosmetic: st.cosmetic, // realm: the villagers retake the land; banners and eternal crypts remain
      dominion: st.dominion, eternal: st.eternal, chal: st.chal, cata: ascend ? resetCata(st.cata) : st.cata, glim: st.glim, formation: st.formation, presets: st.presets,
      settings: st.settings, tut: st.tut, unl: st.unl,
      daily: st.daily, ads: st.ads, log: st.log, clock: st.clock, lastSeen: st.lastSeen, rates: { gold: 0, souls: 0, corpses: 0, bones: 0, essence: 0, kps: 0, wps: 0 },
    });
    fresh.research.done = keepResearch;
    fresh.res.sigils = ascend ? 0 : st.res.sigils + gain; fresh.res.shards = st.res.shards; fresh.res.lore = st.res.lore + LORE.reign(gain);
    if (hoard) { const v = 200 * Math.pow(5, hoard - 1); fresh.res.gold = v; fresh.res.souls = v; fresh.res.corpses = 20 * hoard; }
    fresh.spellAuto = st.spellAuto && (!!keepResearch.rote || !!st.unl.autocast);
    this.st = fresh; this.m = computeMods(fresh);
    this.battle = new Battle(fresh, this.m, (Date.now() & 0xffffff) + 7); this.battle.syncArmy();
  }

  // ---------------------------------------------------------------- dominion (prestige II)
  /** sigils this dominion has produced so far, counting the reign in progress */
  dominionSigils() { return this.st.prestige.earned + sigilsForSuccession(this.st, this.m); }
  dominionGain() { return dominionShardsFor(this.dominionSigils()); }
  /** the gate (see DOMINION_GATE): conquer the last region in reign N or later */
  dominionGateMet() { return this.st.prestige.count + 1 >= DOMINION_GATE.reigns && !!this.st.realm.held[DOMINION_GATE.region]; }
  canAscend() { return this.dominionGateMet() && this.dominionGain() > 0; }
  ascend() {
    if (!this.canAscend()) return 0;
    const gain = this.dominionGain(), keep = Math.floor(this.dominionSigils() * .1 * (this.st.dominion.edicts.inherit ?? 0));
    const D = this.st.dominion; D.count += 1; D.shards += gain; D.earned += gain; D.doctrine = '';
    tally(this.st, 'ascend'); gainXp(this.st, XP.ascend);
    this.rebirth(0, true);
    drawGlimpses(this.st, () => this.rng.next(), true);   // a new Dominion cycle rerolls every region's Glimpse
    this.st.res.sigils = keep; this.recompute();
    this.notify('ascend', gain); this.notify('change');
    return gain;
  }
  chooseDoctrine(id: string) {
    const D = this.st.dominion; if (!DOCTRINE[id] || D.count < 1 || D.doctrine) return false;
    D.doctrine = id; D.ranks[id] = Math.max(1, D.ranks[id] ?? 0); this.recompute(); return true;
  }
  rankDoctrine(id: string) {
    const D = this.st.dominion, r = D.ranks[id] ?? 0; if (!DOCTRINE[id] || r < 1 || r >= DOCTRINE_MAX) return false;
    const c = doctrineRankCost(r); if (D.shards < c) return false;
    D.shards -= c; D.ranks[id] = r + 1; this.recompute(); return true;
  }
  buyEdict(id: string) {
    const D = this.st.dominion, d = EDICT[id], l = D.edicts[id] ?? 0; if (!d || l >= d.max) return false;
    const c = d.cost(l); if (D.shards < c) return false;
    D.shards -= c; D.edicts[id] = l + 1; this.recompute(); return true;
  }
  /** swap in a whole state (save import, dev test profiles). */
  replaceState(st: GameState) {
    this.st = st; drawGlimpses(st, () => this.rng.next()); this.m = computeMods(st);
    this.battle = new Battle(st, this.m, (Date.now() & 0xffffff) + 11); this.battle.syncArmy();
    this.notify('change');
  }
  buySigil(id: string) {
    const l = this.st.prestige.nodes[id] ?? 0; if (l >= SIGIL[id].max) return false;
    const c = sigilNodeCost(id, l); if (this.st.res.sigils < c) return false;
    this.st.res.sigils -= c; this.note({ sigils: c }, 'sigil'); this.st.prestige.nodes[id] = l + 1; this.recompute(); return true;
  }
  /** eternal crypt in a region you have ruled (unlocks after ETERNAL_AFTER successions); paid in relic shards */
  canCrypt(id: string) { return eternalUnlocked(this.st) && !!this.st.realm.record[id] && (this.st.realm.crypts[id] ?? 0) < CRYPT_MAX; }
  upgradeCrypt(id: string) {
    if (!this.canCrypt(id)) return false;
    const l = this.st.realm.crypts[id] ?? 0; const c = cryptCost(l);
    if (this.st.res.shards < c) return false;
    this.st.res.shards -= c; this.note({ shards: c }, 'eternal_crypt'); this.st.realm.crypts[id] = l + 1;
    this.recompute(); this.notify('crypt', id); return true;
  }
  cast(id: SpellId) { const ok = this.battle.cast(id); if (ok) this.notify('cast', id); return ok; }
  advance() { if (this.st.challenge) return; this.st.farming = false; this.st.wave++; this.battle.advanceTo(this.st.region, this.st.wave); this.notify('change'); }
  travel(region: number) {
    if (region > this.st.regionUnlocked || this.st.challenge) return;
    const rc = this.st.reclaim;
    if (rc) { const back = rc.back.region; this.battle.leaveReclaim(); if (region === back) { this.notify('change'); return; } }
    if (lostWaves(this.st, REGIONS[region].id) > 0) { this.startReclaim(region); return; }
    this.st.farming = region < this.st.regionUnlocked;
    this.battle.advanceTo(region, region < this.st.regionUnlocked ? WAVES_PER_REGION - 1 : 1); this.notify('change');
  }

  // ---------------------------------------------------------------- daily / ads
  today() { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; }
  rollDay() {
    const t = this.today(); const st = this.st;
    if (st.ads.day !== t) { st.ads = { day: t, used: {} }; }
    if (st.daily.day !== t) {
      const y = new Date(Date.now() - 864e5); const yd = `${y.getFullYear()}-${y.getMonth() + 1}-${y.getDate()}`;
      st.daily = { day: t, claimed: false, streak: st.daily.day === yd ? st.daily.streak + 1 : 1 };
    }
  }
  // ---------------------------------------------------------------- daily orders / weekly decrees
  /** Monday-based week index of the local calendar (the simulator replaces it, like today()) */
  week() { const d = new Date(); const n = Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 864e5); return 'w' + Math.floor((n + 3) / 7); }
  rollObjectives() {
    const st = this.st, o = st.obj, best = st.prestige.best, t = this.today(), w = this.week();
    const issue = (defs: typeof DAILY): ObjState[] => defs.map(d => ({ id: d.id, target: d.target(best), base: st.tally[d.key] ?? 0, done: false, claimed: false }));
    if (o.day !== t) { o.day = t; o.daily = issue(pickObjectives(DAILY, DAILY_COUNT, 'd' + t + st.created, best)); o.dailyBonus = false; }
    if (o.week !== w) { o.week = w; o.weekly = issue(pickObjectives(WEEKLY, WEEKLY_COUNT, w + st.created, best)); o.weeklyBonus = false; }
  }
  objProgress(s: ObjState) { const k = (DAILY.find(d => d.id === s.id) ?? WEEKLY.find(d => d.id === s.id))!.key; return Math.min(s.target, (this.st.tally[k] ?? 0) - s.base); }
  /** marks finished objectives; notifies once per objective */
  /** notifies once per new necromancer level */
  /** unlock order (core/unlocks.ts): open systems whose trigger fired; the UI announces each */
  checkUnlocks() { const n = checkUnlocks(this.st); if (!n.length) return; this.recompute(); for (const id of n) this.notify('unlock', id); }
  checkLevel() { const l = necroLevel(this.st.necro.xp).lvl; if (l > this.st.necro.seen) { this.st.res.lore += LORE.milestone * (Math.floor(l / 5) - Math.floor(this.st.necro.seen / 5)); this.st.necro.seen = l; this.notify('levelup', String(l)); } }
  learnTalent(id: string) { if (!canLearn(this.st, id)) return false; this.st.necro.talents[id] = rank(this.st, id) + 1; tally(this.st, 'talent'); this.recompute(); return true; }
  respecTalents() {
    const c = respecCost(spentIn(this.st)); if (this.st.res.shards < c) return false;
    this.st.res.shards -= c; if (c) this.note({ shards: c }, 'talent_respec'); this.st.necro.talents = {}; this.recompute(); return true;
  }
  // ---------------------------------------------------------------- challenges and dark contracts
  challengesOpen() { return isOpen(this.st, 'weekly') && this.st.prestige.best >= CHALLENGES_FROM_GW; }
  /** this week's board (rolls on Monday) */
  challengeBoard() { const c = this.st.chal, w = this.week(); if (c.week !== w) { c.week = w; c.done = {}; } return weekChallenges(w + this.st.created); }
  startChallenge(id: string, tier: number) {
    const st = this.st, d = CHALLENGE[id];
    if (!d || st.challenge || st.reclaim || !this.challengesOpen() || !this.challengeBoard().includes(id) || tier < 0 || tier > 2) return false;
    if ((st.chal.done[id] ?? 0) < tier) return false;          // win the tier below first
    st.challenge = { id, tier, wave: 1, gw: challengeGw(st.prestige.best, tier), back: { region: st.region, wave: st.wave, farming: st.farming } };
    this.battle.resetCrypt(); this.battle.advanceTo(d.region, 1); this.battle.syncArmy(); this.notify('change'); return true;
  }
  abandonChallenge() { if (!this.st.challenge) return; this.battle.leaveChallenge(); this.battle.syncArmy(); this.notify('change'); }
  canSignContract() { return isOpen(this.st, 'darkknow') && !this.st.contract && this.st.regionUnlocked === 0 && this.st.prestige.count > 0; }
  signContract(id: string) {
    if (!CONTRACT[id] || !this.canSignContract()) return false;
    this.st.contract = id; tally(this.st, 'contract'); this.recompute(); this.battle.syncArmy(); return true;
  }
  cancelContract() { if (!this.st.contract) return; this.st.contract = ''; this.recompute(); this.battle.syncArmy(); }
  checkObjectives() {
    this.rollObjectives();
    for (const s of [...(this.objOpen(false) ? this.st.obj.daily : []), ...(this.objOpen(true) ? this.st.obj.weekly : [])]) if (!s.done && this.objProgress(s) >= s.target) { s.done = true; this.notify('objdone', s.id); }
  }
  /** daily orders open after the first research, weekly decrees on day 2 (core/unlocks.ts) */
  objOpen(weekly: boolean) { return isOpen(this.st, weekly ? 'weekly' : 'orders'); }
  claimable() { const o = this.st.obj; return [...(this.objOpen(false) ? o.daily : []), ...(this.objOpen(true) ? o.weekly : [])].filter(s => s.done && !s.claimed).length + (this.objOpen(false) && this.bonusReady(false) ? 1 : 0) + (this.objOpen(true) && this.bonusReady(true) ? 1 : 0); }
  bonusReady(weekly: boolean) { const o = this.st.obj, l = weekly ? o.weekly : o.daily; return l.length > 0 && l.every(s => s.claimed) && !(weekly ? o.weeklyBonus : o.dailyBonus); }
  claimObjective(id: string) {
    const o = this.st.obj; const weekly = o.weekly.some(s => s.id === id);
    const s = (weekly ? o.weekly : o.daily).find(x => x.id === id); if (!s || !s.done || s.claimed) return null;
    s.claimed = true; const r = objReward(weekly, this.st.prestige.best); gainXp(this.st, weekly ? XP.weekly : XP.daily); this.grant(r); return r;
  }
  claimBonus(weekly: boolean) {
    if (!this.bonusReady(weekly)) return null;
    if (weekly) { this.st.obj.weeklyBonus = true; this.st.cata.writs += WRITS.weeklyBonus; } else this.st.obj.dailyBonus = true;
    const total: Partial<Record<Res, number>> = {};
    for (let i = 0; i < (weekly ? 3 : 1); i++) for (const [k, v] of Object.entries(this.chestReward())) total[k as Res] = (total[k as Res] ?? 0) + v!;
    this.grant(total); return total;
  }
  adLeft(p: AdPlacement) { this.rollDay(); return AD_LIMITS[p] - (this.st.ads.used[p] ?? 0); }
  useAd(p: AdPlacement) { this.st.ads.used[p] = (this.st.ads.used[p] ?? 0) + 1; }
  chestReward() { const g = Math.max(1, this.st.maxGw), k = live.config.chest_mult ?? 1; return { shards: Math.round((3 + g / 10) * this.m.shards * k), essence: Math.round((2 + g / 8) * k), corpses: Math.round((10 + g) * k) } as Partial<Record<Res, number>>; }
  grant(r: Partial<Record<Res, number>>) { for (const [k, v] of Object.entries(r)) this.st.res[k as Res] += v!; this.notify('change'); }
  surge() { this.st.surgeUntil = Math.max(this.st.clock, this.st.surgeUntil) + (live.config.surge_minutes ?? 30) * 60; this.recompute(); }
  /** refund: the item goes, resources already spent stay spent */
  revokeEntitlement(id: string) {
    const st = this.st; if (!st.ent[id]) return; delete st.ent[id];
    if (st.cosmetic.crypt === id) st.cosmetic.crypt = 'default';
    if (st.cosmetic.vfx === id) st.cosmetic.vfx = 'jade';
    this.recompute();
  }
  /** gift code reward; false when the string isn't one this version understands (nothing is granted then) */
  grantGift(code: string, reward: string) {
    const r = parseGift(reward); if (!r) return false;
    const st = this.st;
    if (r.kind === 'ent') { if (!st.ent[r.id]) { st.ent[r.id] = true; this.recompute(); } }
    else if (r.kind === 'res') st.res[r.res] += r.n;
    else if (r.kind === 'chest') { for (let i = 0; i < r.n; i++) this.grant(this.chestReward()); }
    else this.st.surgeUntil = Math.max(this.st.clock, this.st.surgeUntil) + r.minutes * 60, this.recompute();
    st.gifts[code] = reward; this.notify('change'); return true;
  }
  /** returns true when the item was newly granted */
  grantEntitlement(id: string) {
    const st = this.st; if (st.ent[id]) return false; st.ent[id] = true;
    if (id === 'coffin') { st.relics.owned.bloodvial = Math.max(1, st.relics.owned.bloodvial ?? 0); st.res.shards += 30; st.res.essence += 60; st.res.corpses += 400; }
    this.recompute(); return true;
  }
}

export function costText(c: Cost) { return Object.entries(c).filter(([, v]) => v).map(([k, v]) => `${k}:${v}`).join(' '); }
export { EXPEDITIONS };
