# Necro Imperium: entity list

Every character the game needs: the player, the summons (the legion), the enemies of each region and their bosses, and the few others. Sources: `docs/CONCEPT.md` (unit families §07, regions §11, factions §12, bosses §13), `docs/WORLD.md` (the 8 regions up to Aurelgard) and the content already in the game (`game/src/content/units.ts`, `enemies.ts`).

**Status:** **In game** means it is in 0.17.0, with a sprite and stats. **Planned** means it is in the design but not built yet.

**Looks are not described here (owner, 2026-12-01).** Earlier versions gave every entity a written appearance. The art pipeline (`art-pipeline-3d/`) did not follow those descriptions, and its designs are now the reference for how things look. This list keeps what each entity *is* and *does*; for the look, see the pipeline's sheets (`art-pipeline-3d/undead-units/`, `unit-anim/`, `stages/`). New entities get their look in the art pipeline, not here.

**Related systems:** unit forms A/B/C and the Catacombs (CONCEPT §07b), enemy traits (§12 and section 3 below), Glimpses (§18b and section 4 below).

## Art rules for every entity
Where the pipeline's renders differ from these rules (for example the legion's soul-cyan eyes and plum accents instead of jade), the renders win.
- **Camera.** A side view seen from a little above, the same as the built stages. Feet stand on the lane, y 366–460, and sprites scale from 90% at the back of the lane to 108% at the front.
- **Facing.** The undead face right (they march toward the foe), and the living face left.
- **Colour language.** The undead are bone, ash and bruised flesh, with **jade/teal** glow for necromancy (eyes, runes, soul fire). The living wear warm cloth, steel and leather, with **amber/gold** for holy power. Every region gives its enemies one accent: frost blue, ember orange, crimson, marsh green, dawn gold, iron grey, stained-glass white and gold, royal blue and gold.
- **Readability.** Make the silhouette first. Each entity must be recognisable as a black shape at its game size.
- **Sizes today (px, w×h).**
  - Small units are about 38×42.
  - Big units (hulk) are about 64×58.
  - Bosses are 56–72 wide and 60–74 tall.
  - The necromancer is 52×60.
  - The crypt is 150×170.
- **Animation sets.**
  - Walkers have legs that animate separately from the body.
  - Quadrupeds use 4 legs.
  - Floaters (spirits) bob.
  - Casters have 10 frames: idle 0–1, walk 2–5, windup 6, strike 7, follow-through 8, recover 9.
  - Everything that dies leaves a corpse, which is the same sprite lying down.

---

## 1. The player

| Name | Status | What it is |
|---|---|---|
| **The Necromancer** | In game (pipeline sprite, animated, 0.15.4) | You. Stands on the summoning circle in front of the crypt, raises the dead and casts the spells: raise, soul burst, bone wall, plague. |
| Necromancer, moonlit (cosmetic) | In game, as a colour filter | A paid cosmetic recolour. It should get its own drawn version instead of a hue filter. |
| Necromancer, spectral (cosmetic) | In game, as a VFX colour | Spell effects in spectral colour. |

---

## 2. Summons (the legion)

### Unit forms: A, B and C (owner decisions, 2026-11-30)
Every undead unit has three designs from the art pipeline. **A is the base unit**; **B and C are variants** the player unlocks and picks once per unit in the Catacombs (CONCEPT §07b). Variants differ in role, not only in stats, and each counters different enemy traits (section 3). An Exhumation Writ resets a unit's pick.

All 39 forms below are designed and animated in the pipeline (idle, walk, attack with hit frame, death, spawn; casters also heal) in `art-pipeline-3d/unit-anim/`, in the format of `docs/ANIMATION_SPEC.md`. **All 39 are in the game since 0.16.0** (`content/forms.ts`), with per-unit projectile sprites: the A forms play as the base units, and B and C are a dev preview until the Catacombs let players pick them.

| Unit (sprite key) | A: base | B: variant | C: variant | Ranged projectiles |
|---|---|---|---|---|
| Skeleton Thrall (`thrall`) | Scrapper | Shrouded | Gravedigger | |
| Skeleton Warrior (`warrior`) | Legionnaire | Fallen knight | Reaver | |
| Bone Archer (`archer`) | Longbowman | Crossbowman | Spine bow | soul arrow, bone bolt, burning bone shard |
| Bone Spearman (`spearman`) | Pikeman | Halberdier | Bone lancer | |
| Bone Guard (`boneguard`) | Shield wall | Coffin bearer | Ossuary guard | |
| Rotting Corpse (`rotting`) | Shambler | Hanged man | Fallen soldier | |
| Ghoul (`ghoul`) | Grave hound | Crawler | Leashed hunter | |
| Bile Ghoul (`bileghoul`) | Bloated | Spitter | Bile bearer | |
| Corpse Hulk (`hulk`) | Butcher | Abomination | Tombstone brute | |
| Grave Wisp (`wisp`) | Soul flame | Skull lantern | Lost soul | soul flame, burning skull, soul spark |
| Wraith (`wraith`) | Reaper | Banshee | Lantern bearer | |
| Acolyte (`acolyte`) | Novice | Censer bearer | Masked cultist | soul flame, soul smoke, blood |
| Grave Priest (`gravepriest`) | High priest | Bone bishop | Bell keeper | soul orb, burning page, bell toll |

Still open for every unit: what role each B and C plays and which enemy traits it counters.

**Names (owner rule, 2026-12-01):** names already given to existing units and forms, in the art pipeline or anywhere else, win over names of planned entities; the planned entity is renamed or rethought. Renamed so far: Skeleton Legionnaire → **Bone Cohort**, Lost Soul → **Weeping Shade**, Banshee → **Dread Shade**, Soul Reaper → **Soul Harvester**, the elite Abomination → **the Amalgam**, and the Iron March enemy Shield Wall → **Iron Phalanx**.

The Greywall enemy Crossbowman (in game) is renamed **Greywall Arbalester**, since Crossbowman is the Bone Archer's B form; renamed in the game too (sprite key `xbow` stays).

**Roles of the B and C forms** are decided by the owner in the art pipeline thread, where each design is reviewed.

The tables below list the base units and the planned ones.

### Skeleton line: cheap, numerous, the frontline

| Name | Status | What it is |
|---|---|---|
| **Skeleton Thrall** | In game | The first and cheapest summon: weak bones that hold the line. |
| **Skeleton Warrior** | In game | The backbone of the legion. |
| **Bone Archer** | In game | Ranged. Shoots from behind the shield wall. |
| **Bone Spearman** | In game | Long reach. Strikes two foes in a line. |
| **Bone Guard** | In game | The tank: the living strike it first. |
| Bone Cohort | Planned | Disciplined line infantry for the late skeleton line. |
| Royal Skeleton | Planned | Elite skeleton raised from the king's own guard (late game, after Aurelgard). |

### Flesh line: durable, sustained, plague

| Name | Status | What it is |
|---|---|---|
| **Rotting Corpse** | In game | Slow and soft. Its touch festers (poison). |
| **Ghoul** | In game | Fast and starving. Heals by biting. |
| **Bile Ghoul** | In game | Bursts with caustic bile on every strike (splash). |
| **Corpse Hulk** | In game | Elite: stitched from a dozen soldiers, cleaves whole ranks. |
| Stitched Horror | Planned | A mid-tier flesh bruiser between the ghoul and the hulk. |
| Carrion Brute | Planned | Top flesh frontliner that eats corpses to heal. |

### Spirit line: fast, evasive, magical (ignores armour)

| Name | Status | What it is |
|---|---|---|
| **Grave Wisp** | In game | A stray soul. Its fire ignores armour (ranged magic). |
| **Wraith** | In game | A scything shade that swords pass through (evasion). |
| Weeping Shade | Planned | The cheapest spirit: a weak, numerous harasser. |
| Dread Shade | Planned | A spirit that frightens foes (fear and slow). |
| Soul Harvester | Planned | A heavy spirit that harvests extra souls on kills. |
| Shade Knight | Planned | An armoured spirit cavalier, the elite of the spirit line. |

### Specialists: support and casters

| Name | Status | What it is |
|---|---|---|
| **Acolyte** | In game | Heals cracked bone and rotten flesh alike. |
| **Grave Priest** | In game | Censer smoke makes the dead fight harder (aura, +legion damage). |
| Bone Scribe | Planned | Records the fallen: bonus corpses and reanimation chance. |
| Plague Alchemist | Planned | Throws plague flasks (poison clouds). Fits the planned plague lab. |
| Hex Weaver | Planned | Curses: armour shred and weakness on foes. |
| Death Channeler | Planned | Boosts spells and charges the necromancer's power. |

### Elite monstrosities: big impact, high capacity

| Name | Status | What it is |
|---|---|---|
| The Amalgam | Planned | A many-armed flesh giant (capacity 8). |
| Grave Colossus | Planned | A walking tomb: a giant made of grave stones and earth. |
| Bone Ballista Beast | Planned | Living siege engine: long-range bolts. |
| Crypt Behemoth | Planned | Late tank that shields the whole legion. |
| Bone Dragon | Planned | The ultimate summon (capacity 20). |
| Lich Marshal | Planned | Undead commander: buffs all units, casts on its own. |

### Swarm and utility summons (temporary, spawned by spells, relics or doctrines)

| Name | Status | What it is |
|---|---|---|
| Bats | Planned | Swarm that harasses ranged foes. |
| Scarab swarm | Planned | Ground swarm that eats armour. |
| Crawling hands | Planned | Grab and slow foes from the ground. |
| Tomb imps | Planned | Small fast skirmishers. |
| Plague rats | Planned | Spread poison on death (fits the rot doctrine). |
| Bone wall (spell) | In game | Barrier spell: columns of bone that block foes. |

### Captured champions (planned, concept "champion capture")
Defeated elite humans can be raised as unique named undead allies, each based on the living champion's sprite turned undead. Example: a raised **Sir Aldren**.

---

## 3. Enemies by region

The living, in 8 regions from the frozen pass up to the capital (`docs/WORLD.md`). Each region has its regular enemies, a mid boss (wave 15) and a region boss (wave 30).

**Art status:** every enemy and boss in regions 1–3 still uses the old code-drawn sprite (pose warps of one painting, see section 6). None has a pipeline design or animation yet, and regions 4–8 have no sprites at all.

### Enemy traits (owner decision, 2026-11-30; chosen instead of elements)
Enemies carry **traits** that come from the fiction, and unit variants (B/C) counter different traits. This replaces an elemental system.

| Trait | Meaning | Countered by |
|---|---|---|
| Armored | heavy plate, shields, thick hide | crushing hits and armour shred (piercing and light blades do less) |
| Swift | fast movers, chargers, beasts | reach and ranged units that hit before contact, and slows |
| Warded | holy protection against necromantic magic | mundane bone-and-flesh weapons and ward-breaking curses (spirit and caster magic does less) |
| Swarming | many weak foes at once | splash and cleave (single-target hits are wasted) |

Rules (decided 2026-12-01):
- **Every region can be beaten with any mix of variants.** The right counters make it noticeably easier and faster, never required.
- At release an enemy has **at most one trait**; some have none (—). Bosses have one. Two-trait elites are kept for later content.
- Each faction leans on one or two traits, so a region has a dominant answer but never only one: militia and peasants swarming; beasts, scouts and riders swift; soldiers, knights, dwarves and constructs armored; clergy, templars and holy orders warded; alchemists, plague hunters, archers and crews mostly none.
- Region profile: Frostgrave mixed (teaches all four), Ashen Hamlet swarming and swift, Greywall armored, Blackfen mostly none with armored beasts, Sunspire warded, Iron March armored, Cathedral warded, Aurelgard armored with swift and warded elites.
- Traits are shown on the enemy (icon) and in the bestiary, so the counter can be read.
- Sizes of the effects come from the balance pass.

### Region 1: Frostgrave Pass (snow, frost blue). In game.

| Name | What it is | Traits |
|---|---|---|
| Militia Recruit | Pressed villager, weakest foe. | Swarming |
| Torchbearer | Burns flesh units. | Swarming |
| Tracker Wolf | Fast beast bred to find graves. | Swift |
| Pass Warden | Crossbow from behind the line. | — |
| Snow Ranger | White-cloaked archer of the high pass. | Swift |
| Holy Sister | Heals the living, burns the dead. | Warded |
| Frost Paladin | Heavy armoured holy knight. | Armored |
| **Huntmaster Brann, of the High Pass** (mid boss) | Calls the wolf pack. | Swift |
| **Sir Aldren, the Last Guard** (region boss) | The pass's last knight. | Armored |

### Region 2: Ashen Hamlet (burning farms, ember orange). In game.

| Name | What it is | Traits |
|---|---|---|
| Torch Farmer | Angry villager. | Swarming |
| Village Guard | Stubborn militia. | — |
| Archer Scout | Quick bowman. | Swift |
| War Hound | Hungry beast. | Swift |
| Plague Hunter | Fire lance: burns corpses before you can raise them. | — |
| Priest Acolyte | Club and catechism. | Warded |
| Shieldman | Kite shields turn arrows. | Armored |
| **Mother Mire, Queen of Carrion** (mid boss) | Bog witch who brews the plague that taints your corpses. | Swarming |
| **The Lantern Priest, Keeper of the Flame** (region boss) | His lantern purifies: stand far from it. | Warded |

### Region 3: Greywall Barricades (the kingdom's wall, crimson eclipse). In game.

| Name | What it is | Traits |
|---|---|---|
| Greywall Arbalester | Greywall arbalest, reloads behind stakes. (Renamed from "Crossbowman", now the Bone Archer's B form; sprite key `xbow` unchanged.) | — |
| Knight Initiate | Young armoured knight. | Armored |
| Pavise Pikeman | A wall of wood and a long point. | Armored |
| Heavy Footman | Greatsword, full plate, slow. | Armored |
| Templar Novice | Consecrated steel built to unmake the dead. | Warded |
| Banner Captain | Where the banner stands, the living fight harder (aura). | — |
| Siege Sapper | Runs at your line with a lit keg. | Swift |
| **The Sunlit Exorcist, of Greywall** (mid boss) | A beam of noon in the dark. | Warded |
| **Iron Marshal Hadrik, Warden of Greywall** (region boss) | The wall answers to him. | Armored |

### Region 4: Blackfen Marsh (green fog, plague, beasts). Planned.

| Name | What it is | Traits |
|---|---|---|
| Bog Trapper | Lays nets that slow your units. | — |
| Plague Doctor | Burns corpses, poisons nearby undead. | — |
| Marsh Alchemist | Throws fire flasks (anti-flesh). | — |
| Fen Lurker | Beast: a giant amphibian that swallows small undead. | Armored |
| Leech Swarm | A crowd of small fast drainers. | Swarming |
| Stilt Hunter | Ranged harpoon from long legs. | — |
| Hospice Warden | Tough healer-guard of the plague hospice. | Armored |
| **The Drowned Abbess** (mid boss) | Keeper of the sunken shrine. Her rites stop corpses from rising. | Warded |
| **Master Corvin, Plague Chancellor** (region boss) | Runs the plague hospice. His cures are poison to the dead. | Warded |

### Region 5: Sunspire Watch (dawn cliffs, beacons, gold). Planned.

| Name | What it is | Traits |
|---|---|---|
| Beacon Keeper | Lights signal fires that call reinforcements. | — |
| Dawn Templar | Holy knight. | Warded |
| Purifier | Burns undead with holy fire. | Warded |
| Sun Priestess | Heals and blesses the living. | Warded |
| Cliff Lancer | Fast charge. | Swift |
| Sunspire Archer | Holy arrows. | — |
| Oathbound | Elite that cannot be slowed. | Armored |
| **High Beaconer Ysolde** (mid boss) | Commands the beacon chain. | Warded |
| **Seraphine, the High Spire** (region boss) | Living saint of the dawn. | Warded |

### Region 6: Iron March (war camps, forges, artillery). Planned.

| Name | What it is | Traits |
|---|---|---|
| Warband Brute | Heavy infantry with a two-handed axe. | — |
| Iron Phalanx | Advances in a block. (Renamed from "Shield Wall", which is now the Bone Guard's A form.) | Armored |
| Dwarven Breaker | Heavy armour, siege hammer, strong against bone. | Armored |
| Dwarven Engineer | Builds small turrets. | — |
| Cannon Crew | Artillery from behind the line. | — |
| Forge Golem | Slow iron construct. | Armored |
| Musketeer | Ranged volley, armour piercing. | — |
| **Forgemaster Thrain** (mid boss) | Dwarven forge lord. | Armored |
| **General Varka, the Iron March** (region boss) | Commands the siege park. | Armored |

### Region 7: Cathedral of Dawn (stained glass, candles, inquisition). Planned.

| Name | What it is | Traits |
|---|---|---|
| Inquisitor | Silences spells (anti-necromancer). | Warded |
| Choir Acolyte | Hymn that weakens undead nearby. | Warded |
| Reliquary Bearer | Carries a holy relic that heals the living. | Warded |
| Flagellant | Fanatic who grows stronger when hurt. | Swarming |
| Censer Knight | Holy smoke damage around him. | Armored |
| Stained-Glass Sentinel | Animated holy construct. | Warded |
| Exorcist Cardinal | Elite caster. | Warded |
| **The Grand Inquisitor** (mid boss) | Hunts necromancers by name. | Warded |
| **The Rose Saint** (region boss) | The cathedral's living relic. | Warded |

### Region 8: Aurelgard, the crown city (3 stages; royal blue and gold). Planned.

| Name | What it is | Traits |
|---|---|---|
| City Watchman | Common city defender. | Swarming |
| Royal Guard | Elite halberdier. | Armored |
| Royal Knight | Heavy cavalry. | Swift |
| Court Mage | Arcane caster (anti-spirit). | Warded |
| Champion | Named elite adventurer in a squad (the champion invasions). | one per hero (e.g. duelist Swift, giant Armored, monk Warded) |
| Siege Ballista Crew | City-wall artillery. | — |
| **Captain of the Gate** (stage 1 boss, outer walls) | Holds the outer walls. | Armored |
| **Lady Marchesse, Spymistress** (stage 2 boss, lower city) | Fights from the shadows of the lower city. | Swift |
| **King Aurel the Unbowed** (final boss, palace) | The king. The end of act I. | Armored |

---

## 4. Other entities

| Name | Status | What it is |
|---|---|---|
| Relief army (map marker) | Planned | The capital's reinforcements marching on the world map to retake regions. |
| Elite adventurer squad | Planned | Concept §12 "elite adventurers": a rare invasion of 3–4 heroes with high stats. |
| Rival necromancer | Planned (late) | Concept §12: an enemy necromancer who uses undead and curses against you. |
| The Crypt | In game (pipeline render with shadow, glow and portal, 0.15.1) | Your base. Enemies attack it. It grows with the Crypt Heart level. Its level-up props (braziers, banner, bone piles, skull crown) are still the old sprites. |
| Glimpse actors | Partial: Frostgrave's peek plays in game (0.16.1–0.16.2, visuals only); tap, zoom gate and Keepsakes not built | Tiny one-off scenes hidden in the battle backdrops. Each region draws one Glimpse from a pool; tapping it while zoomed in makes the actor drop a permanent **Keepsake**. First one, Frostgrave: a villager peeks out of a door, says "eep!" and drops a brass candle holder. Every region needs a pool of these actors, each with a short animation and a Keepsake item and icon. Pools and actors are not designed yet. |

---

## 5. Counts

| Group | In game | Planned | Total |
|---|---|---|---|
| Player | 1 | 0 (2 cosmetic redraws) | 1 |
| Summons | 13 + bone wall | 18 + 5 swarms | 36 + bone wall + champions |
| Enemies, regions 1–3 | 21 + 6 bosses | 0 | 27 |
| Enemies, regions 4–8 | 0 | 34 + 11 bosses | 45 |
| Others | crypt | 3 | 4 |

Each of the 13 summons also has two variant forms (B and C), so 39 summon designs exist in the art pipeline (section 2).

The names of planned enemies (regions 4–8) and bosses are proposals that follow the region table in `docs/WORLD.md`. Change any of them freely before art starts. Their looks will come from the art pipeline.

---

## 6. Current assets (0.17.0)

### What the art pipeline has replaced so far (2026-12-01)
| Asset | Pipeline state | In the game |
|---|---|---|
| The necromancer | designed and animated (idle, cast, hurt, death, spawn) | yes, 0.15.4 (`necromancer_anim`) |
| The crypt (with shadow, glow and portal) | rendered | yes, 0.15.1 |
| Frostgrave gate village (`bg_frost`, wide, moonlit) | rendered | yes, 0.15.1; v2 with live fire and lamp layers and particles in 0.16.1–0.16.2 |
| Frostgrave gorge bridge (`bg_frost_1`) | rendered (`art-pipeline-3d/stages/`) | no, the game still has the older version |
| The other 7 alpha backdrops (`frost_2`, `ash`, `ash_1`, `ash_2`, `eclipse`, `eclipse_1`, `eclipse_2`) | not rendered yet (30 stage concepts exist) | old built stages |
| 13 summons × 3 forms | designed and animated (`unit-anim/`) | yes, 0.16.0 (A live, B/C dev preview) |
| Enemies and bosses, regions 1–3 | nothing yet | old sprites |
| Crypt props, icons, swarms, spell VFX | nothing yet | old sprites |

The tables below describe the old code-drawn atlas, which is still what the game uses for everything not listed as "yes" above (the summon rows are kept for reference; the pipeline forms replaced them in 0.16.0).

Everything in the game is drawn by code: Python scripts in `art/` paint the sprites at their final pixel size, and `python3 art/game_assets.py game/public/assets` rebuilds the lot. There are no hand-drawn source files. The pipeline thread's new renders can replace these entries one by one: keep the sprite key, the size and the frame layout, and the game picks them up.

### Where the files are
| File | What it holds |
|---|---|
| `game/public/assets/atlas.png` | All characters, props and icons on one 2048-wide sheet (RGBA). |
| `game/public/assets/atlas_e.png` | The same sheet, emissive only: what glows (eyes, fire, runes). Added as light in the game. |
| `game/public/assets/atlas.json` | Where each sprite sits: `x, y, w, h` (one frame), `frames`, `anim`, `cx` (centre x), `foot` (y of the feet), `legs` (y where legs start), `enemy`. |
| `game/public/assets/bg_*.png`, `bg_*_e.png` | The 9 battle stages (520×480) and their glow maps. |
| `game/public/assets/fg_pine.png` | A foreground pine drawn over the battle. |
| `game/public/assets/worldmap.png` | The tall world map (180×2640). |
| `art/out/future_bgs/` | Old flat paintings for regions 4–8 and the capital (not in the game). |

### Animations: how they work today
Every character has **10 frames side by side** in the atlas, starting at its `x,y` and each `w` wide:

| Frame | Pose |
|---|---|
| 0, 1 | idle (breathing) |
| 2, 3, 4, 5 | walk cycle |
| 6 | attack windup |
| 7 | strike |
| 8 | follow-through |
| 9 | recover |

The 10 frames are **pose warps of one painted sprite** (the script bends the body, legs and weapon arm), not separately drawn frames. That is why the motion is stiff, and it is the biggest gain available from a new pipeline. The game also does these in code, with no frames of their own:
- **Hit:** the sprite flashes white.
- **Death:** the sprite tips over and fades.
- **Corpse:** the dead sprite lies on the ground, darkened (enemies only), until raised or cleared.
- **Rising (summons):** the unit climbs out of a grave mound (`mound`).
- **Floating:** spirits bob up and down.
- **Depth:** sprites scale from 90% to 108% by how far down the lane they stand.

Undead face right and enemies face left (enemies are painted, then mirrored).
### The player and the summons
| Entity | Sprite key | Atlas position x,y · frame size | Animation type | Made by |
|---|---|---|---|---|
| the necromancer | `necromancer` | 2,244 · 52×60 × 10 frames (sheet 520×60) | caster: robe sway, casting pose | `art/sprites.py` necromancer() |
| skeleton thrall | `thrall` | 2,450 · 38×42 × 10 frames (sheet 380×42) | walker: legs and body animate separately | `art/sprites.py` skeleton_warrior() |
| skeleton warrior | `warrior` | 384,450 · 38×42 × 10 frames (sheet 380×42) | walker: legs and body animate separately | `art/sprites.py` skeleton_warrior() |
| bone archer | `archer` | 766,450 · 38×42 × 10 frames (sheet 380×42) | walker: legs and body animate separately | `art/sprites.py` skeleton_archer() |
| bone spearman | `spearman` | 1420,306 · 42×44 × 10 frames (sheet 420×44) | walker: legs and body animate separately | `art/sprites2.py` skeleton_spearman() |
| bone guard | `boneguard` | 2,358 · 40×44 × 10 frames (sheet 400×44) | walker: legs and body animate separately | `art/sprites2.py` bone_guard() |
| rotting corpse | `rotting` | 1148,450 · 38×42 × 10 frames (sheet 380×42) | walker: legs and body animate separately | `art/sprites2.py` rotting_corpse() |
| ghoul | `ghoul` | 1590,538 · 42×38 × 10 frames (sheet 420×38) | quadruped: 4 legs | `art/sprites.py` ghoul() |
| bile ghoul | `bileghoul` | 2,582 · 42×38 × 10 frames (sheet 420×38) | quadruped: 4 legs | `art/sprites2.py` bile_ghoul() |
| corpse hulk | `hulk` | 1166,244 · 64×58 × 10 frames (sheet 640×58) | heavy/blob: lumbering body | `art/sprites.py` abomination() |
| grave wisp | `wisp` | 488,582 · 28×30 × 10 frames (sheet 280×30) | floater: bobs, no legs | `art/sprites2.py` wisp() |
| wraith | `wraith` | 936,306 · 42×46 × 10 frames (sheet 420×46) | floater: bobs, no legs | `art/sprites.py` wraith() |
| acolyte | `acolyte` | 1530,450 · 38×42 × 10 frames (sheet 380×42) | caster: robe sway, casting pose | `art/sprites2.py` acolyte() |
| grave priest | `gravepriest` | 2,306 · 44×50 × 10 frames (sheet 440×50) | caster: robe sway, casting pose | `art/sprites2.py` grave_priest() |

### Enemies, regions 1–3
| Entity | Sprite key | Atlas position x,y · frame size | Animation type | Made by |
|---|---|---|---|---|
| heavy footman | `heavy` | 462,306 · 44×48 × 10 frames (sheet 440×48) | walker: legs and body animate separately | `art/sprites2.py` soldier() |
| frost paladin | `paladin` | 404,358 · 40×44 × 10 frames (sheet 400×44) | walker: legs and body animate separately | `art/sprites.py` footman() |
| holy sister | `sister` | 806,358 · 40×44 × 10 frames (sheet 400×44) | walker: legs and body animate separately | `art/sprites.py` priest() |
| village guard | `vguard` | 1208,358 · 40×44 × 10 frames (sheet 400×44) | walker: legs and body animate separately | `art/sprites2.py` soldier() |
| plague hunter | `plague` | 1610,358 · 40×44 × 10 frames (sheet 400×44) | walker: legs and body animate separately | `art/sprites2.py` plague_hunter() |
| shieldman | `shieldman` | 2,404 · 40×44 × 10 frames (sheet 400×44) | walker: legs and body animate separately | `art/sprites2.py` soldier() |
| knight initiate | `initiate` | 404,404 · 40×44 × 10 frames (sheet 400×44) | walker: legs and body animate separately | `art/sprites2.py` soldier() |
| templar novice | `templar` | 806,404 · 40×44 × 10 frames (sheet 400×44) | walker: legs and body animate separately | `art/sprites2.py` soldier() |
| banner captain | `captain` | 1208,404 · 40×44 × 10 frames (sheet 400×44) | walker: legs and body animate separately | `art/sprites2.py` soldier() |
| pavise pikeman | `pikeman` | 1610,404 · 40×44 × 10 frames (sheet 400×44) | walker: legs and body animate separately | `art/sprites2.py` soldier() |
| torchbearer | `torchbearer` | 2,494 · 38×42 × 10 frames (sheet 380×42) | walker: legs and body animate separately | `art/sprites2.py` peasant() |
| militia recruit | `recruit` | 384,494 · 38×42 × 10 frames (sheet 380×42) | walker: legs and body animate separately | `art/sprites2.py` peasant() |
| pass warden | `warden` | 766,494 · 40×42 × 10 frames (sheet 400×42) | walker: legs and body animate separately | `art/sprites.py` crossbowman() |
| snow ranger | `ranger` | 1168,494 · 40×42 × 10 frames (sheet 400×42) | walker: legs and body animate separately | `art/sprites2.py` archer_scout() |
| torch farmer | `farmer` | 1570,494 · 38×42 × 10 frames (sheet 380×42) | walker: legs and body animate separately | `art/sprites2.py` peasant() |
| archer scout | `scout` | 2,538 · 40×42 × 10 frames (sheet 400×42) | walker: legs and body animate separately | `art/sprites2.py` archer_scout() |
| priest acolyte | `pacolyte` | 404,538 · 38×42 × 10 frames (sheet 380×42) | walker: legs and body animate separately | `art/sprites2.py` peasant() |
| greywall arbalester | `xbow` | 786,538 · 40×42 × 10 frames (sheet 400×42) | walker: legs and body animate separately | `art/sprites.py` crossbowman() |
| siege sapper | `sapper` | 1188,538 · 40×42 × 10 frames (sheet 400×42) | walker: legs and body animate separately | `art/sprites2.py` sapper() |
| tracker wolf | `wolf` | 770,582 · 44×28 × 10 frames (sheet 440×28) | quadruped: 4 legs | `art/sprites.py` hound() |
| war hound | `hound` | 1212,582 · 44×28 × 10 frames (sheet 440×28) | quadruped: 4 legs | `art/sprites.py` hound() |

### Bosses
| Entity | Sprite key | Atlas position x,y · frame size | Animation type | Made by |
|---|---|---|---|---|
| huntmaster brann | `huntmaster` | 1126,174 · 58×62 × 10 frames (sheet 580×62) | walker: legs and body animate separately | `art/sprites2.py` huntmaster() |
| sir aldren | `aldren` | 154,2 · 72×74 × 10 frames (sheet 720×74) | walker: legs and body animate separately | `art/sprites.py` boss_knight() |
| mother mire | `mire` | 524,244 · 64×60 × 10 frames (sheet 640×60) | heavy/blob: lumbering body | `art/sprites2.py` mother_mire() |
| the lantern priest | `lantern` | 2,174 · 56×68 × 10 frames (sheet 560×68) | caster: robe sway, casting pose | `art/sprites2.py` tall_cleric() |
| the sunlit exorcist | `exorcist` | 564,174 · 56×68 × 10 frames (sheet 560×68) | caster: robe sway, casting pose | `art/sprites2.py` tall_cleric() |
| iron marshal hadrik | `hadrik` | 876,2 · 72×74 × 10 frames (sheet 720×74) | walker: legs and body animate separately | `art/sprites.py` boss_knight() |

### The crypt and its grounds (static, no animation)
| Sprite key | Atlas position x,y · size | What it is | Made by |
|---|---|---|---|
| `crypt` | 2,2 · 150×170 | the crypt (drawn at x −64, foot at y 436) | `art/sprites.py` crypt() |
| `chapel2` | 1708,174 · 30×62 | library of ash, level 5 | `art/props3.py` chapel() |
| `banner` | 444,306 · 16×50 | crypt banner (Crypt Heart 6+) | `art/sprites.py` banner() |
| `chapel` | 904,306 · 30×48 | library of ash | `art/props3.py` chapel() |
| `palisade` | 1358,306 · 60×46 | bone palisade (Crypt Heart 15+) | `art/sprites.py` bone_palisade() |
| `throne` | 2012,404 · 30×44 | throne of night | `art/props3.py` throne() |
| `wseg2` | 424,582 · 16×34 | bone wall spell segment | `art/props3.py` wall_seg() |
| `reliq` | 442,582 · 26×34 | reliquary | `art/props3.py` reliquary() |
| `wseg1` | 470,582 · 16×31 | bone wall spell segment | `art/props3.py` wall_seg() |
| `wseg0` | 1654,582 · 16×28 | bone wall spell segment | `art/props3.py` wall_seg() |
| `well` | 1672,582 · 30×28 | soul well | `art/props3.py` soul_well() |
| `brazier` | 1704,582 · 14×26 | jade brazier (Crypt Heart 3+) | `art/sprites.py` brazier() |
| `stone2` | 1720,582 · 10×26 | standing stone (circle 10+) | `art/props3.py` standing_stone() |
| `stone1` | 1732,582 · 10×22 | standing stone | `art/props3.py` standing_stone() |
| `skullcrown` | 1744,582 · 34×22 | skull crown on the crypt (Crypt Heart 20) | `art/props3.py` skull_crown() |
| `grave0` | 1780,582 · 16×20 | grave (graveyard) | `art/sprites.py` gravestone() |
| `grave1` | 1798,582 · 16×20 | grave (graveyard) | `art/sprites.py` gravestone() |
| `grave2` | 1816,582 · 16×20 | grave (graveyard) | `art/sprites.py` gravestone() |
| `stone0` | 1834,582 · 10×18 | standing stone (circle 5+) | `art/props3.py` standing_stone() |
| `circle` | 1846,582 · 56×16 | summoning circle under the necromancer | `art/sprites.py` summoning_circle() |
| `corpse` | 326,622 · 26×10 | a generic corpse | `art/sprites.py` corpse() |
| `bones` | 354,622 · 18×8 | bone pile (bone yard) | `art/sprites.py` bones_pile() |
| `mound` | 374,622 · 18×6 | grave mound summons rise from | `art/props3.py` mound() |

### Icons (16×16, used in the interface)
`i_soul`, `i_gold`, `i_bone`, `i_corpse`, `i_essence`, `i_relic`, `i_skull`, `i_sword`, `i_shield`, `i_scroll`, `i_crown`, `i_chest`, `i_tower`, `i_flask`, `i_map`, `i_hourglass`, `i_gear`, `i_raise`, `i_burst`, `i_wall`, `i_plague`, `i_haste`, `i_heart`, `i_ad`, `i_portal`, `i_blood`.
### Entities with no asset yet
Everything marked **Planned** in sections 2–4: 18 summons and 5 swarms, all 45 enemies and bosses of regions 4–8, the relief-army marker, the champion squad and the rival necromancer. The two necromancer cosmetics are colour filters, not their own sprites.
