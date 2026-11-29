// Relics: slot, rarity, stat and drop source.
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export const SLOTS: Slot[] = ['crown', 'focus', 'banner', 'phylactery', 'sigil', 'trophy'];
export interface RelicDef { id: string; name: string; slot: Slot; rarity: Rarity; base: number; per: number; stat: string; desc: string; source?: string }
export const RELICS: RelicDef[] = [
  { id: 'hollowcrown', name: 'crown of the hollow king', slot: 'crown', rarity: 'rare', stat: 'dmg', base: .12, per: .04, desc: 'legion damage +{v}%.' },
  { id: 'frostcrown', name: 'rime circlet', slot: 'crown', rarity: 'epic', stat: 'slow', base: .1, per: .02, desc: 'the living move {v}% slower.', source: 'aldren' },
  { id: 'lens', name: 'grave-glass lens', slot: 'focus', rarity: 'uncommon', stat: 'spell', base: .2, per: .06, desc: 'spell damage +{v}%.' },
  { id: 'lantern', name: 'lantern of the unshriven', slot: 'focus', rarity: 'epic', stat: 'spiritsplash', base: .3, per: .08, desc: 'spirits burn nearby foes for {v}% of their hits.', source: 'lantern' },
  { id: 'skull', name: 'whispering skull', slot: 'focus', rarity: 'uncommon', stat: 'necro', base: .4, per: .1, desc: 'necromancer bolt damage +{v}%.' },
  { id: 'march', name: 'banner of the fallen march', slot: 'banner', rarity: 'rare', stat: 'haste', base: .1, per: .03, desc: 'legion attack speed +{v}%.' },
  { id: 'rotbanner', name: 'carrion standard', slot: 'banner', rarity: 'rare', stat: 'fleshsteal', base: .08, per: .02, desc: 'flesh units lifesteal +{v}%.', source: 'mire' },
  { id: 'ashphyl', name: 'phylactery of ash', slot: 'phylactery', rarity: 'rare', stat: 'crypt', base: .25, per: .08, desc: 'crypt hp +{v}%.' },
  { id: 'bloodvial', name: 'vial of ancient blood', slot: 'phylactery', rarity: 'epic', stat: 'hp', base: .15, per: .04, desc: 'legion health +{v}%.' },
  { id: 'scepter', name: 'bone scepter of crowding', slot: 'sigil', rarity: 'epic', stat: 'crowding', base: 1, per: 0, desc: 'skeletons cost 1 less capacity (min 1). levels add +{v2}% skeleton hp.', source: 'hadrik' },
  { id: 'greed', name: 'sigil of the hungry dark', slot: 'sigil', rarity: 'uncommon', stat: 'souls', base: .15, per: .05, desc: 'souls +{v}%.' },
  { id: 'fang', name: "huntmaster's fang", slot: 'trophy', rarity: 'rare', stat: 'beast', base: .3, per: .08, desc: 'damage vs beasts +{v}%, beasts always leave corpses.', source: 'huntmaster' },
  { id: 'helm', name: "aldren's broken helm", slot: 'trophy', rarity: 'legendary', stat: 'boss', base: .25, per: .06, desc: 'damage vs bosses +{v}%.', source: 'aldren' },
  { id: 'censer', name: "exorcist's censer", slot: 'trophy', rarity: 'epic', stat: 'holyres', base: .25, per: .04, desc: 'holy damage taken -{v}%.', source: 'exorcist' },
];
export const RELIC = Object.fromEntries(RELICS.map(r => [r.id, r])) as Record<string, RelicDef>;
export const RARITY_COLOR: Record<Rarity, string> = { common: '#9aa2ae', uncommon: '#b8d8c8', rare: '#8ad0ff', epic: '#c8a8ff', legendary: '#ffbe6e' };
