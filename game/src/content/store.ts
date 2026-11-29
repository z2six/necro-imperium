// Store products (Google Play one-time products) and rewarded ad placements.
// A new product needs: an entry here, the same product ID created in Play Console (IDs can never be reused),
// and its perk wired in core/game.ts grantEntitlement / core/mods.ts.
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export interface ProductDef { id: string; sku: string; name: string; kind: 'supporter' | 'bundle' | 'cosmetic'; price: string; desc: string; perks: string[] }
export const PRODUCTS: ProductDef[] = [
  { id: 'patronage', sku: 'ni_imperial_patronage', name: 'imperial patronage', kind: 'supporter', price: '€4.99', desc: 'a one-time thank you that makes the dark a little more comfortable.',
    perks: ['claim every rewarded bonus without a video', '+2h offline cap', '+1 expedition slot', 'jade throne crypt theme and imperial crest'] },
  { id: 'coffin', sku: 'ni_founders_coffin', name: "founder's coffin", kind: 'bundle', price: '€2.99', desc: 'a fixed, transparent starter bundle. once per account.',
    perks: ['1 epic relic: vial of ancient blood', '30 relic shards', '60 essence', '400 corpses'] },
  { id: 'moonlit', sku: 'ni_theme_moonlit', name: 'moonlit crypt theme', kind: 'cosmetic', price: '€1.99', desc: 'cold violet runes for your crypt and summoning circle.', perks: ['cosmetic only'] },
  { id: 'spectral', sku: 'ni_vfx_spectral', name: 'spectral spell effects', kind: 'cosmetic', price: '€1.99', desc: 'your spells burn violet instead of jade.', perks: ['cosmetic only'] },
];
export const PRODUCT = Object.fromEntries(PRODUCTS.map(p => [p.id, p])) as Record<string, ProductDef>;

export const AD_LIMITS: Record<AdPlacement, number> = { offline2x: 3, surge: 3, hasten: 3, chest: 1 };
