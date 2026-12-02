// Undead the player raises. Add a unit: one entry here + a sprite in art/game_assets.py (see content/README.md).
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export interface UnitDef {
  id: string; name: string; sprite: string; family: Family; role: Role;
  cap: number; hp: number; dmg: number; period: number; range: number; speed: number;
  armor?: number;        // 0..0.8 physical reduction
  evade?: number;        // chance to ignore a physical hit
  lifesteal?: number; splash?: number; heal?: number; aura?: number; pierce?: number;
  poison?: number;       // dps applied on hit for 3s (fraction of dmg)
  shred?: number;        // armour removed from the target per hit (counters armored)
  slowHit?: number;      // slows the target for 2s (counters swift)
  taunt?: boolean; magic?: boolean; float?: boolean;
  summon: Cost;          // cost to raise one more (souls scaled by count)
  lvlBase: number;       // soul cost of level 2
  unlockGw: number;      // global wave index needed (0 = start)
  /** a named one-off: opens with this unlock (core/unlocks.ts) instead of a wave, and only one can be raised per reign */
  unique?: string;
  desc: string;
}

export const UNITS: UnitDef[] = [
  { id: 'thrall', name: 'skeleton thrall', sprite: 'thrall', family: 'skeleton', role: 'melee', cap: 1, hp: 34, dmg: 4, period: 1.0, range: 12, speed: 22,
    summon: { corpses: 3, souls: 8 }, lvlBase: 6, unlockGw: 0, desc: 'cheap bones that hold the line. the first of many.' },
  { id: 'warrior', name: 'skeleton warrior', sprite: 'warrior', family: 'skeleton', role: 'melee', cap: 2, hp: 70, dmg: 9, period: 1.1, range: 13, speed: 20, armor: .1,
    summon: { corpses: 5, souls: 40 }, lvlBase: 30, unlockGw: 3, desc: 'rusted helm, honest blade. the backbone of the legion.' },
  { id: 'archer', name: 'bone archer', sprite: 'archer', family: 'skeleton', role: 'ranged', cap: 2, hp: 28, dmg: 8, period: 1.4, range: 120, speed: 18,
    summon: { corpses: 6, souls: 70 }, lvlBase: 55, unlockGw: 6, desc: 'looses arrows from behind the shield wall.' },
  { id: 'ghoul', name: 'ghoul', sprite: 'ghoul', family: 'flesh', role: 'melee', cap: 2, hp: 56, dmg: 7, period: .7, range: 12, speed: 34, lifesteal: .25,
    summon: { corpses: 8, souls: 140 }, lvlBase: 110, unlockGw: 4, desc: 'fast, starving, and healed by every bite.' },
  { id: 'wisp', slowHit: .25, name: 'grave wisp', sprite: 'wisp', family: 'spirit', role: 'ranged', cap: 1, hp: 16, dmg: 6, period: 1.0, range: 80, speed: 30, magic: true, float: true, evade: .3,
    summon: { corpses: 4, souls: 160 }, lvlBase: 140, unlockGw: 34, desc: 'a stray soul. its fire ignores armor.' },
  { id: 'acolyte', name: 'acolyte', sprite: 'acolyte', family: 'specialist', role: 'support', cap: 2, hp: 26, dmg: 4, period: 1.6, range: 90, speed: 18, heal: 7, magic: true,
    summon: { corpses: 8, souls: 300 }, lvlBase: 260, unlockGw: 21, desc: 'mends cracked bone and rotten flesh alike.' },
  { id: 'spearman', name: 'bone spearman', sprite: 'spearman', family: 'skeleton', role: 'melee', cap: 2, hp: 62, dmg: 13, period: 1.2, range: 22, speed: 20, pierce: 2,
    summon: { corpses: 8, souls: 900 }, lvlBase: 700, unlockGw: 30, desc: 'long reach. strikes two foes in a line.' },
  { id: 'rotting', name: 'rotting corpse', sprite: 'rotting', family: 'flesh', role: 'melee', cap: 1, hp: 90, dmg: 5, period: 1.3, range: 12, speed: 14, poison: .6,
    summon: { corpses: 5, souls: 1400 }, lvlBase: 1100, unlockGw: 35, desc: 'slow and soft. its touch festers.' },
  { id: 'boneguard', shred: .02, name: 'bone guard', sprite: 'boneguard', family: 'skeleton', role: 'melee', cap: 3, hp: 190, dmg: 8, period: 1.3, range: 13, speed: 18, armor: .4, taunt: true,
    summon: { corpses: 12, souls: 3500 }, lvlBase: 2600, unlockGw: 40, desc: 'tower shield. the living strike it first.' },
  { id: 'wraith', name: 'wraith', sprite: 'wraith', family: 'spirit', role: 'melee', cap: 3, hp: 80, dmg: 20, period: 1.0, range: 30, speed: 26, magic: true, float: true, evade: .45, splash: .5,
    summon: { corpses: 10, souls: 9000 }, lvlBase: 7000, unlockGw: 48, desc: 'a scything shade. swords pass through it.' },
  { id: 'bileghoul', name: 'bile ghoul', sprite: 'bileghoul', family: 'flesh', role: 'melee', cap: 3, hp: 110, dmg: 11, period: .85, range: 12, speed: 28, splash: .6, poison: .8, lifesteal: .1,
    summon: { corpses: 14, souls: 2.4e4 }, lvlBase: 1.9e4, unlockGw: 54, desc: 'bursts with caustic bile on every strike.' },
  { id: 'gravepriest', name: 'grave priest', sprite: 'gravepriest', family: 'specialist', role: 'support', cap: 4, hp: 70, dmg: 10, period: 1.5, range: 100, speed: 16, heal: 14, aura: .15, magic: true,
    summon: { corpses: 16, souls: 7e4 }, lvlBase: 5.5e4, unlockGw: 64, desc: 'his censer smoke makes the dead fight harder (+15% legion damage each).' },
  { id: 'hulk', shred: .04, name: 'corpse hulk', sprite: 'hulk', family: 'elite', role: 'melee', cap: 8, hp: 700, dmg: 48, period: 1.8, range: 18, speed: 14, splash: 1, armor: .2, taunt: true,
    summon: { corpses: 40, souls: 2.5e5 }, lvlBase: 2e5, unlockGw: 72, desc: 'stitched from a dozen soldiers. cleaves whole ranks.' },
  // champion taste (UNLOCK_PLAN A, ~27 min): Huntmaster Brann's hound, raised once he falls. Placeholder look: the tracker wolf sheet, mirrored and tinted, until Art 2 delivers it
  { id: 'brannhound', name: "brann's hound", sprite: 'wolf', family: 'elite', role: 'melee', cap: 2, hp: 160, dmg: 14, period: .7, range: 11, speed: 40, lifesteal: .1, unique: 'hound',
    summon: { corpses: 1 }, lvlBase: 120, unlockGw: 0, desc: "the huntmaster's own hound, raised from the snow. it still knows the scent of the living." },
];
export const UNIT = Object.fromEntries(UNITS.map(u => [u.id, u])) as Record<string, UnitDef>;
