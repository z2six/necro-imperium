// World regions, in order. Each region has WAVES_PER_REGION waves and ends in a boss.
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export interface RegionDef {
  id: string; name: string; bg: string; weather: 'snow' | 'ash' | 'embers';
  pool: string[]; midBoss: string; boss: string;
  /** boss waves when they differ from the default (midBoss at 15, boss at 30); wave -> enemy id */
  bossAt?: Record<number, string>;
  /** elite waves: a pool enemy, much stronger, with the boss bar and an elite tint; drops the first relic (UNLOCK_PLAN v3) */
  eliteAt?: Record<number, string>;
  /** wave size multiplier for the campaign waves (Balance: Frostgrave about 2 so a wave lasts ~58 s) */
  waveSize?: number;
  /** multiplier on the 0.7–1.5 s gap between spawns in campaign waves (Balance: Frostgrave 2.5) */
  spawnGap?: number;
  grade: { lift: [number, number, number]; gain: [number, number, number]; sat: number; fog: [number, number, number]; light: [number, number, number] };
  desc: string;
  /** title the necromancer takes on conquest */
  title: string;
  /** reign bonus while the region is held, and per level of its eternal crypt */
  tithe: { stat: 'souls' | 'corpse' | 'dmg'; held: number; perCrypt: number; label: string };
  /** the land's own rule, active from the third reign (the villagers fortified what they took back twice) */
  rule: RegionRule;
  /** relief armies: hours for the crown to retake the whole region, 5 waves per arrival (0 = never). WORLD.md */
  relief: number;
}
export interface RegionRule {
  name: string; desc: string;
  speed?: number;      // movement, both sides
  range?: number;      // ranged reach, both sides
  legionHp?: number; legionDmg?: number; meleeDmg?: number;
  foeHeal?: number;    // enemy healing
}
/** region rules start in this reign (1 = first reign) */
export const RULES_FROM_REIGN = 3;
/** eternal crypts (survive succession) unlock after this many successions */
export const ETERNAL_AFTER = 2;  // MGDD change approved by the owner 2026-12-02 (was 4)
export const CRYPT_MAX = 10;
export const cryptCost = (lvl: number) => Math.ceil(25 * Math.pow(lvl + 1, 1.5));
export const WAVES_PER_REGION = 30;
export const REGIONS: RegionDef[] = [
  { id: 'frost', name: 'frostgrave pass', bg: 'frost', weather: 'snow', pool: ['recruit', 'torchbearer', 'wolf', 'warden', 'ranger', 'sister', 'paladin'],
    midBoss: 'huntmaster', boss: 'aldren', bossAt: { 20: 'huntmaster', 30: 'aldren' }, eliteAt: { 10: 'warden' }, waveSize: 2, spawnGap: 2.8, grade: { lift: [0.02, 0.025, 0.035], gain: [0.98, 1.0, 1.04], sat: .9, fog: [196, 204, 214], light: [120, 255, 210] },
    desc: 'the high pass where the kingdom buried its dead in snow.',
    title: 'warden of the frozen dead',
    tithe: { stat: 'souls', held: .10, perCrypt: .04, label: 'souls' },
    rule: { name: 'deep snow', desc: 'everyone moves 20% slower. the cold keeps your dead whole: legion health +10%.', speed: .8, legionHp: 1.1 }, relief: 0 },
  { id: 'ash', name: 'ashen hamlet', bg: 'ash', weather: 'ash', pool: ['farmer', 'vguard', 'scout', 'hound', 'plague', 'pacolyte', 'shieldman'],
    midBoss: 'mire', boss: 'lantern', grade: { lift: [0.03, 0.02, 0.015], gain: [1.05, .98, .92], sat: .85, fog: [70, 54, 44], light: [255, 150, 70] },
    desc: 'a hamlet set alight to keep you out. it did not.',
    title: 'lord of cinders',
    tithe: { stat: 'corpse', held: .15, perCrypt: .05, label: 'corpses' },
    rule: { name: 'choking smoke', desc: 'ranged attacks on both sides reach 20% less far. in the smoke, melee hits 10% harder.', range: .8, meleeDmg: 1.1 }, relief: 240 },
  { id: 'eclipse', name: 'greywall barricades', bg: 'eclipse', weather: 'embers', pool: ['xbow', 'initiate', 'pikeman', 'heavy', 'templar', 'captain', 'sapper'],
    midBoss: 'exorcist', boss: 'hadrik', grade: { lift: [0.03, 0.015, 0.02], gain: [1.04, .96, .98], sat: .85, fog: [74, 44, 48], light: [255, 110, 100] },
    desc: 'the kingdom\'s last wall, under a crimson eclipse.',
    title: 'breaker of the wall',
    tithe: { stat: 'dmg', held: .05, perCrypt: .03, label: 'legion damage' },
    rule: { name: 'crimson eclipse', desc: 'enemy priests heal 50% more. the dark sky feeds your legion: damage +10%.', foeHeal: 1.5, legionDmg: 1.1 }, relief: 150 },
];
