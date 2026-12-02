// Unlock gate values (UNLOCK_PLAN.md; Balance owns the numbers). Triggers live in core/unlocks.ts; unit, spell and
// structure wave gates stay on their own entries (unlockGw in units.ts, spells.ts, structs.ts: global wave index,
// so wave N of region R is R*30 + N - 1). Frostgrave's boss and elite waves are in regions.ts (bossAt, eliteAt).
export const GATES = {
  /** "day 2": game-clock seconds since the start (offline time counts) for weekly decrees and challenges */
  day2Clock: 18 * 3600,
  /** spell casts before auto-cast is offered (the rote research also opens it) */
  autocastCasts: 50,
  /** conquests (lifetime) before relief armies march */
  reliefConquests: 2,
  /** conquests before the world map and expeditions open */
  mapConquests: 1,
  /** necromancer level that opens the Grimoire (its XP is xpNeed in talents.ts, with level2Xp) */
  grimoireLevel: 2,
  /** XP from level 1 to 2 (first Grimoire point, target waves 24-28); later levels follow xpNeed */
  level2Xp: 130,
  /** elite wave leader multipliers on its pool enemy */
  elite: { hp: 8, dmg: 1.8, loot: 10 },
  /** Blood Vials (and later the Plague Lab and formation rows): Greywall (region index) reached in this reign number */
  blood: { reign: 2, region: 2 },
  /** dark contracts and Dark Knowledge: the first boss (Brann, global wave index 20) in this reign number */
  darkKnowledge: { reign: 3, gw: 20 },
  /** lifetime conquests before the rite of succession can be researched (3 = Greywall; the 16 h rite itself is the owner's) */
  riteAfterConquests: 3,
  /** multiplier on the sigils a succession pays (Balance: reign 2 needs more power) */
  sigilGainMult: 1,
  /** the Catacombs open with the first conquest of this region index ever (3 = Blackfen Marsh, UNLOCK_PLAN §D); keys bank up before */
  catacombs: { region: 3 },
  /** Eternal Coronation after this many Dominions (recommendation, not decided by the owner; not used yet) */
  coronationDominions: 3,
};
