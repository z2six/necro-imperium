/** the drawn forms of each undead unit, from the art pipeline: [A, B, C]. A is the base unit (owner 2026-11-30);
 *  B and C are variants the player picks once per unit in the Catacombs (MGDD §07b, C:\Programming\NecroImperium\docs). */
import type { UnitDef } from './units';

export const FORMS: Record<string, [string, string, string]> = {
  thrall: ['scrapper', 'shrouded', 'gravedigger'],
  warrior: ['legionnaire', 'fallen_knight', 'reaver'],
  archer: ['longbowman', 'crossbowman', 'spine_bow'],
  spearman: ['pikeman', 'halberdier', 'bone_lancer'],
  boneguard: ['shield_wall', 'coffin_bearer', 'ossuary_guard'],
  rotting: ['shambler', 'hanged_man', 'fallen_soldier'],
  hulk: ['butcher', 'abomination', 'tombstone_brute'],
  ghoul: ['grave_hound', 'crawler', 'leashed_hunter'],
  bileghoul: ['bloated', 'spitter', 'bile_bearer'],
  wisp: ['soul_flame', 'skull_lantern', 'lost_soul'],
  wraith: ['reaper', 'banshee', 'lantern_bearer'],
  acolyte: ['novice', 'censer_bearer', 'masked_cultist'],
  gravepriest: ['high_priest', 'bone_bishop', 'bell_keeper'],
};

/** how a B or C form differs from its A unit. mul scales the base numbers; set replaces or adds fields.
 *  Roles are a PROPOSAL (Developer 3, 2026-12-02) so the system plays: the owner decides each form's role in the
 *  art pipeline thread, and Balance owns the sizes. Each form leans on one enemy trait counter (content/traits.ts). */
export interface FormDef {
  name: string; role: string; desc: string;
  mul?: Partial<Record<'hp' | 'dmg' | 'period' | 'range' | 'speed' | 'heal', number>>;
  set?: Partial<Pick<UnitDef, 'armor' | 'evade' | 'lifesteal' | 'splash' | 'aura' | 'pierce' | 'poison' | 'shred' | 'slowHit' | 'taunt' | 'magic'>>;
}
const F = (name: string, role: string, desc: string, mul: FormDef['mul'], set: FormDef['set']): FormDef => ({ name, role, desc, mul, set });

export const FORM_STATS: Record<string, [FormDef, FormDef]> = {
  thrall: [F('shrouded', 'anti-swift', 'grave-cloths that drag at the living.', { hp: .9 }, { slowHit: .2 }),
           F('gravedigger', 'anti-armour', 'a shovel that dents plate.', { dmg: 1.15, period: 1.1 }, { shred: .02 })],
  warrior: [F('fallen knight', 'anti-armour tank', 'old plate, heavy blows.', { hp: 1.25, dmg: .9, speed: .9 }, { armor: .25, shred: .03 }),
            F('reaver', 'cleaver', 'two blades, wide swings.', { hp: .9, period: .9 }, { splash: .4, armor: 0 })],
  archer: [F('crossbowman', 'anti-armour', 'bone bolts that punch through plate.', { dmg: 1.6, period: 1.45 }, { shred: .03 }),
           F('spine bow', 'anti-swarm', 'burning shards that pass through the first foe.', { dmg: .85, range: .9 }, { pierce: 2 })],
  spearman: [F('halberdier', 'cleaver', 'a sweeping axe-blade on a long haft.', { dmg: .9 }, { splash: .4, pierce: 0, shred: .02 }),
             F('bone lancer', 'anti-swift', 'a long lance that stops a charge.', { range: 1.3, speed: 1.2 }, { slowHit: .3 })],
  boneguard: [F('coffin bearer', 'wall', 'a coffin lid for a shield.', { hp: 1.3, dmg: .75 }, { armor: .5 }),
              F('ossuary guard', 'cleaver', 'a bone flail that sweeps the line.', { hp: .9, dmg: 1.3 }, { splash: .5, armor: .3 })],
  rotting: [F('hanged man', 'anti-swift', 'the noose still swings; it snares what it touches.', { hp: .9 }, { slowHit: .3, poison: .3 }),
            F('fallen soldier', 'anti-armour', 'a dead soldier with his old sword.', { dmg: 1.8, period: .9 }, { poison: 0, armor: .2, shred: .02 })],
  hulk: [F('abomination', 'sustain', 'it eats what it kills.', { hp: 1.2 }, { lifesteal: .2, splash: .6 }),
         F('tombstone brute', 'anti-armour', 'a gravestone for a club.', { dmg: 1.3, period: 1.15 }, { shred: .08, splash: .6 })],
  ghoul: [F('crawler', 'anti-swift', 'low and fast; it grabs ankles.', { speed: 1.2, hp: .85 }, { slowHit: .2, evade: .2 }),
          F('leashed hunter', 'anti-armour', 'bred to tear plate apart.', { dmg: 1.2 }, { shred: .03, lifesteal: .15 })],
  bileghoul: [F('spitter', 'reach', 'spits bile over the front rank.', { range: 2.5, hp: .8 }, { splash: .7 }),
              F('bile bearer', 'wall', 'a walking vat; the living hit it first.', { hp: 1.4, dmg: .8 }, { taunt: true, poison: 1.2 })],
  wisp: [F('skull lantern', 'anti-swarm', 'a burning skull that bursts on impact.', { dmg: .9 }, { splash: .4, slowHit: 0 }),
         F('lost soul', 'anti-swift', 'a cold that slows the blood.', { dmg: .8 }, { slowHit: .45 })],
  wraith: [F('banshee', 'anti-swift', 'a wail that freezes the living.', { dmg: .85 }, { slowHit: .3, splash: .7 }),
           F('lantern bearer', 'ward-breaker', 'its lantern burns no holy light; wards do not stop it.', { dmg: 1.1 }, { magic: false, splash: .3 })],
  acolyte: [F('censer bearer', 'aura', 'censer smoke that hardens the dead.', { heal: .7 }, { aura: .06 }),
            F('masked cultist', 'ward-breaker', 'blood magic that no ward stops.', { dmg: 2, heal: .5 }, { magic: false })],
  gravepriest: [F('bone bishop', 'healer', 'a crozier of bone; mends faster.', { heal: 1.35, dmg: .8 }, { magic: false }),
                F('bell keeper', 'anti-swift', 'every toll slows the living.', { heal: .8 }, { slowHit: .3, splash: .4 })],
};

/** 0 = A (base), 1 = B, 2 = C */
export type FormIdx = 0 | 1 | 2;
const cache = new Map<string, UnitDef>();
/** a unit's definition in one of its forms (A returns the base entry) */
export function formDef(u: UnitDef, f: number): UnitDef {
  const fd = f ? FORM_STATS[u.id]?.[f - 1] : undefined; if (!fd) return u;
  const k = u.id + ':' + f; const hit = cache.get(k); if (hit) return hit;
  const m = fd.mul ?? {};
  const out: UnitDef = { ...u, ...fd.set, name: `${u.name} (${fd.name})`, desc: fd.desc,
    hp: u.hp * (m.hp ?? 1), dmg: u.dmg * (m.dmg ?? 1), period: u.period * (m.period ?? 1), range: u.range * (m.range ?? 1), speed: u.speed * (m.speed ?? 1),
    heal: u.heal !== undefined ? u.heal * (m.heal ?? 1) : undefined };
  cache.set(k, out); return out;
}
