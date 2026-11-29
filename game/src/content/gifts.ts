// Gift-code rewards (studio console → Gift codes → POST /v1/codes/redeem). The studio types the reward string when it
// creates a code; the game only grants strings it understands. Agreed list (hand this to the studio):
//   theme_moonlit · vfx_spectral                 cosmetic unlocks (same items as the store cosmetics)
//   shards_<1-500> · essence_<1-2000> · corpses_<1-5000> · bones_<1-5000>
//   chest_<1-5>                                  that many dark chests at the player's current wave
//   surge_<5-240>                                minutes of soul surge
// Never prestige currency (sigils) or the supporter pack: concept §32.
export type GiftReward =
  | { kind: 'ent'; id: 'moonlit' | 'spectral' }
  | { kind: 'res'; res: 'shards' | 'essence' | 'corpses' | 'bones'; n: number }
  | { kind: 'chest'; n: number }
  | { kind: 'surge'; minutes: number };

const RES_MAX = { shards: 500, essence: 2000, corpses: 5000, bones: 5000 } as const;

export function parseGift(reward: string): GiftReward | null {
  const r = String(reward ?? '').trim().toLowerCase();
  if (r === 'theme_moonlit') return { kind: 'ent', id: 'moonlit' };
  if (r === 'vfx_spectral') return { kind: 'ent', id: 'spectral' };
  const m = /^([a-z]+)_(\d{1,4})$/.exec(r); if (!m) return null;
  const n = Number(m[2]);
  if (m[1] in RES_MAX) { const k = m[1] as keyof typeof RES_MAX; return n >= 1 && n <= RES_MAX[k] ? { kind: 'res', res: k, n } : null; }
  if (m[1] === 'chest') return n >= 1 && n <= 5 ? { kind: 'chest', n } : null;
  if (m[1] === 'surge') return n >= 5 && n <= 240 ? { kind: 'surge', minutes: n } : null;
  return null;
}

/** player-facing text for a reward */
export function giftText(g: GiftReward) {
  return g.kind === 'ent' ? (g.id === 'moonlit' ? 'moonlit crypt theme' : 'spectral spell effects')
    : g.kind === 'res' ? `${g.n} ${g.res}` : g.kind === 'chest' ? `${g.n} dark chest${g.n > 1 ? 's' : ''}` : `${g.minutes} minutes of soul surge`;
}

/** normalise what the player typed: any case, with or without dashes or spaces */
export function normCode(s: string) { return s.toUpperCase().replace(/[^A-Z0-9]/g, ''); }
