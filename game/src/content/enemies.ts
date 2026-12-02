// The living: regular enemies and bosses.
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export interface EnemyDef {
  id: string; name: string; sprite: string; region: number; kind: 'human' | 'beast' | 'holy';
  hp: number; dmg: number; period: number; range: number; speed: number; armor?: number;
  /** enemy trait (MGDD §12, ENTITIES §3): at most one; every boss has one. Counters in content/traits.ts */
  trait?: Trait;
  holy?: number;        // bonus damage multiplier vs undead
  heal?: number;        // heals allies
  aura?: number;        // ally damage bonus
  explode?: number;     // suicide AoE damage multiplier
  anim?: string;        // animation sheet file under units/ when it differs from the atlas sprite
  lob?: number;         // ranged attacks are lobbed bombs: arc height factor; they burst for this splash share around the target
  rangedResist?: number;
  gold: number; souls: number; corpse: number; // corpse drop chance
  boss?: boolean; title?: string; lv?: number; light?: [number, number, number];
  desc: string;
}
import type { Trait } from './traits';
const H = 'human', B = 'beast', HO = 'holy';
export const ENEMIES: EnemyDef[] = [
  // I. Frostgrave Pass
  { id: 'recruit', trait: 'swarming', name: 'militia recruit', sprite: 'recruit', region: 0, kind: H, hp: 22, dmg: 3, period: 1.2, range: 12, speed: 16, gold: 2, souls: 2, corpse: .7, desc: 'pressed from the pass villages. a pitchfork and a prayer.' },
  { id: 'torchbearer', trait: 'swarming', name: 'torchbearer', sprite: 'torchbearer', region: 0, kind: H, hp: 18, dmg: 5, period: 1.2, range: 12, speed: 17, gold: 2, souls: 2, corpse: .6, light: [255, 160, 70], desc: 'fire hurts flesh. they know it.' },
  { id: 'wolf', trait: 'swift', name: 'tracker wolf', sprite: 'wolf', region: 0, kind: B, hp: 15, dmg: 3, period: .8, range: 10, speed: 36, gold: 1, souls: 2, corpse: .9, desc: 'fast. bred to find graves.' },
  { id: 'warden', name: 'pass warden', sprite: 'warden', region: 0, kind: H, hp: 18, dmg: 6, period: 1.9, range: 100, speed: 15, gold: 3, souls: 3, corpse: .6, desc: 'crossbows from behind the line.' },
  { id: 'ranger', trait: 'swift', name: 'snow ranger', sprite: 'ranger', region: 0, kind: H, hp: 16, dmg: 4, period: 1.3, range: 115, speed: 16, gold: 3, souls: 3, corpse: .6, desc: 'white-cloaked archers of the high pass.' },
  { id: 'sister', trait: 'warded', name: 'holy sister', sprite: 'sister', region: 0, kind: HO, hp: 24, dmg: 4, period: 1.8, range: 85, speed: 14, holy: .6, heal: 6, gold: 4, souls: 5, corpse: .5, light: [255, 210, 130], desc: 'mends the living, burns the dead.' },
  { id: 'paladin', trait: 'armored', name: 'frost paladin', sprite: 'paladin', region: 0, kind: HO, hp: 70, dmg: 7, period: 1.3, range: 13, speed: 14, armor: .3, holy: .3, gold: 6, souls: 6, corpse: .8, desc: 'sworn to the last guard. heavy steel.' },
  // II. Ashen Hamlet
  { id: 'farmer', trait: 'swarming', name: 'torch farmer', sprite: 'farmer', region: 1, kind: H, hp: 24, dmg: 5, period: 1.2, range: 12, speed: 17, gold: 2, souls: 2, corpse: .7, light: [255, 160, 70], desc: 'the hamlet burns. so will you.' },
  { id: 'vguard', name: 'village guard', sprite: 'vguard', region: 1, kind: H, hp: 46, dmg: 6, period: 1.2, range: 12, speed: 15, armor: .15, gold: 3, souls: 3, corpse: .8, desc: 'mace and buckler. stubborn.' },
  { id: 'scout', trait: 'swift', name: 'archer scout', sprite: 'scout', region: 1, kind: H, hp: 18, dmg: 5, period: 1.3, range: 115, speed: 17, gold: 3, souls: 3, corpse: .6, desc: 'quick bows. quicker legs.' },
  { id: 'hound', trait: 'swift', name: 'war hound', sprite: 'hound', region: 1, kind: B, hp: 20, dmg: 4, period: .8, range: 10, speed: 38, gold: 1, souls: 2, corpse: .9, desc: 'hungry. like your ghouls.' },
  { id: 'plague', name: 'plague hunter', sprite: 'plague', region: 1, kind: H, hp: 34, dmg: 5, period: .9, range: 34, speed: 14, gold: 5, souls: 5, corpse: .4, light: [255, 150, 60], desc: 'fire lances. burns corpses before you can raise them.' },
  { id: 'pacolyte', trait: 'warded', name: 'priest acolyte', sprite: 'pacolyte', region: 1, kind: HO, hp: 30, dmg: 5, period: 1.4, range: 12, speed: 15, holy: .5, heal: 4, gold: 4, souls: 5, corpse: .6, desc: 'club and catechism.' },
  { id: 'shieldman', trait: 'armored', name: 'shieldman', sprite: 'shieldman', region: 1, kind: H, hp: 70, dmg: 6, period: 1.3, range: 13, speed: 13, armor: .35, rangedResist: .5, gold: 6, souls: 6, corpse: .8, desc: 'kite shields turn arrows aside.' },
  // III. Greywall Barricades
  { id: 'xbow', name: 'greywall arbalester', sprite: 'xbow', region: 2, kind: H, hp: 26, dmg: 8, period: 1.9, range: 110, speed: 15, gold: 3, souls: 4, corpse: .6, desc: 'greywall arbalests. they reload behind stakes.' },
  { id: 'initiate', trait: 'armored', name: 'knight initiate', sprite: 'initiate', region: 2, kind: H, hp: 60, dmg: 8, period: 1.1, range: 13, speed: 16, armor: .25, gold: 5, souls: 5, corpse: .8, desc: 'young, armored, eager.' },
  { id: 'pikeman', trait: 'armored', name: 'pavise pikeman', sprite: 'pikeman', anim: 'pavise', region: 2, kind: H, hp: 70, dmg: 7, period: 1.4, range: 24, speed: 12, armor: .2, rangedResist: .6, gold: 5, souls: 5, corpse: .8, desc: 'a wall of wood and a long point.' },
  { id: 'heavy', trait: 'armored', name: 'heavy footman', sprite: 'heavy', region: 2, kind: H, hp: 160, dmg: 14, period: 1.8, range: 16, speed: 11, armor: .45, gold: 9, souls: 9, corpse: .9, desc: 'greatsword. full plate. slow.' },
  { id: 'templar', trait: 'warded', name: 'templar novice', sprite: 'templar', region: 2, kind: HO, hp: 80, dmg: 8, period: 1.2, range: 13, speed: 14, armor: .3, holy: .8, gold: 7, souls: 8, corpse: .7, desc: 'consecrated steel. built to unmake the dead.' },
  { id: 'captain', name: 'banner captain', sprite: 'captain', region: 2, kind: H, hp: 90, dmg: 9, period: 1.2, range: 13, speed: 14, armor: .25, aura: .3, gold: 10, souls: 10, corpse: .9, desc: 'where the banner stands, the living fight harder.' },
  { id: 'sapper', trait: 'swift', name: 'siege sapper', sprite: 'sapper', region: 2, kind: H, hp: 30, dmg: 9, period: 2.2, range: 120, speed: 16, lob: .7, gold: 4, souls: 4, corpse: .3, light: [255, 170, 80], desc: 'lobs lit bombs over the line.' },
];
export const BOSSES: EnemyDef[] = [
  { id: 'huntmaster', trait: 'swift', name: 'huntmaster brann', title: 'of the high pass', sprite: 'huntmaster', region: 0, kind: H, hp: 1000, dmg: 16, period: 1.4, range: 26, speed: 12, armor: .15, gold: 120, souls: 150, corpse: 1, boss: true, lv: 15, desc: 'calls the pack. every wolf answers.' },
  { id: 'aldren', trait: 'armored', name: 'sir aldren', title: 'the last guard', sprite: 'aldren', region: 0, kind: HO, hp: 2200, dmg: 28, period: 1.6, range: 30, speed: 10, armor: .3, holy: .5, gold: 300, souls: 400, corpse: 1, boss: true, lv: 30, light: [255, 200, 130], desc: 'the pass was his to hold. he held it once.' },
  { id: 'mire', trait: 'swarming', name: 'mother mire', title: 'queen of carrion', sprite: 'mire', region: 1, kind: H, hp: 1600, dmg: 14, period: 1.2, range: 40, speed: 9, gold: 400, souls: 500, corpse: 1, boss: true, lv: 45, desc: 'she brews the plague that taints your corpses.' },
  { id: 'lantern', trait: 'warded', name: 'the lantern priest', title: 'keeper of the flame', sprite: 'lantern', region: 1, kind: HO, hp: 2800, dmg: 22, period: 1.8, range: 90, speed: 8, holy: 1, heal: 30, gold: 800, souls: 1000, corpse: 1, boss: true, lv: 60, light: [255, 210, 140], desc: 'his lantern purifies. stand far from it.' },
  { id: 'exorcist', trait: 'warded', name: 'the sunlit exorcist', title: 'of greywall', sprite: 'exorcist', region: 2, kind: HO, hp: 2400, dmg: 26, period: 1.6, range: 100, speed: 9, holy: 1.2, gold: 1200, souls: 1500, corpse: 1, boss: true, lv: 75, light: [255, 220, 150], desc: 'a beam of noon in the dark.' },
  { id: 'hadrik', trait: 'armored', name: 'iron marshal hadrik', title: 'warden of greywall', sprite: 'hadrik', region: 2, kind: H, hp: 4200, dmg: 40, period: 1.7, range: 30, speed: 10, armor: .5, aura: .4, gold: 2500, souls: 3000, corpse: 1, boss: true, lv: 90, desc: 'the wall answers to him. so does every soldier on it.' },
];
export const ENEMY = Object.fromEntries([...ENEMIES, ...BOSSES].map(e => [e.id, e])) as Record<string, EnemyDef>;
