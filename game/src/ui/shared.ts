// Small helpers shared by the UI modules.
export const $ = (s: string) => document.querySelector(s) as HTMLElement;
export const RES_ICON: Record<string, string> = { gold: 'gold', souls: 'soul', corpses: 'corpse', bones: 'bone', essence: 'essence', shards: 'relic', sigils: 'crown', vials: 'blood', lore: 'scroll' };
export type Tab = 'legion' | 'crypt' | 'rites' | 'codex' | 'shop';
export const TABS: Tab[] = ['legion', 'crypt', 'rites', 'codex', 'shop'];
/** structures built inside a hall instead of the crypt tab (ui/halls.ts) */
export const HALL_STRUCTS = ['library', 'reliquary', 'throne'];
