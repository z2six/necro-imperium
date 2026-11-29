// World regions, in order. Each region has WAVES_PER_REGION waves and ends in a boss.
import type { Res, Cost, Family, Role, SpellId, Slot, Rarity, AdPlacement } from './types';

export interface RegionDef {
  id: string; name: string; bg: string; weather: 'snow' | 'ash' | 'embers';
  pool: string[]; midBoss: string; boss: string;
  grade: { lift: [number, number, number]; gain: [number, number, number]; sat: number; fog: [number, number, number]; light: [number, number, number] };
  desc: string;
}
export const WAVES_PER_REGION = 30;
export const REGIONS: RegionDef[] = [
  { id: 'frost', name: 'frostgrave pass', bg: 'frost', weather: 'snow', pool: ['recruit', 'torchbearer', 'wolf', 'warden', 'ranger', 'sister', 'paladin'],
    midBoss: 'huntmaster', boss: 'aldren', grade: { lift: [0.02, 0.025, 0.035], gain: [0.98, 1.0, 1.04], sat: .9, fog: [196, 204, 214], light: [120, 255, 210] },
    desc: 'the high pass where the kingdom buried its dead in snow.' },
  { id: 'ash', name: 'ashen hamlet', bg: 'ash', weather: 'ash', pool: ['farmer', 'vguard', 'scout', 'hound', 'plague', 'pacolyte', 'shieldman'],
    midBoss: 'mire', boss: 'lantern', grade: { lift: [0.03, 0.02, 0.015], gain: [1.05, .98, .92], sat: .85, fog: [70, 54, 44], light: [255, 150, 70] },
    desc: 'a hamlet set alight to keep you out. it did not.' },
  { id: 'eclipse', name: 'greywall barricades', bg: 'eclipse', weather: 'embers', pool: ['xbow', 'initiate', 'pikeman', 'heavy', 'templar', 'captain', 'sapper'],
    midBoss: 'exorcist', boss: 'hadrik', grade: { lift: [0.03, 0.015, 0.02], gain: [1.04, .96, .98], sat: .85, fog: [74, 44, 48], light: [255, 110, 100] },
    desc: 'the kingdom\'s last wall, under a crimson eclipse.' },
];
