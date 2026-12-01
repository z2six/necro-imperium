# Necro Imperium: entity list

Every character the game needs: the player, the summons (the legion), the enemies of each region and their bosses, and the few others. Sources: `docs/CONCEPT.md` (unit families §07, regions §11, factions §12, bosses §13), `docs/WORLD.md` (the 8 regions up to Aurelgard) and the content already in the game (`game/src/content/units.ts`, `enemies.ts`).

**Status:** **In game** means it is in 0.15.0, with a sprite and stats. **Planned** means it is in the design but not built yet.

## Art rules for every entity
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

| Name | Status | What it is | How it looks |
|---|---|---|---|
| **The Necromancer** | In game | You. Stands on the summoning circle in front of the crypt, raises the dead and casts the spells: raise, soul burst, bone wall, plague. | Tall, gaunt figure in a long dark hooded robe (charcoal and deep teal). A tall staff topped with a glowing jade skull or crystal. A bone-plate mantle and a ragged hem. Jade eyes under the hood. The robe gains bone ornaments, a crown of spikes and more glow as the necromancer levels (level 10/20/40/60 variants). Casting makes the staff and eyes flare and lifts loose robe edges. |
| Necromancer, moonlit (cosmetic) | In game, as a colour filter | A paid cosmetic recolour. | Same figure with silver-blue robes and cold violet glow instead of jade. It should be drawn properly instead of using a hue filter. |
| Necromancer, spectral (cosmetic) | In game, as a VFX colour | Spell effects in spectral colour. | Pale cyan and white ghost-fire spell effects. |

---

## 2. Summons (the legion)

### Skeleton line: cheap, numerous, the frontline

| Name | Status | What it is | How it looks |
|---|---|---|---|
| **Skeleton Thrall** | In game | The first and cheapest summon: weak bones that hold the line. | Bare, slightly hunched skeleton. Rusty broken sword or club, no armour. Dim jade eye sockets. Small and scrappy. |
| **Skeleton Warrior** | In game | The backbone of the legion. | Upright skeleton in a dented open helm with a round wooden shield and a notched short sword. Scraps of a soldier's tabard. |
| **Bone Archer** | In game | Ranged. Shoots from behind the shield wall. | Lean skeleton with a tattered hood, a recurve bow of bone and sinew, and a quiver of black-fletched arrows. Arrows trail faint jade. |
| **Bone Spearman** | In game | Long reach. Strikes two foes in a line. | Skeleton with a long spear and a ragged pennant, and a half-helm. Taller stance, the spear angled forward. |
| **Bone Guard** | In game | The tank: the living strike it first. | Broad skeleton (thickened bones) behind a tall tower shield painted with a skull sigil, in heavy rusted pauldrons. |
| Skeleton Legionnaire | Planned | Disciplined line infantry for the late skeleton line. | Matching lorica-style rusted armour, rectangular scutum, short gladius and a crested helm. Several look identical: a drilled army. |
| Royal Skeleton | Planned | Elite skeleton raised from the king's own guard (late game, after Aurelgard). | Skeleton in gilded, tarnished royal plate with a blue-and-gold tattered surcoat and a longsword. A crown motif on the helm. |

### Flesh line: durable, sustained, plague

| Name | Status | What it is | How it looks |
|---|---|---|---|
| **Rotting Corpse** | In game | Slow and soft. Its touch festers (poison). | Shambling grey-green zombie in burial rags, jaw hanging, one arm dragging. Green flies around it. |
| **Ghoul** | In game | Fast and starving. Heals by biting. | Lean, crouched, long-limbed, grey skin over ribs. Claws and an open fanged maw. Moves on all fours when running. |
| **Bile Ghoul** | In game | Bursts with caustic bile on every strike (splash). | Bloated ghoul with a swollen sickly-yellow belly and pustules, dripping bile. Bile splashes are acid green-yellow. |
| **Corpse Hulk** | In game | Elite: stitched from a dozen soldiers, cleaves whole ranks. | Huge hunched brute of mismatched limbs held by crude stitches and iron staples, with a meat-cleaver or anchor blade. Jade light shows through the seams. |
| Stitched Horror | Planned | A mid-tier flesh bruiser between the ghoul and the hulk. | Man-sized patchwork body, extra arm sewn on, a sack over the head. Hooks and chains. |
| Carrion Brute | Planned | Top flesh frontliner that eats corpses to heal. | Massive bloated beast-man with a crow-picked hide, crows perched on its back, a gaping belly-mouth. |

### Spirit line: fast, evasive, magical (ignores armour)

| Name | Status | What it is | How it looks |
|---|---|---|---|
| **Grave Wisp** | In game | A stray soul. Its fire ignores armour (ranged magic). | A small floating flame-skull of jade fire with a trailing wisp tail. Semi-transparent. |
| **Wraith** | In game | A scything shade that swords pass through (evasion). | Hooded floating shade with no legs, a scythe of pale light and a tattered cloak dissolving into smoke. Hollow jade eyes. |
| Lost Soul | Planned | The cheapest spirit: a weak, numerous harasser. | Faint translucent human outline, curled and weeping, barely visible. |
| Banshee | Planned | A screaming spirit that frightens foes (fear and slow). | Gaunt floating woman with long white hair streaming upward, mouth stretched wide in a scream, ragged grave dress. |
| Soul Reaper | Planned | A heavy spirit that harvests extra souls on kills. | Tall cowled reaper with a huge crescent scythe and chains of captured souls (small glowing orbs) around it. |
| Shade Knight | Planned | An armoured spirit cavalier, the elite of the spirit line. | Ghostly knight on a ghostly horse, plate and lance made of dark smoke edged in jade light. |

### Specialists: support and casters

| Name | Status | What it is | How it looks |
|---|---|---|---|
| **Acolyte** | In game | Heals cracked bone and rotten flesh alike. | Young cultist in a plain dark robe and hood, holding a bone censer or tome, hands glowing jade. Mostly human, pale. |
| **Grave Priest** | In game | Censer smoke makes the dead fight harder (aura, +legion damage). | Old skeletal priest in a high-collared black-and-jade vestment and a tall mitre with a skull. Swings a chained censer trailing green smoke. |
| Bone Scribe | Planned | Records the fallen: bonus corpses and reanimation chance. | Hunched skeleton monk with a quill and a book made of bone, with scrolls hanging from its belt. |
| Plague Alchemist | Planned | Throws plague flasks (poison clouds). Fits the planned plague lab. | Plague-doctor mask, a leather coat with bandoliers of bubbling green vials, a flask held ready. |
| Hex Weaver | Planned | Curses: armour shred and weakness on foes. | Veiled witch-like figure with long fingers trailing purple-jade threads and a cat skull at the belt. |
| Death Channeler | Planned | Boosts spells and charges the necromancer's power. | Floating robed figure with its arms in a channeling pose, a beam of soul light linking it to the necromancer. |

### Elite monstrosities: big impact, high capacity

| Name | Status | What it is | How it looks |
|---|---|---|---|
| Abomination | Planned | A many-armed flesh giant (capacity 8). | Towering mass of fused bodies with several arms and faces, a chain-flail and a stitched maw. |
| Grave Colossus | Planned | A walking tomb: a giant made of grave stones and earth. | Hulking humanoid of tombstones, coffin lids and packed earth, with roots and jade light in the cracks. |
| Bone Ballista Beast | Planned | Living siege engine: long-range bolts. | Spider-like frame of ribs and spines carrying a bone ballista, crewed by two small skeletons. |
| Crypt Behemoth | Planned | Late tank that shields the whole legion. | Massive armoured beast like a stone tortoise, with a mausoleum built on its back. |
| Bone Dragon | Planned | The ultimate summon (capacity 20). | Skeletal dragon with tattered wing membranes, jade fire in the ribcage and breath. Too big for the lane, so it perches or hovers behind the line. |
| Lich Marshal | Planned | Undead commander: buffs all units, casts on its own. | Crowned skeletal mage-general in black plate and a robe with a staff and phylactery. Jade crown-fire. |

### Swarm and utility summons (temporary, spawned by spells, relics or doctrines)

| Name | Status | What it is | How it looks |
|---|---|---|---|
| Bats | Planned | Swarm that harasses ranged foes. | Small black bats with jade eyes, in flocks. |
| Scarab swarm | Planned | Ground swarm that eats armour. | A carpet of black-green beetles. |
| Crawling hands | Planned | Grab and slow foes from the ground. | Severed skeletal hands crawling out of the soil. |
| Tomb imps | Planned | Small fast skirmishers. | Little grey gargoyle-like imps with bat ears and torn wings. |
| Plague rats | Planned | Spread poison on death (fits the rot doctrine). | Mangy rats with green-glowing sores. |
| Bone wall (spell) | In game | Barrier spell: columns of bone that block foes. | A row of jagged rib and femur spikes bursting from the ground. |

### Captured champions (planned, concept "champion capture")
Defeated elite humans can be raised as unique named undead allies. Each one is the living champion's sprite turned undead: grey skin, jade eyes, cracked and stained gear. Example: a raised **Sir Aldren** with frost-cracked armour.

---

## 3. Enemies by region

The living, in 8 regions from the frozen pass up to the capital (`docs/WORLD.md`). Each region has its regular enemies, a mid boss (wave 15) and a region boss (wave 30).

### Region 1: Frostgrave Pass (snow, frost blue). In game.

| Name | What it is | How it looks |
|---|---|---|
| Militia Recruit | Pressed villager, weakest foe. | Peasant in a quilted jacket and fur cap with a pitchfork. Scared posture. |
| Torchbearer | Burns flesh units. | Villager in a hooded cloak holding a burning torch high. Warm light on the face. |
| Tracker Wolf | Fast beast bred to find graves. | Grey-white wolf with a leather collar and visible breath in the cold. |
| Pass Warden | Crossbow from behind the line. | Watchman in a fur-lined gambeson and kettle helm with a heavy crossbow. |
| Snow Ranger | White-cloaked archer of the high pass. | White hooded cloak, longbow, face scarf, light leathers. |
| Holy Sister | Heals the living, burns the dead. | Nun in a white-and-grey habit with a gold sun pendant, holding a lantern or prayer book that glows amber. |
| Frost Paladin | Heavy armoured holy knight. | Full plate with frost-blue enamel and a white tabard with a gold sun, a big shield and a mace. Rime on the armour. |
| **Huntmaster Brann, of the High Pass** (mid boss) | Calls the wolf pack. | Big bearded hunter in wolf-pelt armour (a wolf head as hood) with a horn and a long spear. Wolves flank him. |
| **Sir Aldren, the Last Guard** (region boss) | The pass's last knight. | Tall knight in old ornate plate dusted with snow and a torn blue cloak, holding a greatsword planted point-down. A grey beard shows under the raised visor. Tragic and dignified. |

### Region 2: Ashen Hamlet (burning farms, ember orange). In game.

| Name | What it is | How it looks |
|---|---|---|
| Torch Farmer | Angry villager. | Farmer in a smock and straw hat with a torch and a sickle. Soot-streaked. |
| Village Guard | Stubborn militia. | Padded armour, open helm, mace and buckler. |
| Archer Scout | Quick bowman. | Light hood, short bow, a quiver at the hip. Lean and agile. |
| War Hound | Hungry beast. | Brown mastiff in a spiked collar and leather barding. |
| Plague Hunter | Fire lance: burns corpses before you can raise them. | Leather coat, beaked plague mask with brass goggles and a fire lance (a spear with a flame nozzle). |
| Priest Acolyte | Club and catechism. | Young priest in a brown cassock with a wooden club and a sun pendant. |
| Shieldman | Kite shields turn arrows. | Soldier with a big painted kite shield, a nasal helm and a short spear. |
| **Mother Mire, Queen of Carrion** (mid boss) | Bog witch who brews the plague that taints your corpses. | Hunched old crone in mud-and-moss rags with a cauldron ladle, crows on her shoulders and a necklace of bones and bottles. Sickly green light. |
| **The Lantern Priest, Keeper of the Flame** (region boss) | His lantern purifies: stand far from it. | Tall priest in long white-and-gold robes, faceless under a deep cowl, holding up a huge ornate lantern blazing with holy amber light. |

### Region 3: Greywall Barricades (the kingdom's wall, crimson eclipse). In game.

| Name | What it is | How it looks |
|---|---|---|
| Crossbowman | Greywall arbalest, reloads behind stakes. | Grey-and-crimson livery, brigandine, kettle helm, a big arbalest with a crank. |
| Knight Initiate | Young armoured knight. | Half-plate, open bascinet, longsword and heater shield. Clean, new gear. |
| Pavise Pikeman | A wall of wood and a long point. | Long pike behind a tall standing pavise shield painted with the Greywall tower. |
| Heavy Footman | Greatsword, full plate, slow. | Full plate with a closed great helm and a two-handed greatsword over the shoulder. |
| Templar Novice | Consecrated steel built to unmake the dead. | White surcoat with a red-gold sun cross over mail, a sword glowing faint amber. |
| Banner Captain | Where the banner stands, the living fight harder (aura). | Officer in plumed armour carrying a tall crimson Greywall banner. |
| Siege Sapper | Runs at your line with a lit keg. | Leather apron, goggles, a soot-black face, carrying a barrel of powder with a burning fuse. |
| **The Sunlit Exorcist, of Greywall** (mid boss) | A beam of noon in the dark. | Ascetic priest in gold-white vestments with a sun-disc halo on a frame behind the head, a censer and a holy beam from a raised hand. |
| **Iron Marshal Hadrik, Warden of Greywall** (region boss) | The wall answers to him. | Massive commander in black-iron full plate with crimson trim, a tower-crest helm and a war hammer. A red cape and an air of command. |

### Region 4: Blackfen Marsh (green fog, plague, beasts). Planned.

| Name | What it is | How it looks |
|---|---|---|
| Bog Trapper | Lays nets that slow your units. | Mud-caked trapper in waders with a throwing net and hooks. |
| Plague Doctor | Burns corpses, poisons nearby undead. | Classic long black coat, beaked mask, a censer of purifying smoke. |
| Marsh Alchemist | Throws fire flasks (anti-flesh). | Apron covered in vials, gloves, an alchemist's bandolier. Green and orange flasks. |
| Fen Lurker | Beast: a giant amphibian that swallows small undead. | Huge warty toad-like beast with a wide mouth, moss on its back. |
| Leech Swarm | A crowd of small fast drainers. | Fat black leeches wriggling across the boards. |
| Stilt Hunter | Ranged harpoon from long legs. | Marsh hunter on wooden stilts with a harpoon gun. |
| Hospice Warden | Tough healer-guard of the plague hospice. | Heavy robes with a bronze breastplate, a hooked staff and a red cross. |
| **The Drowned Abbess** (mid boss) | Keeper of the sunken shrine. Her rites stop corpses from rising. | Waterlogged nun with weeds in her veil, holding a stone reliquary that glows pale green-gold. Water drips off her. |
| **Master Corvin, Plague Chancellor** (region boss) | Runs the plague hospice. His cures are poison to the dead. | Tall gaunt man in a long black-and-green coat, with a mechanical beaked mask venting smoke, a cane-sword and a cart of tanks. |

### Region 5: Sunspire Watch (dawn cliffs, beacons, gold). Planned.

| Name | What it is | How it looks |
|---|---|---|
| Beacon Keeper | Lights signal fires that call reinforcements. | Watchman with a long torch-pole and a horn, in a gold cloak. |
| Dawn Templar | Holy knight. | Gleaming white plate with gold trim and a sunburst shield. Light seems to come off the armour. |
| Purifier | Burns undead with holy fire. | Robed zealot with a censer-flamethrower and a face hidden by a gold mask. |
| Sun Priestess | Heals and blesses the living. | Tall woman in gold-white robes with a sun-disc staff. |
| Cliff Lancer | Fast charge. | Light cavalry on a white horse with a lance and pennant. |
| Sunspire Archer | Holy arrows. | Archer in a gold tabard with arrows that glow like sunlight. |
| Oathbound | Elite that cannot be slowed. | Knight with a chained book on his armour and a blindfold, carrying a greatsword. |
| **High Beaconer Ysolde** (mid boss) | Commands the beacon chain. | Armoured woman carrying a huge flaming beacon brazier on a pole. |
| **Seraphine, the High Spire** (region boss) | Living saint of the dawn. | Floating figure in radiant gold armour with six blade-like light wings and a spear of light. The brightest thing in the game. |

### Region 6: Iron March (war camps, forges, artillery). Planned.

| Name | What it is | How it looks |
|---|---|---|
| Warband Brute | Heavy infantry with a two-handed axe. | Big man in scale armour and fur with a great axe and war paint. |
| Shield Wall | Advances in a block. | Soldier with a huge rectangular iron shield and a short spear. |
| Dwarven Breaker | Heavy armour, siege hammer, strong against bone. | Squat dwarf in thick riveted plate with a huge hammer and a braided beard. |
| Dwarven Engineer | Builds small turrets. | Dwarf with goggles, a wrench and a backpack of gears. |
| Cannon Crew | Artillery from behind the line. | Two gunners pushing a small bronze cannon. |
| Forge Golem | Slow iron construct. | Iron-plated humanoid with a furnace glowing orange in its chest. |
| Musketeer | Ranged volley, armour piercing. | Long coat, morion helm, matchlock musket with smoke. |
| **Forgemaster Thrain** (mid boss) | Dwarven forge lord. | Huge dwarf in molten-glow plate with a forge hammer and an anvil on chains. |
| **General Varka, the Iron March** (region boss) | Commands the siege park. | Armoured warlord on a war-mammoth or siege tower platform with a cannon arm and a banner of the iron fist. |

### Region 7: Cathedral of Dawn (stained glass, candles, inquisition). Planned.

| Name | What it is | How it looks |
|---|---|---|
| Inquisitor | Silences spells (anti-necromancer). | Black-and-red robes, wide-brimmed hat, a crossbow and a book. |
| Choir Acolyte | Hymn that weakens undead nearby. | White choir robes holding a candle, singing (music-note particles). |
| Reliquary Bearer | Carries a holy relic that heals the living. | Two monks carrying a golden reliquary on poles. |
| Flagellant | Fanatic who grows stronger when hurt. | Bare-chested hooded penitent with a flail and a bloody back. |
| Censer Knight | Holy smoke damage around him. | Heavy knight swinging a giant chained censer. |
| Stained-Glass Sentinel | Animated holy construct. | Statue-like knight made of leaded stained glass, light shining through it in colours. |
| Exorcist Cardinal | Elite caster. | Red cardinal robes with a tall mitre and a staff topped with a sunburst. |
| **The Grand Inquisitor** (mid boss) | Hunts necromancers by name. | Tall figure in black-and-crimson armour-robes, an iron mask, a burning brand and a chain of manacles. |
| **The Rose Saint** (region boss) | The cathedral's living relic. | Serene figure in a gown of light seated before the rose window, rising and wielding a sword of coloured glass light. |

### Region 8: Aurelgard, the crown city (3 stages; royal blue and gold). Planned.

| Name | What it is | How it looks |
|---|---|---|
| City Watchman | Common city defender. | Blue-and-gold livery, halberd, morion helm, a lantern on the belt. |
| Royal Guard | Elite halberdier. | Polished plate with blue enamel, a tall plumed helm and a halberd. Identical in ranks. |
| Royal Knight | Heavy cavalry. | Knight on an armoured horse in blue-and-gold barding with a lance. |
| Court Mage | Arcane caster (anti-spirit). | Rich blue robes with gold stars, a crystal staff and a floating tome. |
| Champion | Named elite adventurer in a squad (the champion invasions). | Unique heroes, each with distinct gear: a duelist with a rapier, a giant with a war maul, a monk with a staff. |
| Siege Ballista Crew | City-wall artillery. | Crew with a large crossbow ballista on wheels. |
| **Captain of the Gate** (stage 1 boss, outer walls) | Holds the outer walls. | Armoured giant in gate-guard plate with a portcullis-shaped shield. |
| **Lady Marchesse, Spymistress** (stage 2 boss, lower city) | Fights from the shadows of the lower city. | Elegant cloaked noblewoman with twin daggers and a masked retinue. |
| **King Aurel the Unbowed** (final boss, palace) | The king. The end of act I. | Old but mighty king in gold-and-blue royal plate with a tall crown and a sword of state. Ermine mantle. A second phase with the crown blazing. |

---

## 4. Other entities

| Name | Status | What it is | How it looks |
|---|---|---|---|
| Relief army (map marker) | Planned | The capital's reinforcements marching on the world map to retake regions. | A small column of tiny soldiers with a blue-and-gold banner and a countdown. Map-scale only, about 12 px. |
| Elite adventurer squad | Planned | Concept §12 "elite adventurers": a rare invasion of 3–4 heroes with high stats. | A mixed party: a knight, a ranger, a cleric and a mage, each in a unique colour accent. |
| Rival necromancer | Planned (late) | Concept §12: an enemy necromancer who uses undead and curses against you. | A mirror of the player in crimson and violet instead of jade, with an enemy skeleton entourage in red-eyed variants. |
| The Crypt | In game (being redrawn) | Your base. Enemies attack it. It grows with the Crypt Heart level. | A gothic stone mausoleum with a jade-lit doorway, skull carvings and buttresses. It gains braziers, a banner, bone piles and a skull crown at higher levels. It should pop from the stage: built with the same pipeline, but not under the scene's shadows. |

---

## 5. Counts

| Group | In game | Planned | Total |
|---|---|---|---|
| Player | 1 | 0 (2 cosmetic redraws) | 1 |
| Summons | 13 + bone wall | 18 + 5 swarms | 36 + bone wall + champions |
| Enemies, regions 1–3 | 21 + 6 bosses | 0 | 27 |
| Enemies, regions 4–8 | 0 | 34 + 11 bosses | 45 |
| Others | crypt | 3 | 4 |

The names and looks of planned enemies (regions 4–8) and bosses are proposals that follow the region table in `docs/WORLD.md`. Change any of them freely before art starts.

---

## 6. Current assets (0.15.0)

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
