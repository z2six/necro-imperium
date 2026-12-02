// Shared content types.
export type Res = 'gold' | 'souls' | 'corpses' | 'bones' | 'essence' | 'shards' | 'sigils' | 'vials' | 'lore';
export type Cost = Partial<Record<Res, number>>;
export type Family = 'skeleton' | 'flesh' | 'spirit' | 'specialist' | 'elite';
export type Role = 'melee' | 'ranged' | 'caster' | 'support';
export type SpellId = 'raise' | 'burst' | 'wall' | 'plague' | 'drain';
export type Slot = 'crown' | 'focus' | 'banner' | 'phylactery' | 'sigil' | 'trophy';
export type Rarity = 'common' | 'uncommon' | 'rare' | 'epic' | 'legendary';
export type AdPlacement = 'offline2x' | 'surge' | 'hasten' | 'chest';
