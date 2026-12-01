# Art inventory: what the art pipeline still has to make (2026-12-01)

The list to take into the art pipeline thread. It covers battle stages and the living (enemies and bosses). The undead legion is done: all 13 units × 3 forms are designed, animated and in the game since 0.16.0. Sources: the stage concepts doc ("Necro Imperium battle stages: region and stage concepts", https://claude.ai/artifact/XPGrxYkMUDiYB5zqzC7ves), `docs/WORLD.md`, `docs/ENTITIES.md` and the game content in 0.15.4.

**Alpha** means regions 1–3 (Frostgrave Pass, Ashen Hamlet, Greywall Barricades), which are the regions playable today. **Later** means regions 4–8.

---

## 1. Battle stages

Every stage follows the rules in the stage concepts doc: one shared camera, a clear lane (y 366–460), foes entering at the right out of a named opening, the crypt owning the left edge, an emissive map, and weather drawn live by the game.

### Alpha: 9 backdrops, 1 done, 1 waiting for the game, 7 to make

| # | Backdrop | Waves | Place (from the concepts doc) | Foes come out of | State |
|---|---|---|---|---|---|
| 1 | `bg_frost` | 1–12 | Frostgrave: the gate village (inn, chapel, cottages, gatehouse), moonlit | the gatehouse arch | **done, in game** (0.15.1; v2 with live layers and the Glimpse peek in 0.16.1–0.16.2) |
| 2 | `bg_frost_1` | 13–24 | Frostgrave: the frozen gorge bridge | a tunnel in the rock | **rendered**, not in the game yet (Main Dev to integrate) |
| 3 | `bg_frost_2` | 25+ | Frostgrave: the last guard's tower on a frozen lake shore, beacon burning | the tower door, down a stair onto the ice | **to make** |
| 4 | `bg_ash` | 1–12 | Ashen Hamlet: the burning farmstead (barn on fire, windmill, wheat fields), rain | the farmyard gate | **to make** |
| 5 | `bg_ash_1` | 13–24 | Ashen Hamlet: Mother Mire's bog (stilt hut, boardwalk, dead willows) | the reeds where the boardwalk bends | **to make** |
| 6 | `bg_ash_2` | 25+ | Ashen Hamlet: the lantern chapel and churchyard | the chapel's open doors | **to make** |
| 7 | `bg_eclipse` | 1–12 | Greywall: the barricade field before the torn wall, crimson eclipse | a gap in the palisade | **to make** |
| 8 | `bg_eclipse_1` | 13–24 | Greywall: the sappers' trench at the wall's foot | a timbered mine entrance | **to make** |
| 9 | `bg_eclipse_2` | 25+ | Greywall: Hadrik's keep, inner court and grand stair | the keep's great door | **to make** |

Changes from what the game shows today (proposed in the concepts doc): the farmstead replaces the burning street, the sappers' trench replaces the rampart, and the tower moves to a frozen lake shore. The concepts doc gives each stage's look, lane, light and signature details.

### Later: 21 backdrops (regions 4–8)

| Region | Waves 1–12 | Waves 13–24 | Waves 25+ |
|---|---|---|---|
| 4. Blackfen Marsh | the drowned causeway | the plague hospice | the sunken shrine |
| 5. Sunspire Watch | the cliff road | the beacon plateau | the high spire |
| 6. Iron March | the war camp | the foundry | the siege park |
| 7. Cathedral of Dawn | the pilgrims' stair | the cloister | the rose window |
| 8a. Aurelgard, outer walls | the lantern bridge | the harbour gate | the battlements |
| 8b. Aurelgard, lower city | the market square | the rooftops | the arena |
| 8c. Aurelgard, palace | the palace gardens | the great gallery | the throne room |

That is 21 for regions 4–7 and Aurelgard's three stages (9 of them Aurelgard).

### Stage extras that ride on the backdrops
- **Glimpses (CONCEPT §18b):** each region needs a pool of Glimpse scenes: a tiny animated actor in a door, window or similar spot, with a closed state matching the backdrop, a tap box saved in the stage JSON, and a Keepsake drop sprite and icon. For the alpha, at least one per region. Frostgrave's (the innkeeper startled at the door) plays in game since 0.16.1; Ashen Hamlet and Greywall have none yet.
- **Crypt-ground props:** braziers, banner, palisade, bone piles, skull crown, chapel, reliquary, soul well, throne, graves and standing stones are still old sprites next to the new crypt.

---

## 2. The living: enemies and bosses

No enemy or boss has a pipeline design yet. Everything in the game uses the old code-drawn sprites (pose warps of one painting). The undead's format applies: idle, walk, attack with a hit frame, death and spawn as needed, per `docs/ANIMATION_SPEC.md`. Enemies face left. Every ranged enemy gets a projectile that matches the weapon drawn on it, as with the undead archers.

The trait column is from CONCEPT §12 and `ENTITIES.md` §3. A trait should read in the silhouette: armored ones look heavy, swift ones look light and fast, warded ones carry visible holy protection, and swarming ones look cheap and plentiful.

### Alpha: 27 to redesign (in the game today)

**Region 1: Frostgrave Pass**

| Enemy | Sprite key | What it does | Trait | Projectile / effect |
|---|---|---|---|---|
| Militia Recruit | `recruit` | weakest foe, melee | Swarming | |
| Torchbearer | `torchbearer` | melee, fire hurts flesh units, carries light | Swarming | torch light |
| Tracker Wolf | `wolf` | fast beast (four-legged) | Swift | |
| Pass Warden | `warden` | crossbow from behind the line | — | crossbow bolt |
| Snow Ranger | `ranger` | longbow archer | Swift | arrow |
| Holy Sister | `sister` | ranged, heals the living, burns the dead | Warded | holy light / heal |
| Frost Paladin | `paladin` | heavy holy knight, melee | Armored | |
| **Huntmaster Brann** (mid boss) | `huntmaster` | calls the wolf pack | Swift | |
| **Sir Aldren, the Last Guard** (region boss) | `aldren` | the pass's last knight | Armored | |

**Region 2: Ashen Hamlet**

| Enemy | Sprite key | What it does | Trait | Projectile / effect |
|---|---|---|---|---|
| Torch Farmer | `farmer` | angry villager, melee | Swarming | torch light |
| Village Guard | `vguard` | stubborn militia, melee | — | |
| Archer Scout | `scout` | quick bowman | Swift | arrow |
| War Hound | `hound` | beast (four-legged) | Swift | |
| Plague Hunter | `plague` | short-range fire lance, burns corpses | — | fire jet |
| Priest Acolyte | `pacolyte` | club, heals | Warded | heal |
| Shieldman | `shieldman` | kite shield turns arrows | Armored | |
| **Mother Mire, Queen of Carrion** (mid boss) | `mire` | bog witch, plague brewer | Swarming | |
| **The Lantern Priest** (region boss) | `lantern` | his lantern purifies | Warded | holy lantern light |

**Region 3: Greywall Barricades**

| Enemy | Sprite key | What it does | Trait | Projectile / effect |
|---|---|---|---|---|
| Greywall Arbalester (was Crossbowman) | `xbow` | heavy crossbow behind stakes | — | arbalest bolt |
| Knight Initiate | `initiate` | young armoured knight | Armored | |
| Pavise Pikeman | `pikeman` | pike behind a standing shield, reach | Armored | |
| Heavy Footman | `heavy` | greatsword, full plate, slow | Armored | |
| Templar Novice | `templar` | consecrated steel | Warded | |
| Banner Captain | `captain` | aura: the living fight harder | — | banner aura |
| Siege Sapper | `sapper` | runs in with a lit keg and explodes | Swift | keg blast |
| **The Sunlit Exorcist** (mid boss) | `exorcist` | holy beam | Warded | holy beam |
| **Iron Marshal Hadrik** (region boss) | `hadrik` | commands the wall, war hammer | Armored | |

Totals: 19 humans and 2 beasts, plus 6 bosses. Today many of them share one base drawing (`soldier()`, `peasant()`, `hound()`), which is part of why they look alike. The redesign should give each its own silhouette.

### Later: 45 (regions 4–8, no sprites at all)
34 regular enemies and 11 bosses, listed per region with traits in `ENTITIES.md` §3. Of these, Blackfen's Fen Lurker and Leech Swarm and Iron March's Forge Golem are not human, and the Stained-Glass Sentinel is a construct.

### Others (later)
- Elite adventurer squad (knight, ranger, cleric, mage) and the named Aurelgard Champions.
- Rival necromancer and his red-eyed undead entourage.
- Captured champions: undead versions of defeated named humans (for example a raised Sir Aldren).
- Relief army marker on the world map (about 12 px).

---

## 3. Suggested order
1. Integrate `bg_frost_1` (Main Dev, no art needed). The 39 undead forms are already in since 0.16.0.
2. `bg_frost_2`, so Frostgrave is complete in the new style.
3. The 9 Frostgrave enemies and bosses, so the first region is fully new: stage, legion and foes.
4. Ashen Hamlet's 3 backdrops and 9 enemies, then Greywall's.
5. One Glimpse per alpha region.
6. Crypt-ground props.
