# Adding content

Everything the player can meet lives in this folder, one file per kind. The game reads it through `index.ts`.
`npm run check:content` (also run by every build) catches broken references before they reach a phone.

| To add | Edit | Also needed |
| --- | --- | --- |
| Undead unit | `units.ts` | Sprite + animation frames in `art/game_assets.py`, then `npm run assets` |
| Enemy | `enemies.ts` (set `region`) | Sprite in `art/game_assets.py`; add its id to a region `pool` in `regions.ts` |
| Boss | `enemies.ts` → `BOSSES` | Sprite; set it as `midBoss` or `boss` of a region |
| Region | `regions.ts` (append, order matters) | Background `bg_<id>.png` + emissive in `art/`, enemies and bosses above |
| Research | `research.ts` | Its effect in `core/mods.ts` (look for `R.<id>`) |
| Relic | `relics.ts` | Its `stat` handled in `core/mods.ts`; optional `source` = a boss, expedition or region id |
| Expedition | `expeditions.ts` | Nothing else |
| Throne sigil | `sigils.ts` | Its effect in `core/mods.ts` (`sg('<id>')`) |
| Store product | `store.ts` | Same product ID created in Play Console (IDs can't be reused); perk in `core/game.ts` `grantEntitlement` / `core/mods.ts` |
| Rewarded ad placement | `store.ts` `AdPlacement` + `AD_LIMITS` | An AdMob rewarded unit; its ID in `android/build.gradle` and `Ads.java` |

Values the studio may want to tune without an update (ad caps, chest and offline multipliers, surge length,
event toggles, a banner) are read from Firebase Remote Config via `core/live.ts`; the numbers here are the fallback.
