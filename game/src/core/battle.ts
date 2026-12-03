// Deterministic auto-battle simulation. Pure logic: no DOM, no rendering. Runs headless for offline/dev time skips.
import { GameState } from './state';
import { rowOf, ROW_X, ROW_STEP, type Row } from './formation';
import { UNIT, UNITS, ENEMY, EnemyDef, REGIONS, SpellId, SPELLS, WAVES_PER_REGION, UnitDef } from './content';
import { Mods, gwOf, enemyHpMult, enemyDmgMult, rewardMult, unitStats, awayCount, lvlMult, activeRule } from './mods';
import { Rng } from './rng';
import { traitMult, type Hitter } from '../content/traits';
const SPELL_HITTER: Hitter = { role: 'spell', range: 999, magic: true, splash: 1, pierce: 0, shred: 0, slowHit: 0, kind: 'spirit' };
import { GATES } from '../content/gates';
import { formDef } from '../content/forms';
import { cataSpell, formOf, rollForm } from './catacombs';
import { gainXp } from './necro';
import { XP } from '../content/talents';
import { CHALLENGE, CONTRACT, challengeReward, MutId } from '../content/challenges';
/** bounty per re-cleared wave, in units of the wave reward (gold and souls each) */
export const RECLAIM_BOUNTY = 25;
/** blood vial drop chance per kill (CONCEPT §06): beasts, and foes with armor .25 or more */
export const VIAL_BEAST = .06, VIAL_ARMOR = .05;
/** seconds a fallen foe stays on the field: long enough for its death row to play out (bosses fall slower) */
/** elite wave leader (UNLOCK_PLAN v3): multipliers on the pool enemy; Balance tunes */
export const ELITE = GATES.elite;
const ELITE_MARK = 'elite:';
export const FOE_GONE = { foe: 1.1, boss: 1.8 };
/** objective counters (content/objectives.ts) */
export const tally = (st: GameState, k: string, n = 1) => { st.tally[k] = (st.tally[k] ?? 0) + n; };

// the necromancer stands on the summoning circle in front of the crypt (crypt face at x≈86)
export const F = { CRYPT_X: 84, NECRO_X: 96, HOLD_X: 182, ADV_X: 270, SPAWN_X: 500, MARCH_X: 312, Y0: 366, Y1: 460, CIRCLE_X: 96, CIRCLE_Y: 418, DOOR_X: 60, DOOR_Y: 412 };   // necromancer mid-lane before the crypt door (owner 2026-12-03)

export interface Ent {
  id: number; side: 0 | 1; key: string; sprite: string;
  x: number; y: number; px: number; py: number; homeX: number; homeY: number;
  hp: number; maxHp: number; dmg: number; period: number; range: number; speed: number;
  armor: number; evade: number; magic: boolean; holy: number; t: number; target: number;
  state: 'walk' | 'atk' | 'idle' | 'dead'; animT: number; atkT: number; flash: number;
  poison: number; poisonT: number; slow: number; life: number; boss: boolean; float: boolean; elite?: boolean;
  /** counters (MGDD §12): armour shred per hit, slow on hit; a chilled foe stays slowed for chill seconds */
  shred?: number; slowHit?: number; chill?: number; chillAmt?: number;
  role: string; row?: Row; kind: string; temp: boolean; taunt: boolean; splash: number; pierce: number; lifesteal: number;
  heal: number; aura: number; explode: number; lob: number; rangedResist: number; gold: number; souls: number; corpse: number; deadT: number; enraged: boolean;
  rise?: number; riseMax?: number; // seconds left climbing out of the grave (units only)
  healing?: boolean;               // the last action was a heal (casters play their heal row)
  form?: number;                   // units: 0 = A, 1 = B, 2 = C (the Catacombs, MGDD §07b)
}
/** arc: peak height of a lobbed shot over its straight path, d0: its launch distance */
export interface Proj { arc?: number; d0?: number; x: number; y: number; tid: number; side: 0 | 1; dmg: number; kind: string; spd: number; magic: boolean; holy: number; splash: number; src: number; life: number }
export interface Corpse { x: number; y: number; t: number; sprite: string; flip: boolean }
export interface Ev { t: string; x?: number; y?: number; v?: number; s?: string; crit?: boolean; side?: number; id?: number; r?: number; big?: boolean }
export interface Zone { kind: 'plague' | 'wall'; x: number; y: number; r: number; t: number; dps: number; hp: number; maxHp: number }

export class Battle {
  units: Ent[] = []; foes: Ent[] = []; projs: Proj[] = []; corpses: Corpse[] = []; zones: Zone[] = [];
  events: Ev[] = []; respawn: { key: string; t: number }[] = [];
  cd: Record<SpellId, number> = { raise: 2, burst: 4, wall: 6, plague: 6, drain: 6 };
  queue: string[] = []; spawnT = 0; waveT = 0; waveGw = 0; bossWave = false; bossId = ''; eliteId = ''; bossT = 0; clearT = 0; waveActive = false; gapMult = 1;
  crypt = { hp: 1, max: 1 }; necroT = 0; necroCast = 0; necroFire = 0; necroTid = -1; nid = 1; time = 0; burstT = 0;
  acc = { gold: 0, souls: 0, corpses: 0, bones: 0, essence: 0, kills: 0, waves: 0, t: 0 };
  rng: Rng; headless = false; engaged = new Map<number, number>();

  constructor(public st: GameState, public m: Mods, seed = 1) { this.rng = new Rng(seed); this.resetCrypt(); this.startWave(); }

  get region() { return REGIONS[this.st.region]; }
  /** active challenge mutator? */
  mut(id: MutId) { const c = this.st.challenge; return !!c && CHALLENGE[c.id].muts.includes(id); }
  get pact() { return CONTRACT[this.st.contract]; }
  resetCrypt() { this.crypt.max = 400 * this.m.cryptHp; this.crypt.hp = this.crypt.max; }
  emit(e: Ev) { if (!this.headless) this.events.push(e); }

  // ----------------------------------------------------------------- army management
  desired(id: string) { if (UNIT[id]?.family === 'spirit' && (this.mut('nospirit') || this.pact?.noSpirit)) return 0; return Math.max(0, (this.st.units[id]?.n ?? 0) - awayCount(this.st, id)); }
  syncArmy() {
    for (const u of UNITS) {
      const want = this.desired(u.id);
      const have = this.units.filter(e => e.key === u.id && !e.temp).length + this.respawn.filter(r => r.key === u.id).length;
      for (let i = have; i < want; i++) this.respawn.push({ key: u.id, t: this.units.length < 4 ? 0 : .4 + i * .15 });
      if (have > want) {
        let extra = have - want;
        this.respawn = this.respawn.filter(r => { if (extra > 0 && r.key === u.id) { extra--; return false; } return true; });
        for (const e of this.units) if (extra > 0 && e.key === u.id && !e.temp) { e.state = 'dead'; e.hp = 0; extra--; }
        this.units = this.units.filter(e => e.state !== 'dead');
      }
    }
  }
  /** a player unit's definition in the form this entity was raised in */
  ud(e: Ent): UnitDef | undefined { const u = UNIT[e.key]; return u && e.form ? formDef(u, e.form) : u; }
  /** the form a newly raised unit takes (dual forms roll their split) */
  formFor(id: string) { return this.st.cata.dual[id] !== undefined ? rollForm(this.st, id, this.rng.next()) : formOf(this.st, id); }
  /** a form pick changed: the unit's living bodies take the new form */
  /** home spot for the n-th unit standing in a row */
  homeFor(row: Row, n: number, taunt?: boolean): [number, number] {
    const slot = n % 6, rank = Math.floor(n / 6);
    return [ROW_X[row] + (row === 'front' && taunt ? 8 : 0) - rank * ROW_STEP[row] - (slot % 2) * 5 + this.rng.next() * 4,
      F.Y0 + 8 + slot * (F.Y1 - F.Y0 - 16) / 5 + (rank % 2) * 7 + this.rng.next() * 3];
  }
  /** after a formation change: every unit takes its row's spot again (they walk there) */
  rehome() {
    const n: Record<string, number> = {};
    for (const e of this.units) { if (e.temp || e.state === 'dead') continue;
      e.row = rowOf(this.st, e.key, e.role); const i = n[e.row] = (n[e.row] ?? -1) + 1; [e.homeX, e.homeY] = this.homeFor(e.row, i, e.taunt); }
  }
  reform(id: string) { for (const e of this.units) if (e.key === id && !e.temp) e.form = this.formFor(id); this.refreshStats(); }
  refreshStats() {
    for (const e of this.units) {
      const u = this.ud(e); if (!u) continue;
      const s = unitStats(this.st, this.m, u);
      const f = e.hp / e.maxHp; e.maxHp = s.hp; e.hp = s.hp * f; e.dmg = s.dmg; e.period = s.period;
      e.evade = (u.evade ?? 0) + this.m.evade[u.family];
      e.speed = u.speed; e.range = u.range; e.armor = u.armor ?? 0; e.magic = !!u.magic; e.taunt = !!u.taunt; e.splash = u.splash ?? 0; e.pierce = u.pierce ?? 0;
      e.shred = u.shred ?? 0; e.slowHit = u.slowHit ?? 0; e.heal = u.heal ?? 0; e.aura = u.aura ?? 0;
      e.lifesteal = (u.lifesteal ?? 0) + (u.family === 'flesh' ? this.m.fleshSteal : 0); this.applyRule(e);
    }
    const f = this.crypt.hp / this.crypt.max; this.crypt.max = 400 * this.m.cryptHp; this.crypt.hp = this.crypt.max * f;
  }
  spawnUnit(u0: UnitDef, temp = false, x?: number, y?: number) {
    const form = u0.id in this.st.units ? this.formFor(u0.id) : 0; const u = form ? formDef(u0, form) : u0;
    const s = unitStats(this.st, this.m, u);
    const idx = this.units.length;
    const role = u.role;
    // formation rows (core/formation.ts): files of 6 across the lanes, ranks stepping back toward the crypt
    const row = rowOf(this.st, u0.id, role);
    const same = this.units.filter(o => o.row === row && !o.temp).length;
    const [hx, hy] = this.homeFor(row, same, u.taunt);
    void idx;
    const e: Ent = {
      id: this.nid++, side: 0, key: u.id, sprite: u.sprite, x: x ?? (temp ? hx : F.DOOR_X + this.rng.next() * 6), y: y ?? (temp ? hy : F.DOOR_Y + this.rng.next() * 6 - 3), px: 0, py: 0, homeX: hx, homeY: hy, row,   // the raised walk out of the crypt door
      hp: s.hp, maxHp: s.hp, dmg: s.dmg, period: s.period, range: u.range, speed: u.speed, armor: u.armor ?? 0, evade: (u.evade ?? 0) + this.m.evade[u.family],
      magic: !!u.magic, holy: 0, t: this.rng.next() * s.period, target: -1, state: 'walk', animT: 0, atkT: 0, flash: 0, poison: 0, poisonT: 0, slow: 0,
      life: temp ? 25 : 1e9, boss: false, float: !!u.float, role, kind: u.family, temp, taunt: !!u.taunt, splash: u.splash ?? 0, pierce: u.pierce ?? 0,
      shred: u.shred ?? 0, slowHit: u.slowHit ?? 0, lifesteal: (u.lifesteal ?? 0) + (u.family === 'flesh' ? this.m.fleshSteal : 0), heal: u.heal ?? 0, aura: u.aura ?? 0, explode: 0, lob: 0, rangedResist: 0,
      gold: 0, souls: 0, corpse: 0, deadT: 0, enraged: false, form,
    };
    e.px = e.x; e.py = e.y; this.applyRule(e);
    // every undead claws its way out of the ground (spirits fade in) before it can act
    e.rise = e.riseMax = u.float ? .6 : .9; e.state = 'idle';
    this.units.push(e);
    this.emit({ t: 'summon', x: e.x, y: e.y, s: u.id, big: !!u.float });
    return e;
  }

  /** the region's rule (from the third reign): applied when an entity spawns, and to the legion on region change */
  applyRule(e: Ent) {
    if (e.side === 0 && this.mut('glass')) { e.maxHp *= .6; e.hp *= .6; e.dmg *= 1.4; }
    const r = activeRule(this.st); if (!r) return;
    if (r.speed) e.speed *= r.speed;
    if (r.range && e.role === 'ranged') e.range = Math.max(40, e.range * r.range);
    if (e.side === 0) {
      if (r.legionHp) { e.maxHp *= r.legionHp; e.hp *= r.legionHp; }
      if (r.legionDmg) e.dmg *= r.legionDmg;
      if (r.meleeDmg && e.role === 'melee') e.dmg *= r.meleeDmg;
    } else if (r.foeHeal && e.heal) e.heal *= r.foeHeal;
  }
  /** first time this reign the region's last boss falls: the land is yours */
  conquer(i: number) {
    const st = this.st, r = REGIONS[i]; if (!r || st.realm.held[r.id]) return;
    st.realm.held[r.id] = true; st.realm.record[r.id] = st.prestige.count + 1; tally(st, 'conquer'); gainXp(st, XP.conquer);
    this.conquered = true;
    this.emit({ t: 'conquer', v: i });
  }
  /** set when a conquest changed the tithe; the game recomputes mods */
  conquered = false;

  // ----------------------------------------------------------------- waves
  startWave() {
    const st = this.st, reg = this.region, ch = st.challenge, cd = ch ? CHALLENGE[ch.id] : null;
    const w = ch ? Math.min(30, 6 + ch.wave * 2) : st.wave;
    this.waveGw = ch ? ch.gw + ch.wave - 1 : gwOf(st.region, w);
    const inRegion = ((w - 1) % WAVES_PER_REGION) + 1;
    const champ = !!cd && (ch!.wave === cd.waves || (this.mut('champions') && ch!.wave % 3 === 0));
    const at = reg.bossAt, bossKey = at ? at[w] : w === 15 ? reg.midBoss : w === 30 ? reg.boss : '';
    this.bossWave = cd ? champ : !!bossKey;
    this.eliteId = !cd && w <= WAVES_PER_REGION ? reg.eliteAt?.[w] ?? '' : '';
    let avail = reg.pool.filter((_, i) => inRegion >= i * 4 + 1 || w > 30);
    if (this.mut('zeal') || this.pact?.holyMore) avail = [...avail, ...avail.filter(id => ENEMY[id].kind === 'holy'), ...avail.filter(id => ENEMY[id].kind === 'holy')];
    let n = Math.min(22, 5 + Math.floor(inRegion * .4) + st.region * 2 + (w > 30 ? Math.floor((w - 30) / 5) : 0));
    const teach = !ch && w <= WAVES_PER_REGION && st.prestige.count === 0; // the first-session teaching pace: reign 1 only (Balance)
    if (teach) n = Math.round(n * (reg.waveSize ?? 1)); // Frostgrave's longer waves
    if (this.mut('swarm')) n *= 2;
    this.gapMult = teach ? reg.spawnGap ?? 1 : 1; // slower spawns stretch the wave
    const q: string[] = [];
    if (this.bossWave) {
      this.bossId = cd ? (ch!.wave === cd.waves ? reg.boss : reg.midBoss) : bossKey!;
      n = Math.ceil(n * .5);
    } else this.bossId = '';
    for (let i = 0; i < n; i++) {
      // heavier types appear more often later in the region
      const k = Math.min(avail.length - 1, Math.floor(Math.pow(this.rng.next(), 1.4 - Math.min(.8, inRegion / 40)) * avail.length));
      q.push(avail[k]);
    }
    if (this.bossId) q.splice(Math.min(2, q.length), 0, this.bossId);
    if (this.eliteId) q.splice(Math.min(2, q.length), 0, ELITE_MARK + this.eliteId);
    this.queue = q; this.waveT = 0; this.spawnT = 1; this.bossT = 75; this.waveActive = true;
    this.emit({ t: 'wave', v: ch ? ch.wave : w, big: this.bossWave, s: this.bossId });
  }
  spawnFoe(qid: string) {
    const elite = qid.startsWith(ELITE_MARK), id = elite ? qid.slice(ELITE_MARK.length) : qid;
    const d = ENEMY[id]; const gw = this.waveGw;
    const hpM = enemyHpMult(gw) * (d.boss ? 1 : 1); const dmM = enemyDmgMult(gw);
    const rw = rewardMult(gw);
    const y = d.boss ? (F.Y0 + F.Y1) / 2 + 10 : F.Y0 + 4 + this.rng.next() * (F.Y1 - F.Y0 - 4);
    const e: Ent = {
      id: this.nid++, side: 1, key: id, sprite: d.sprite, x: F.SPAWN_X + this.rng.next() * 30, y, px: 0, py: 0, homeX: 0, homeY: y,
      hp: d.hp * hpM, maxHp: d.hp * hpM, dmg: d.dmg * dmM, period: d.period, range: d.range, speed: d.speed, armor: d.armor ?? 0, evade: 0,
      magic: d.kind === 'holy', holy: d.holy ?? 0, t: this.rng.next() * d.period, target: -1, state: 'walk', animT: this.rng.next(), atkT: 0, flash: 0,
      poison: 0, poisonT: 0, slow: 0, life: 1e9, boss: !!d.boss, float: false, role: d.range > 40 ? 'ranged' : 'melee', kind: d.kind, temp: false, taunt: false,
      splash: d.boss ? .6 : 0, pierce: 0, lifesteal: 0, heal: d.heal ?? 0, aura: d.aura ?? 0, explode: d.explode ?? 0, lob: d.lob ?? 0, rangedResist: d.rangedResist ?? 0,
      gold: d.gold * rw, souls: d.souls * rw, corpse: d.corpse, deadT: 0, enraged: false,
    };
    if (elite) { e.boss = true; e.elite = true; e.y = (F.Y0 + F.Y1) / 2 + 10; e.hp *= ELITE.hp; e.maxHp *= ELITE.hp; e.dmg *= ELITE.dmg; e.gold *= ELITE.loot; e.souls *= ELITE.loot; e.splash = .4; }
    e.px = e.x; e.py = e.y; this.applyRule(e);
    if (this.mut('frenzy')) { e.speed *= 1.3; e.dmg *= 1.2; }
    if (this.mut('ironclad')) e.armor = Math.min(.8, e.armor + .25);
    if (this.mut('swarm') && !e.boss) { e.hp *= .5; e.maxHp *= .5; }
    if (this.mut('zeal') && e.heal) e.heal *= 2;
    if (this.pact?.foeHp) { e.hp *= this.pact.foeHp; e.maxHp *= this.pact.foeHp; }
    this.foes.push(e);
    if (e.boss) this.emit({ t: 'boss', s: id, x: e.x, y: e.y });
  }

  // ----------------------------------------------------------------- combat helpers
  findEnt(id: number) { return this.units.find(e => e.id === id) ?? this.foes.find(e => e.id === id); }
  dist(a: Ent, b: { x: number; y: number }) { const dx = a.x - b.x, dy = (a.y - b.y) * 1.6; return Math.sqrt(dx * dx + dy * dy); }
  damage(src: Ent | null, tgt: Ent, dmg: number, o: { magic?: boolean; holy?: number; ranged?: boolean; spell?: boolean } = {}) {
    if (tgt.state === 'dead') return 0;
    let d = dmg; let crit = false;
    if (tgt.side === 0) {
      if (!o.magic && tgt.evade > 0 && this.rng.next() < tgt.evade) { this.emit({ t: 'miss', x: tgt.x, y: tgt.y - 30 }); return 0; }
      if (o.holy) d *= 1 + o.holy * (tgt.kind === 'spirit' ? 1.5 : 1) * (1 - this.m.holyRes);
      if (!o.magic) d *= 1 - tgt.armor;
    } else {
      if (!o.magic && !o.spell) d *= 1 - tgt.armor;
      if (o.ranged && tgt.rangedResist) d *= 1 - tgt.rangedResist;
      const tr = ENEMY[tgt.key]?.trait;
      if (tr) d *= traitMult(tr, src ? { role: src.role, range: src.range, magic: src.magic, splash: src.splash, pierce: src.pierce, shred: src.shred ?? 0, slowHit: src.slowHit ?? 0, kind: src.kind } : SPELL_HITTER, !!o.spell);
      if (src?.shred) tgt.armor = Math.max(0, tgt.armor - src.shred);
      if (src?.slowHit) { tgt.chill = 2; tgt.chillAmt = Math.max(tgt.chillAmt ?? 0, src.slowHit); }
      if (o.spell && tgt.kind === 'holy' && this.mut('zeal')) d *= .6;
      if (tgt.kind === 'beast') d *= 1 + this.m.vsBeast;
      if (tgt.boss) d *= 1 + this.m.vsBoss;
      if (src && src.side === 0 && this.rng.next() < .08) { d *= 2.2; crit = true; }
    }
    tgt.hp -= d; tgt.flash = .12;
    if (src && src.lifesteal > 0) src.hp = Math.min(src.maxHp, src.hp + d * src.lifesteal);
    this.emit({ t: 'hit', x: tgt.x, y: tgt.y - 24, v: d, crit, side: tgt.side, id: tgt.id });
    if (tgt.hp <= 0) this.kill(tgt, src);
    return d;
  }
  kill(e: Ent, src: Ent | null) {
    e.state = 'dead'; e.hp = 0; e.deadT = 0;
    if (e.side === 0) {
      this.st.stats.deaths++;
      if (!e.temp) this.respawn.push({ key: e.key, t: this.m.respawn });
      this.emit({ t: 'udeath', x: e.x, y: e.y, s: e.sprite });
      return;
    }
    // loot
    const st = this.st, m = this.m;
    const soulMul = m.souls * (this.burstT > 0 ? 1.5 : 1);
    const gold = e.gold * m.gold, souls = e.souls * soulMul;
    let soulsKept = souls;
    if (st.refine && (st.structs.well ?? 0) > 0) {
      const div = souls * .3; soulsKept -= div;
      const ess = div / (60 * rewardMult(this.waveGw)) * m.refine;
      st.res.essence += ess; this.acc.essence += ess;
    }
    st.res.gold += gold; st.res.souls += soulsKept; this.acc.gold += gold; this.acc.souls += soulsKept; this.acc.kills++;
    st.stats.kills++; st.codex.kills[e.key] = (st.codex.kills[e.key] ?? 0) + 1;
    tally(st, 'kill'); if (e.kind === 'holy') tally(st, 'kill_holy'); else if (e.kind === 'beast') tally(st, 'kill_beast');
    this.emit({ t: 'fdeath', x: e.x, y: e.y, s: e.sprite, v: soulsKept, big: e.boss });
    const chance = e.corpse * m.corpseChance * (e.kind === 'beast' && m.vsBeast > 0 ? 9 : 1);
    if (this.rng.next() < chance && !this.mut('famine')) this.corpses.push({ x: e.x, y: e.y, t: 0, sprite: e.sprite, flip: true });
    // blood vials: from beasts and armored foes (bosses always, see bossKilled)
    const vc = e.kind === 'beast' ? VIAL_BEAST : e.armor >= .25 ? VIAL_ARMOR : 0;
    if (vc && !e.boss && st.unl.blood && this.rng.next() < vc) { st.res.vials += 1; this.emit({ t: 'vial', x: e.x, y: e.y }); }
    if (e.elite) this.eliteKilled(e); else if (e.boss) this.bossKilled(e);
  }
  /** an elite wave's leader: no boss codex entry; the first one carries the first relic */
  eliteKilled(e: Ent) {
    const st = this.st; tally(st, 'elite'); gainXp(st, XP.boss(this.waveGw) / 2);
    const relic = Object.keys(st.relics.owned).length ? '' : grantRandomRelic(st, this.rng);
    this.emit({ t: 'bosskill', s: e.key, v: 0, r: 0, id: relic ? 1 : 0, big: !!relic });
  }
  bossKilled(e: Ent) {
    const st = this.st; const d = ENEMY[e.key];
    const first = !st.codex.bosses[e.key];
    st.codex.bosses[e.key] = (st.codex.bosses[e.key] ?? 0) + 1; tally(st, 'boss'); gainXp(st, XP.boss(this.waveGw));
    const ess = 3 + st.region * 5 + (first ? 5 : 0);
    const shards = Math.round((2 + st.region * 2) * this.m.shards);
    st.res.essence += ess; st.res.shards += shards; this.acc.essence += ess;
    if (st.unl.blood) st.res.vials += 2 + st.region * 2;
    let relic = '';
    const sig = Object.values(RELIC_SOURCES).find(r => r.source === e.key);
    if (sig && !st.relics.owned[sig.id]) { st.relics.owned[sig.id] = 1; relic = sig.id; }
    else if (this.rng.next() < .25) relic = grantRandomRelic(st, this.rng);
    this.emit({ t: 'bosskill', s: e.key, v: ess, r: shards, id: relic ? 1 : 0, big: first });
    if (relic) this.emit({ t: 'relic', s: relic });
    void d;
  }

  // ----------------------------------------------------------------- spells
  /** the necromancer knows this spell: its wave is reached, or its catacomb spell crypt is open */
  spellKnown(id: SpellId) { const sp = SPELLS.find(s => s.id === id)!; return sp.crypt ? cataSpell(this.st, id) : this.st.maxGw >= sp.unlockGw; }
  castable(id: SpellId) {
    if (!this.spellKnown(id)) return false;
    if (this.mut('silence') || this.pact?.noSpells) return false;
    if (this.cd[id] > 0) return false;
    if (id === 'raise' && this.st.res.corpses < 1) return false;
    return true;
  }
  densest(r: number) {
    let best: Ent | null = null, bn = -1;
    for (const a of this.foes) {
      if (a.state === 'dead' || a.x > F.MARCH_X) continue;
      let n = a.boss ? 3 : 0;
      for (const b of this.foes) if (b.state !== 'dead' && this.dist(a, b) < r) n++;
      if (n > bn) { bn = n; best = a; }
    }
    return { e: best, n: bn };
  }
  cast(id: SpellId) {
    if (!this.castable(id)) return false;
    const sp = SPELLS.find(s => s.id === id)!; const m = this.m; const st = this.st;
    const power = this.necroPower() * m.spell;
    if (id === 'raise') {
      const n = Math.min(Math.floor(st.res.corpses), 3 + m.raiseExtra);
      st.res.corpses -= n;
      for (let i = 0; i < n; i++) {
        const e = this.spawnUnit(UNIT.thrall, true, F.HOLD_X - 30 + this.rng.next() * 40, F.Y0 + 10 + this.rng.next() * (F.Y1 - F.Y0 - 20));
        e.homeX = F.HOLD_X + 10 + this.rng.next() * 20;
      }
      st.stats.raised += n;
      this.emit({ t: 'spell', s: id, x: F.HOLD_X, y: (F.Y0 + F.Y1) / 2, v: n });
    } else if (id === 'burst') {
      const { e } = this.densest(40);
      if (!e) return false;
      const r = 38 * m.burstR;
      this.burstT = .4;
      this.emit({ t: 'spell', s: id, x: e.x, y: e.y, r });
      for (const f of [...this.foes]) if (f.state !== 'dead' && this.dist(f, e) < r) this.damage(null, f, power * 7 * m.burst, { magic: true, spell: true });
    } else if (id === 'wall') {
      const front = Math.max(F.HOLD_X + 24, ...this.units.filter(u => u.role === 'melee').map(u => u.x + 16));
      const x = Math.min(F.ADV_X, front);
      this.zones.push({ kind: 'wall', x, y: (F.Y0 + F.Y1) / 2, r: 0, t: m.wallDur, dps: 0, hp: this.crypt.max * .5 * m.wallHp, maxHp: this.crypt.max * .5 * m.wallHp });
      this.emit({ t: 'spell', s: id, x, y: (F.Y0 + F.Y1) / 2 });
    } else if (id === 'drain') {
      const { e } = this.densest(40);
      if (!e) return false;
      let drunk = 0;
      for (const f of [...this.foes]) if (f.state !== 'dead' && this.dist(f, e) < 40) { const h0 = f.hp; this.damage(null, f, power * 4, { magic: true, spell: true }); drunk += Math.max(0, h0 - Math.max(0, f.hp)); }
      const live = this.units.filter(u => u.state !== 'dead'); for (const u of live) u.hp = Math.min(u.maxHp, u.hp + drunk * .6 / live.length);
      this.emit({ t: 'spell', s: id, x: e.x, y: e.y, r: 40 });
    } else if (id === 'plague') {
      const { e } = this.densest(44);
      if (!e) return false;
      this.zones.push({ kind: 'plague', x: e.x, y: e.y, r: 44, t: 7, dps: power * 1.4 * m.poison, hp: 0, maxHp: 0 });
      this.emit({ t: 'spell', s: id, x: e.x, y: e.y, r: 44 });
    }
    this.cd[id] = sp.cd; st.stats.spells++; tally(st, 'spell');
    return true;
  }
  necroPower() {
    let lv = 0, n = 0;
    for (const u of UNITS) { const s = this.st.units[u.id]; if (s.n > 0) { lv += s.lvl * s.n; n += s.n; } }
    const avg = n ? lv / n : 1;
    return 7 * lvlMult(avg) * this.m.dmgAll * this.m.necro;
  }
  autoCast() {
    const live = this.foes.filter(f => f.state !== 'dead' && f.x < F.MARCH_X);
    if (!live.length) return;
    const boss = live.some(f => f.boss);
    if (this.castable('raise') && (live.length >= 3 || boss)) this.cast('raise');
    if (this.castable('burst') && (this.densest(40).n >= 3 || boss)) this.cast('burst');
    if (this.castable('wall') && (live.some(f => f.x < F.HOLD_X + 20) || boss)) this.cast('wall');
    if (this.castable('plague') && (this.densest(44).n >= 4 || boss)) this.cast('plague');
    if (this.castable('drain') && (this.densest(40).n >= 3 || boss) && this.units.some(u => u.state !== 'dead' && u.hp < u.maxHp * .7)) this.cast('drain');
  }

  // ----------------------------------------------------------------- main step
  step(dt: number) {
    const st = this.st; this.time += dt; this.acc.t += dt;
    for (const k of Object.keys(this.cd) as SpellId[]) this.cd[k] = Math.max(0, this.cd[k] - dt);
    this.burstT = Math.max(0, this.burstT - dt);
    // respawns
    for (const r of this.respawn) r.t -= dt;
    const ready = this.respawn.filter(r => r.t <= 0); this.respawn = this.respawn.filter(r => r.t > 0);
    for (const r of ready) this.spawnUnit(UNIT[r.key]);
    // spawn queue
    if (this.waveActive && this.queue.length) {
      this.spawnT -= dt;
      if (this.spawnT <= 0) { this.spawnFoe(this.queue.shift()!); this.spawnT = (.7 + this.rng.next() * .8) * this.gapMult; }
    }
    if (st.spellAuto && this.m.autoCast) this.autoCast();
    const all = [this.units, this.foes];
    // auras
    let foeAura = 0; for (const f of this.foes) if (f.state !== 'dead' && f.aura) foeAura += f.aura;
    let unitAura = 0; for (const u of this.units) if (u.state !== 'dead' && u.aura) unitAura += u.aura;
    this.engaged.clear();
    for (const u of this.units) if (u.target >= 0 && u.role === 'melee' && u.state !== 'dead') this.engaged.set(u.target, (this.engaged.get(u.target) ?? 0) + 1);
    for (const side of all) for (const e of side) {
      e.px = e.x; e.py = e.y; e.animT += dt; e.flash = Math.max(0, e.flash - dt);
      if (e.state === 'dead') { e.deadT += dt; continue; }
      if (e.poisonT > 0) { e.poisonT -= dt; this.dotDamage(e, e.poison * dt); if ((e.state as string) === 'dead') continue; }
      if (e.temp) { e.life -= dt; if (e.life <= 0) { e.state = 'dead'; e.deadT = 0; this.emit({ t: 'crumble', x: e.x, y: e.y }); continue; } }
      if (e.side === 0) this.stepUnit(e, dt, unitAura); else this.stepFoe(e, dt, foeAura);
    }
    // separation (cheap): nudge overlapping same-side bodies vertically
    for (const side of all) for (let i = 0; i < side.length; i++) {
      const a = side[i]; if (a.state === 'dead') continue;
      for (let j = i + 1; j < side.length; j++) {
        const b = side[j]; if (b.state === 'dead') continue;
        const dx = a.x - b.x, dy = a.y - b.y;
        if (Math.abs(dx) < 7 && Math.abs(dy) < 5) { const p = (5 - Math.abs(dy)) * .5 * dt * 8 * (dy >= 0 ? 1 : -1) || .5 * dt; a.y += p; b.y -= p; }
      }
      a.y = Math.max(F.Y0, Math.min(F.Y1, a.y));
    }
    this.stepProjs(dt); this.stepZones(dt); this.stepNecro(dt); this.stepCorpses(dt);
    // crypt regen between fights
    if (this.m.cryptRegen && !this.foes.some(f => f.state !== 'dead' && f.x < F.MARCH_X)) this.crypt.hp = Math.min(this.crypt.max, this.crypt.hp + this.crypt.max * .04 * dt);
    // clean up
    this.units = this.units.filter(e => !(e.state === 'dead' && e.deadT > .9));
    this.foes = this.foes.filter(e => !(e.state === 'dead' && e.deadT > (e.boss ? FOE_GONE.boss : FOE_GONE.foe)));
    this.waveLogic(dt);
    if (this.acc.t >= 5) this.flushRates();
  }
  dotDamage(e: Ent, d: number) { e.hp -= d; if (e.hp <= 0) this.kill(e, null); }

  stepUnit(e: Ent, dt: number, aura: number) {
    if (e.rise && e.rise > 0) { e.rise -= dt; e.state = 'idle'; return; }
    // find target
    let tgt = e.target >= 0 ? this.foes.find(f => f.id === e.target && f.state !== 'dead') : undefined;
    const leash = e.role === 'melee' ? F.MARCH_X : F.HOLD_X + 60;
    if (!tgt || tgt.x > leash + 30 || this.rng.next() < dt * .5) {
      let best: Ent | undefined, bd = 1e9;
      for (const f of this.foes) {
        if (f.state === 'dead' || f.x > leash + (e.role === 'melee' ? 0 : e.range)) continue;
        // spread out: crowded targets look less attractive, so the horde fans across the enemy line
        const d = this.dist(e, f) + (f.boss ? -10 : 0) + (e.role === 'melee' ? (this.engaged.get(f.id) ?? 0) * 9 : 0);
        if (d < bd) { bd = d; best = f; }
      }
      tgt = best; e.target = tgt ? tgt.id : -1;
    }
    if (e.heal) { // support: heal the most wounded ally in range on cooldown, else attack
      e.t -= dt;
      if (e.t <= 0) {
        let w: Ent | undefined, wf = .85;
        for (const u of this.units) if (u.state !== 'dead' && u !== e && u.hp / u.maxHp < wf && this.dist(e, u) < e.range) { wf = u.hp / u.maxHp; w = u; }
        if (w) { const h = e.heal * lvlMult(this.st.units[e.key].lvl) * this.m.hpAll; w.hp = Math.min(w.maxHp, w.hp + h); e.t = e.period; e.atkT = .3; e.healing = true; this.emit({ t: 'heal', x: w.x, y: w.y - 20, v: h }); return; }
        e.t = .05;
      }
    }
    if (tgt) {
      // melee units form loose ranks around their target instead of stacking on one pixel
      const slot = e.id % 4, lane = (e.id % 5) - 2;
      const d = e.role === 'melee' && !tgt.boss ? (Math.abs(tgt.y - e.y) < 16 ? Math.max(0, Math.abs(tgt.x - e.x) - slot * 6) : 999) : this.dist(e, tgt);
      if (d <= e.range + 6) {
        e.state = 'atk'; e.t -= dt;
        if (e.t <= 0) {
          e.t = e.period; e.atkT = .25; e.healing = false;
          const dmg = e.dmg * (1 + aura);
          if (e.role === 'melee') {
            this.damage(e, tgt, dmg, { magic: e.magic });
            if (e.splash) for (const f of this.foes) if (f !== tgt && f.state !== 'dead' && this.dist(tgt, f) < 18) this.damage(e, f, dmg * e.splash, { magic: e.magic });
            if (e.pierce) { const behind = this.foes.find(f => f !== tgt && f.state !== 'dead' && f.x > tgt!.x && f.x - tgt!.x < 20 && Math.abs(f.y - tgt!.y) < 8); if (behind) this.damage(e, behind, dmg, {}); }
            const u = this.ud(e); if (u?.poison) { tgt.poison = dmg * u.poison * this.m.poison / 3; tgt.poisonT = 3; }
            if (e.kind === 'spirit' && this.m.spiritSplash) for (const f of this.foes) if (f !== tgt && f.state !== 'dead' && this.dist(tgt, f) < 22) this.damage(e, f, dmg * this.m.spiritSplash, { magic: true });
            this.emit({ t: 'swing', x: e.x + 10, y: e.y - 16, s: e.key });
          } else {
            this.projs.push({ x: e.x + 8, y: e.y - 20, tid: tgt.id, side: 0, dmg, kind: e.magic ? 'soul' : 'arrow', spd: 220, magic: e.magic, holy: 0, splash: e.kind === 'spirit' ? this.m.spiritSplash : 0, src: e.id, life: 2 });
          }
        }
        return;
      }
      if (e.role === 'melee' || d > e.range) { this.move(e, tgt.x - (e.role === 'melee' ? 8 + (tgt.boss ? 0 : slot * 6) : e.range * .8), e.role === 'melee' ? Math.max(F.Y0, Math.min(F.Y1, tgt.y + lane * 5)) : tgt.y, dt); return; }
    }
    e.t = Math.max(e.t - dt, 0);
    // return home
    if (Math.abs(e.x - e.homeX) > 2 || Math.abs(e.y - e.homeY) > 2) this.move(e, e.homeX, e.homeY, dt * .7);
    else e.state = 'idle';
  }
  move(e: Ent, tx: number, ty: number, dt: number) {
    const dx = tx - e.x, dy = ty - e.y; const d = Math.hypot(dx, dy);
    if (d < .5) { e.state = 'idle'; return; }
    const sp = e.speed * (1 - e.slow) * dt;
    e.x += dx / d * Math.min(sp, d); e.y += dy / d * Math.min(sp, d) * .6; e.state = 'walk';
  }
  stepFoe(e: Ent, dt: number, aura: number) {
    const slow = this.m.slow;
    if (e.chill) e.chill = Math.max(0, e.chill - dt);
    e.slow = Math.max(slow, e.chill ? e.chillAmt ?? 0 : 0);
    if (e.boss) { this.bossT -= dt; if (this.bossT <= 0 && !e.enraged) { e.enraged = true; e.dmg *= 2; e.period *= .7; this.emit({ t: 'enrage', x: e.x, y: e.y }); } }
    if (e.heal) {
      e.t -= dt;
      if (e.t <= 0) {
        let w: Ent | undefined, wf = .8;
        for (const f of this.foes) if (f.state !== 'dead' && f !== e && f.hp / f.maxHp < wf && this.dist(e, f) < 70) { wf = f.hp / f.maxHp; w = f; }
        if (w) { const h = e.heal * enemyDmgMult(this.waveGw) * (e.boss ? 3 : 1); w.hp = Math.min(w.maxHp, w.hp + h * 3); e.t = e.period * 1.5; e.atkT = .3; e.healing = true; this.emit({ t: 'eheal', x: w.x, y: w.y - 20 }); return; }
        e.t = .05;
      }
    }
    // marching in from the far approach is quick
    if (e.x > F.MARCH_X) { e.x -= e.speed * 2.6 * dt; e.state = 'walk'; return; }
    // wall blocks
    const wall = this.zones.find(z => z.kind === 'wall' && z.hp > 0 && e.x > z.x - 4 && e.x < z.x + 14);
    // pick target: taunters first, nearest
    let best: Ent | undefined, bd = 1e9;
    for (const u of this.units) {
      if (u.state === 'dead') continue;
      const d = this.dist(e, u) - (u.taunt ? 25 : 0);
      if (d < bd) { bd = d; best = u; }
    }
    const reach = e.range + 6;
    if (best && this.dist(e, best) <= reach && best.x < e.x + 12) {
      if (e.explode) { this.explode(e); return; }
      e.state = 'atk'; e.t -= dt;
      if (e.t <= 0) {
        e.t = e.period; e.atkT = .25; e.healing = false;
        const dmg = e.dmg * (1 + aura);
        if (e.role === 'melee') {
          this.damage(e, best, dmg, { magic: e.magic, holy: e.holy });
          if (e.splash) for (const u of this.units) if (u !== best && u.state !== 'dead' && this.dist(best, u) < 22) this.damage(e, u, dmg * e.splash, { holy: e.holy });
          this.emit({ t: 'eswing', x: e.x - 10, y: e.y - 16 });
        } else if (e.lob) this.projs.push({ x: e.x - 8, y: e.y - 22, tid: best.id, side: 1, dmg, kind: 'bomb', spd: 150, magic: false, holy: 0, splash: .6, src: e.id, life: 3, arc: e.lob * Math.max(40, Math.hypot(best.x - e.x + 8, best.y - 18 - e.y + 22)) * .5, d0: Math.max(40, Math.hypot(best.x - e.x + 8, best.y - 18 - e.y + 22)) });
        else this.projs.push({ x: e.x - 8, y: e.y - 22, tid: best.id, side: 1, dmg, kind: e.holy ? 'holy' : 'bolt', spd: 200, magic: !!e.holy, holy: e.holy, splash: e.boss ? .5 : 0, src: e.id, life: 2 });
      }
      return;
    }
    if (wall) {
      e.state = 'atk'; e.t -= dt;
      if (e.t <= 0) { e.t = e.period; e.atkT = .25; wall.hp -= e.dmg * (1 + aura); this.emit({ t: 'wallhit', x: wall.x, y: e.y - 12 }); }
      return;
    }
    if (e.x <= F.CRYPT_X + e.range) {
      if (e.explode) { this.explode(e); return; }
      e.state = 'atk'; e.t -= dt;
      if (e.t <= 0) { e.t = e.period; e.atkT = .25; this.crypt.hp -= e.dmg * (1 + aura) * (e.boss ? 1 : 1); this.emit({ t: 'crypthit', x: F.CRYPT_X, y: e.y - 20, v: e.dmg }); }
      return;
    }
    // advance: drift toward lane, approach nearest undead if close
    const ty = best && Math.abs(best.x - e.x) < 60 ? best.y : e.homeY;
    this.move(e, e.x - 40, ty, dt);
  }
  explode(e: Ent) {
    this.emit({ t: 'explode', x: e.x, y: e.y });
    for (const u of this.units) if (u.state !== 'dead' && this.dist(e, u) < 26) this.damage(e, u, e.dmg * e.explode, {});
    if (e.x <= F.CRYPT_X + 20) this.crypt.hp -= e.dmg * e.explode * .5;
    e.state = 'dead'; e.hp = 0; e.deadT = 0; e.gold *= .5; e.souls *= .5; this.kill(e, null);
  }
  stepProjs(dt: number) {
    for (const p of this.projs) {
      p.life -= dt;
      const t = this.findEnt(p.tid);
      if (!t || t.state === 'dead') { p.life = 0; continue; }
      const tx = t.x, ty = t.y - 18; const dx = tx - p.x, dy = ty - p.y; const d = Math.hypot(dx, dy);
      const s = p.spd * dt;
      if (d <= s + 2) {
        p.life = 0;
        const src = this.findEnt(p.src) ?? null;
        this.damage(src, t, p.dmg, { magic: p.magic, holy: p.holy, ranged: true });
        if (p.splash) { const arr = p.side === 0 ? this.foes : this.units; for (const o of arr) if (o !== t && o.state !== 'dead' && this.dist(t, o) < 22) this.damage(src, o, p.dmg * p.splash, { magic: true, holy: p.holy }); }
        if (p.kind === 'bomb') this.emit({ t: 'explode', x: tx, y: t.y }); else this.emit({ t: 'impact', x: tx, y: ty, s: p.kind });
      } else { p.x += dx / d * s; p.y += dy / d * s; }
    }
    this.projs = this.projs.filter(p => p.life > 0);
  }
  stepZones(dt: number) {
    for (const z of this.zones) {
      z.t -= dt;
      if (z.kind === 'plague') for (const f of this.foes) if (f.state !== 'dead' && this.dist(f, z) < z.r) this.dotDamage(f, z.dps * dt);
      if (z.kind === 'wall' && z.hp <= 0) { z.t = 0; this.emit({ t: 'wallbreak', x: z.x, y: z.y }); }
    }
    this.zones = this.zones.filter(z => z.t > 0);
  }
  stepNecro(dt: number) {
    this.necroT -= dt; this.necroCast = Math.max(0, this.necroCast - dt);
    if (this.necroFire > 0 && (this.necroFire -= dt) <= 0) {   // the release frame: the bolt leaves his palm
      let t = this.foes.find(f => f.id === this.necroTid && f.state !== 'dead');
      if (!t) for (const f of this.foes) if (f.state !== 'dead' && f.x < F.MARCH_X && (!t || f.x < t.x)) t = f;
      if (t) this.projs.push({ x: F.NECRO_X + 34, y: F.CIRCLE_Y - 54, tid: t.id, side: 0, dmg: this.necroPower(), kind: 'soul', spd: 240, magic: true, holy: 0, splash: 0, src: -1, life: 2.5 });
    }
    if (this.necroT > 0) return;
    let best: Ent | undefined, bd = 1e9;
    for (const f of this.foes) if (f.state !== 'dead' && f.x < F.MARCH_X) { const d = f.x; if (d < bd) { bd = d; best = f; } }
    if (!best) { this.necroT = .2; return; }
    // the cast: 6 frames at 12 fps, the bolt on frame 3 (0.25 s in)
    this.necroT = 1.3; this.necroCast = .5; this.necroFire = .25; this.necroTid = best.id;
  }
  stepCorpses(dt: number) {
    const st = this.st, m = this.m;
    for (const c of this.corpses) {
      c.t += dt;
      if (c.t > 1.6 && c.t - dt <= 1.6) {
        const n = m.corpse; st.res.corpses += n; this.acc.corpses += n;
        const b = m.bonesPerCorpse; st.res.bones += b; this.acc.bones += b;
        this.emit({ t: 'harvest', x: c.x, y: c.y, v: n });
      }
    }
    this.corpses = this.corpses.filter(c => c.t < 2.4);
  }
  waveLogic(dt: number) {
    const st = this.st;
    if (this.crypt.hp <= 0) { this.retreat('the crypt was breached'); return; }
    if (this.bossWave && this.bossT <= -15) { this.retreat('the champion outlasted you'); return; }
    if (!this.waveActive) return;
    this.waveT += dt;
    if (this.waveT > 80) for (const f of this.foes) if (f.role === 'ranged') { f.role = 'melee'; f.range = 12; }
    const alive = this.foes.some(f => f.state !== 'dead');
    if (!this.queue.length && !alive) {
      this.clearT += dt;
      if (this.clearT < (this.headless ? .2 : 1.2)) return;
      this.clearT = 0;
      const gw = this.waveGw;
      if (st.challenge) { this.challengeWaveWon(); return; }
      if (gw + 1 > st.maxGw) st.maxGw = gw + 1;
      if (st.maxGw > st.prestige.best) st.prestige.best = st.maxGw;
      this.acc.waves++; tally(st, 'wave'); gainXp(st, XP.wave(gw));
      this.emit({ t: 'clear', v: st.wave });
      const bonus = 6 * rewardMult(gw) * this.m.gold; st.res.gold += bonus; this.acc.gold += bonus;
      if (st.reclaim) { this.reclaimWaveWon(gw); return; }
      if (!st.farming) {
        if (st.wave === WAVES_PER_REGION) this.conquer(st.region);
        if (st.wave === WAVES_PER_REGION && st.region < REGIONS.length - 1) {
          st.region++; st.wave = 1; st.regionUnlocked = Math.max(st.regionUnlocked, st.region);
          this.refreshStats();
          this.emit({ t: 'region', v: st.region });
        } else st.wave++;
      }
      if (this.m.cryptRegen) this.crypt.hp = this.crypt.max;
      else this.crypt.hp = Math.min(this.crypt.max, this.crypt.hp + this.crypt.max * .25);
      this.startWave();
    }
  }
  /** reclaim siege: each lost wave re-cleared pays a bounty; the last one wins the region back and the legion returns to the front */
  reclaimWaveWon(gw: number) {
    const st = this.st, rc = st.reclaim!, r = REGIONS[rc.region], e = st.relief.regions[r.id];
    const k = RECLAIM_BOUNTY * rewardMult(gw), gold = k * this.m.gold, souls = k * this.m.souls;
    st.res.gold += gold; st.res.souls += souls; this.acc.gold += gold; this.acc.souls += souls; tally(st, 'reclaim');
    if (e) e.lost = Math.max(0, Math.min(e.lost, WAVES_PER_REGION - st.wave));   // this wave and everything above it is yours again
    this.emit({ t: 'bounty', v: Math.round(gold), r: Math.round(souls) });
    this.crypt.hp = Math.min(this.crypt.max, this.crypt.hp + this.crypt.max * .25);
    if (!e || e.lost <= 0) { this.conquered = true; this.emit({ t: 'reclaimed', v: rc.region }); this.leaveReclaim(); return; }
    st.wave = WAVES_PER_REGION - e.lost + 1; this.startWave();
  }
  /** back to the front (after a won or broken reclaim siege, or when marching away) */
  leaveReclaim() {
    const st = this.st, rc = st.reclaim; if (!rc) return;
    st.reclaim = null; this.resetCrypt();
    this.advanceTo(rc.back.region, rc.back.wave); st.farming = rc.back.farming; this.syncArmy();
  }
  /** a challenge wave fell: next wave, or the prize and back to the campaign */
  challengeWaveWon() {
    const st = this.st, ch = st.challenge!, d = CHALLENGE[ch.id];
    tally(st, 'wave'); gainXp(st, XP.wave(this.waveGw)); this.emit({ t: 'clear', v: ch.wave });
    this.crypt.hp = Math.min(this.crypt.max, this.crypt.hp + this.crypt.max * .25);
    if (ch.wave < d.waves) { ch.wave++; this.startWave(); return; }
    const r = challengeReward(st.prestige.best, ch.tier);
    st.res.shards += Math.round(r.shards * this.m.shards); st.res.essence += r.essence; gainXp(st, r.xp);
    st.chal.done[ch.id] = Math.max(st.chal.done[ch.id] ?? 0, ch.tier + 1); tally(st, 'challenge');
    this.emit({ t: 'chalwon', s: ch.id, v: ch.tier });
    this.leaveChallenge();
  }
  /** back to where the campaign stood */
  leaveChallenge() {
    const st = this.st, ch = st.challenge; if (!ch) return;
    st.challenge = null; this.resetCrypt();
    this.advanceTo(ch.back.region, ch.back.wave); st.farming = ch.back.farming; this.syncArmy();
  }
  retreat(why: string) {
    const st = this.st;
    if (st.challenge) { const id = st.challenge.id; for (const f of this.foes) { f.state = 'dead'; f.deadT = .5; } this.emit({ t: 'chalfail', s: id }); this.leaveChallenge(); return; }
    if (st.reclaim) { const i = st.reclaim.region; st.stats.retreats++; for (const f of this.foes) { f.state = 'dead'; f.deadT = .5; } this.emit({ t: 'reclaimfail', v: i, s: why }); this.leaveReclaim(); return; }
    st.stats.retreats++;
    for (const f of this.foes) { f.state = 'dead'; f.deadT = .5; }
    this.foes = []; this.projs = this.projs.filter(p => p.side === 0); this.queue = [];
    st.wave = Math.max(1, st.wave - 1); st.farming = true;
    this.resetCrypt();
    this.emit({ t: 'retreat', s: why });
    this.startWave();
  }
  flushRates() {
    const a = this.acc, r = this.st.rates, k = .25;
    const f = (cur: number, v: number) => cur * (1 - k) + (v / a.t) * k;
    r.gold = f(r.gold, a.gold); r.souls = f(r.souls, a.souls); r.corpses = f(r.corpses, a.corpses); r.bones = f(r.bones, a.bones);
    r.essence = f(r.essence, a.essence); r.kps = f(r.kps, a.kills); r.wps = f(r.wps, a.waves);
    this.acc = { gold: 0, souls: 0, corpses: 0, bones: 0, essence: 0, kills: 0, waves: 0, t: 0 };
  }
  advanceTo(region: number, wave: number) {
    this.st.region = region; this.st.wave = wave;
    for (const f of this.foes) f.state = 'dead';
    this.foes = []; this.queue = []; this.projs = []; this.zones = [];
    this.refreshStats();
    this.startWave();
  }
}

import { RELICS, RELIC } from './content';
const RELIC_SOURCES = RELICS.filter(r => r.source);
export function grantRandomRelic(st: GameState, rng: Rng): string {
  const pool = RELICS.filter(r => !r.source);
  const weights = pool.map(r => ({ common: 6, uncommon: 5, rare: 3, epic: 1.2, legendary: .4 }[r.rarity]));
  let x = rng.next() * weights.reduce((a, b) => a + b, 0);
  let pick = pool[0];
  for (let i = 0; i < pool.length; i++) { x -= weights[i]; if (x <= 0) { pick = pool[i]; break; } }
  if (st.relics.owned[pick.id]) { st.res.shards += 6; return ''; }
  st.relics.owned[pick.id] = 1; void RELIC;
  return pick.id;
}
