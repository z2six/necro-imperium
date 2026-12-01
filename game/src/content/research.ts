// Research tree.
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export interface ResearchDef { id: string; name: string; branch: string; time: number; cost: Cost; req?: string[]; gw?: number; permanent?: boolean; desc: string }
export const RESEARCH: ResearchDef[] = [
  { id: 'rote', name: 'rote incantations', branch: 'sorcery', time: 45, cost: { gold: 150 }, permanent: true, desc: 'unlocks auto-cast for spells.' },
  { id: 'graves', name: 'shallow graves', branch: 'corpsecraft', time: 90, cost: { gold: 300 }, desc: 'corpse drop chance +20%.' },
  { id: 'whet', name: 'bone whetstones', branch: 'gravecraft', time: 120, cost: { gold: 500, bones: 40 }, desc: 'skeleton damage +30%.' },
  { id: 'haste', name: 'grave haste', branch: 'corpsecraft', time: 150, cost: { gold: 800, bones: 60 }, req: ['graves'], desc: 'respawn time -25%.' },
  { id: 'lens', name: 'soul lens', branch: 'sorcery', time: 180, cost: { gold: 1200, essence: 4 }, req: ['rote'], desc: 'soul burst damage +60%, radius +25%.' },
  { id: 'rite', name: 'rite of succession', branch: 'dominion', time: 16 * 3600, cost: { gold: 2500, essence: 10 }, gw: 60, permanent: true, desc: 'sixteen hours of whispered rites bind the throne of night to you. needed once: then the throne can be built every reign. runs while you are away.' },
  { id: 'flesh', name: 'flesh binding', branch: 'fleshcraft', time: 240, cost: { gold: 2500, essence: 6, vials: 3 }, gw: 10, desc: 'flesh units health +35%.' },
  { id: 'robbing', name: 'grave robbing', branch: 'corpsecraft', time: 240, cost: { gold: 3000 }, req: ['graves'], desc: 'gold from the living +30%.' },
  { id: 'massgrave', name: 'mass grave', branch: 'corpsecraft', time: 300, cost: { gold: 6000, bones: 300 }, req: ['haste'], desc: 'raise dead raises 3 more thralls.' },
  { id: 'wards', name: 'crypt wards', branch: 'gravecraft', time: 360, cost: { gold: 9000, bones: 500, essence: 8 }, desc: 'crypt hp +40% and it mends between waves.' },
  { id: 'ether', name: 'ether lattice', branch: 'spiritweaving', time: 420, cost: { gold: 1.5e4, essence: 15 }, gw: 15, desc: 'spirit damage +35%.' },
  { id: 'alchemy', name: 'soul alchemy', branch: 'sorcery', time: 480, cost: { gold: 2e4, essence: 12 }, req: ['lens'], desc: 'refining yields +40% essence.' },
  { id: 'bulwark', name: 'ossuary bulwark', branch: 'gravecraft', time: 540, cost: { gold: 4e4, bones: 1500 }, req: ['wards'], desc: 'bone wall lasts 5s longer and is 60% tougher.' },
  { id: 'doctrine', name: 'legion doctrine', branch: 'dominion', time: 900, cost: { gold: 8e4, bones: 2500, essence: 25 }, gw: 30, desc: 'legion capacity +6.' },
  { id: 'miasma', name: 'miasma', branch: 'fleshcraft', time: 720, cost: { gold: 1.2e5, essence: 30, vials: 15 }, req: ['flesh'], desc: 'plague cloud and poison damage +70%.' },
  { id: 'dreaming', name: 'the dreaming dead', branch: 'dominion', time: 1200, cost: { gold: 2e5, essence: 40, lore: 5 }, gw: 30, permanent: true, desc: 'offline efficiency 60% → 80%, offline cap +2h. permanent.' },
  { id: 'cartography', name: 'cartography of ruin', branch: 'dominion', time: 1200, cost: { gold: 3e5, essence: 50, lore: 8 }, gw: 35, permanent: true, desc: 'expeditions 20% faster and +25% rewards. permanent.' },
  { id: 'relicstudy', name: 'relic studies', branch: 'relic studies', time: 1500, cost: { gold: 5e5, essence: 60, lore: 12 }, gw: 40, permanent: true, desc: 'relic effects +20%, more shards. permanent.' },
  { id: 'oldtongue', name: 'the old tongue', branch: 'ancient dominion', time: 900, cost: { gold: 5e4, lore: 6 }, gw: 20, permanent: true, desc: 'research 15% faster. paid in dark knowledge. permanent.' },
  { id: 'sovereign', name: 'sovereign memory', branch: 'ancient dominion', time: 2400, cost: { gold: 2e5, lore: 15 }, gw: 45, permanent: true, desc: 'tithes from held regions +25%. paid in dark knowledge. permanent.' },
  { id: 'marrow', name: 'marrow forging', branch: 'gravecraft', time: 1800, cost: { gold: 1.5e6, bones: 2e4, essence: 90 }, req: ['whet'], gw: 50, desc: 'skeleton health +50%, damage +25%.' },
  { id: 'veil', name: 'veil walking', branch: 'spiritweaving', time: 2400, cost: { gold: 4e6, essence: 140 }, req: ['ether'], gw: 55, desc: 'spirits evade +10% more and deal +30% damage.' },
  { id: 'stitch', name: 'master stitching', branch: 'fleshcraft', time: 3000, cost: { gold: 1e7, bones: 6e4, essence: 200, vials: 60 }, req: ['miasma'], gw: 65, desc: 'flesh and elite units +40% health and damage.' },
];
export const RESEARCH_BY = Object.fromEntries(RESEARCH.map(r => [r.id, r])) as Record<string, ResearchDef>;
