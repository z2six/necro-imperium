/** the drawn forms of each undead unit, from the art pipeline: [A, B, C]. A is the base unit for now (owner 2026-11-30);
 *  B and C are variants for a later upgrade path (MGDD §07b, C:\Programming\NecroImperium\docs) and can be previewed from the dev menu. */
export const FORMS: Record<string, [string, string, string]> = {
  thrall: ['scrapper', 'shrouded', 'gravedigger'],
  warrior: ['legionnaire', 'fallen_knight', 'reaver'],
  archer: ['longbowman', 'crossbowman', 'spine_bow'],
  spearman: ['pikeman', 'halberdier', 'bone_lancer'],
  boneguard: ['shield_wall', 'coffin_bearer', 'ossuary_guard'],
  rotting: ['shambler', 'hanged_man', 'fallen_soldier'],
  hulk: ['butcher', 'abomination', 'tombstone_brute'],
  ghoul: ['grave_hound', 'crawler', 'leashed_hunter'],
  bileghoul: ['bloated', 'spitter', 'bile_bearer'],
  wisp: ['soul_flame', 'skull_lantern', 'lost_soul'],
  wraith: ['reaper', 'banshee', 'lantern_bearer'],
  acolyte: ['novice', 'censer_bearer', 'masked_cultist'],
  gravepriest: ['high_priest', 'bone_bishop', 'bell_keeper'],
};
