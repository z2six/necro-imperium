// Small helpers shared by the UI modules.
export const $ = (s: string) => document.querySelector(s) as HTMLElement;
export const RES_ICON: Record<string, string> = { gold: 'gold', souls: 'soul', corpses: 'corpse', bones: 'bone', essence: 'essence', shards: 'relic', sigils: 'crown', vials: 'blood', lore: 'scroll' };
export type Tab = 'legion' | 'crypt' | 'research' | 'relics' | 'rites' | 'throne' | 'codex' | 'shop';
export const TABS: Tab[] = ['legion', 'crypt', 'research', 'relics', 'rites', 'throne', 'codex', 'shop'];
