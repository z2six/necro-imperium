// The Catacombs (MGDD §07b): the army's power. A maze of crypt passages behind locked doors, starting at your crypt.
// A door opens only when it connects to one already open, and only once its wing is open: each region conquered for
// the first time opens one more wing. Doors cost Tomb Keys. Unit tombs let you choose that unit's B or C form.
// Doors and form picks reset on Dominion; unspent keys never reset. Layout: the art pipeline designs the real maze;
// this one is a basic version (a spine with one wing per region). Costs and key income are Balance's.
import type { Family, SpellId } from './types';

export type DoorType = 'chamber' | 'shrine' | 'vault' | 'spell' | 'tomb';
export interface CataEff {
  dmgAll?: number; hpAll?: number;
  fam?: { f: Family; dmg?: number; hp?: number };
  cap?: number; respawn?: number; summonDiscount?: number; skelDiscount?: number;
}
export interface DoorDef {
  id: string; type: DoorType; name: string;
  /** region index whose first conquest opens this wing */
  wing: number;
  /** map cell: column (wing) and depth (1 = next to the spine) */
  x: number; y: number;
  links: string[];
  eff?: CataEff; spell?: SpellId; unit?: string;
}
export const DOOR_INFO: Record<DoorType, { name: string; keys: number; col: string; desc: string }> = {
  chamber: { name: 'small chamber', keys: 1, col: '#9aa4b4', desc: 'a small bonus' },
  shrine: { name: 'shrine', keys: 2, col: '#6effcd', desc: 'a bigger bonus' },
  vault: { name: 'sealed vault', keys: 2, col: '#ffcf6e', desc: 'a change to the rules' },
  spell: { name: 'spell crypt', keys: 2, col: '#b48cff', desc: 'a new spell' },
  tomb: { name: 'unit tomb', keys: 3, col: '#ff8a6e', desc: 'choose a unit\'s B or C form' },
};
/** Tomb Key income (Balance): each region's first conquest ever, each boss's first kill ever, each Dominion */
export const KEYS = { conquest: 2, boss: 1, dominion: 3 };
/** Exhumation Writs (Balance): the weekly decree bonus, and each region boss's first kill ever. The first reset is free. */
export const WRITS = { weeklyBonus: 1, regionBoss: 1 };

const W: [string, DoorType, Partial<DoorDef>][][] = [
  // wing 0: Frostgrave Pass
  [['c0', 'chamber', { name: 'ossuary niche', eff: { dmgAll: .04 } }], ['s0', 'shrine', { name: 'shrine of old bones', eff: { fam: { f: 'skeleton', dmg: .1 } } }],
   ['t_thrall', 'tomb', { unit: 'thrall' }], ['t_warrior', 'tomb', { unit: 'warrior' }]],
  // wing 1: Ashen Hamlet
  [['c1', 'chamber', { name: 'charnel alcove', eff: { hpAll: .04 } }], ['v1', 'vault', { name: 'vault of cheap graves', eff: { summonDiscount: .05 } }],
   ['p1', 'spell', { name: 'crypt of the drinking dark', spell: 'drain' }], ['t_archer', 'tomb', { unit: 'archer' }], ['t_ghoul', 'tomb', { unit: 'ghoul' }]],
  // wing 2: Greywall Barricades
  [['c2', 'chamber', { name: 'sapper\'s tunnel', eff: { dmgAll: .04 } }], ['s2', 'shrine', { name: 'shrine of rot', eff: { fam: { f: 'flesh', hp: .12 } } }],
   ['v2', 'vault', { name: 'vault of the crowded dead', eff: { cap: 2 } }], ['t_spearman', 'tomb', { unit: 'spearman' }], ['t_acolyte', 'tomb', { unit: 'acolyte' }]],
  // wing 3: Blackfen Marsh
  [['c3', 'chamber', { name: 'drowned cellar', eff: { hpAll: .04 } }], ['v3', 'vault', { name: 'vault of quick rising', eff: { respawn: .1 } }],
   ['t_rotting', 'tomb', { unit: 'rotting' }], ['t_wisp', 'tomb', { unit: 'wisp' }]],
  // wing 4: Sunspire Watch
  [['c4', 'chamber', { name: 'beacon crypt', eff: { dmgAll: .04 } }], ['s4', 'shrine', { name: 'shrine of whispers', eff: { fam: { f: 'spirit', dmg: .12 } } }],
   ['t_boneguard', 'tomb', { unit: 'boneguard' }], ['t_wraith', 'tomb', { unit: 'wraith' }]],
  // wing 5: Iron March
  [['c5', 'chamber', { name: 'forge cellar', eff: { hpAll: .04 } }], ['v5', 'vault', { name: 'vault of bone tithes', eff: { skelDiscount: .05 } }],
   ['t_bileghoul', 'tomb', { unit: 'bileghoul' }]],
  // wing 6: Cathedral of Dawn
  [['c6', 'chamber', { name: 'undercroft', eff: { dmgAll: .04 } }], ['s6', 'shrine', { name: 'desecrated shrine', eff: { fam: { f: 'specialist', hp: .15 } } }],
   ['t_gravepriest', 'tomb', { unit: 'gravepriest' }]],
  // wing 7: Aurelgard
  [['c7', 'chamber', { name: 'royal ossuary', eff: { hpAll: .04 } }], ['s7', 'shrine', { name: 'shrine of the crowned dead', eff: { dmgAll: .1 } }],
   ['t_hulk', 'tomb', { unit: 'hulk' }]],
];
/** the crypt itself: always open, the root of the maze */
export const CATA_ROOT = 'crypt';
export const DOORS: DoorDef[] = [];
W.forEach((wing, w) => wing.forEach(([id, type, p], i) => {
  // a passage runs down each wing; its first door joins the spine (the crypt, or the previous wing's first door)
  const prev = i === 0 ? (w === 0 ? CATA_ROOT : W[w - 1][0][0]) : wing[i - 1][0];
  DOORS.push({ id, type, name: p.name ?? `tomb of the ${p.unit}`, wing: w, x: w, y: i + 1, links: [prev], ...p } as DoorDef);
}));
for (const d of DOORS) for (const l of d.links) { const o = DOORS.find(x => x.id === l); if (o && !o.links.includes(d.id)) o.links.push(d.id); }
export const DOOR = Object.fromEntries(DOORS.map(d => [d.id, d])) as Record<string, DoorDef>;
