# Necro Imperium — Master Game Design Document

Version: 1.0  
Prepared for: autonomous development AI  
Working commercial title: **Necro Imperium: Idle Defense**  
Genre: mobile idle / incremental / survival defense / autobattler  
Platform target: Android first  
Visual identity: premium high-fidelity pixel art with dynamic lighting and shaders  
Project owner: user  

---

## 00. Purpose of this document

This document is the **master product specification** for a premium-feeling Android idle game currently titled **Necro Imperium**.

The game began as a simple “necromancer idle defense” concept, but the intention is to evolve it into a commercially viable, expandable product with enough depth, retention, and monetization opportunity to justify paid user acquisition while still avoiding obnoxious, exploitative, or “Chinese slop game” patterns.

This document must be treated as the authoritative product brief for the implementing AI.

It defines:

- the game fantasy;
- the gameplay loops;
- the full progression model;
- the reset / prestige layers;
- art direction;
- monetization philosophy and product catalog;
- alpha scope;
- full release scope;
- staged development flow.

The implementing AI is expected to make reasonable technical and balancing decisions autonomously, but it must preserve the design intent.

---

## 01. Development process required by the owner

This project must be executed in **three gated phases**.

### Phase 1 — Visual exploration / mockups
Before building the actual game, the AI must create **five distinct visual mockups** that show what the final product could look like.

Important:
- These mockups must **not** be produced by generating a single fake image.
- The AI must create or assemble **actual game-like assets** itself: background tiles, pixel-art units, UI pieces, effects, icons, buttons, panels, fonts or bitmap text treatments, etc.
- Then the AI must assemble those assets into **fake gameplay screenshots**.
- Each of the five mockups should represent a different visual direction or at least a meaningfully different execution of the same direction.
- The goal is for the owner to judge style, readability, mood, fidelity, and marketability.

Only after the owner chooses a direction and gives notes should Phase 2 begin.

### Phase 2 — Playable alpha
The AI must create a playable private alpha that demonstrates the core loop, early-to-mid progression, visual identity, monetization scaffolding, and a developer-only acceleration/testing layer.

Only after the owner has tested the alpha and given feedback should Phase 3 begin.

### Phase 3 — Full game
After feedback on the alpha, the AI may proceed to building the broader full game according to the systems and roadmap in this document.

This staged process is mandatory.

---

## 02. Product pillars

Necro Imperium should be designed around the following pillars.

### Pillar A — Every fallen enemy strengthens you
Enemies are not merely currency bags. A large portion of the fantasy is that slain enemies can be harvested, reanimated, combined, upgraded, sacrificed, or converted into other forms of power.

### Pillar B — Distinctive army-building, not just idle DPS
This should not devolve into a simple “number goes up” tower-defense clone. The player must make meaningful decisions about what kinds of undead to field, what corpses to preserve, how to evolve army composition, and how to spend scarce dark resources.

### Pillar C — Premium-feeling pixel art
The game must look far better than typical low-effort retro pixel art.

Target inspiration:
- dense, attractive pixel art environments;
- tasteful post-processing;
- dynamic glow, fog, ambient particles, bloom, rim-lighting, or parallax where appropriate;
- shader-assisted presentation;
- polished UI.

The result should feel like **high-fidelity mobile pixel art**, not simplistic programmer art.

### Pillar D — Long-form retention
The game must contain enough unlocking, collection, prestige, side systems, and build specialization to support long sessions initially and short recurring sessions later.

### Pillar E — Ethical but commercially smart monetization
The product should attempt to maximize long-term revenue **per user** without using aggressively annoying monetization.

That means:
- strong rewarded ad placements;
- well-positioned one-time purchases;
- tasteful cosmetics;
- convenience products that do not destroy balance;
- retention systems that sustain lifetime value;
- but no forced interstitial spam and no hard paywalls.

---

## 03. Core fantasy

You are a necromancer establishing a dark stronghold at the edge of a ruined kingdom. Waves of living enemies attempt to invade and destroy your crypt. Every enemy you defeat becomes potential fuel: bones, flesh, souls, relics, blood, banners, champions, and sometimes entire corpses that can be raised into your service.

The player’s empire grows from:
- one necromancer;
- one summoning circle;
- a handful of shambling undead;
- a weak crypt wall;
- basic soul-harvesting.

Eventually the player commands:
- elite skeletal legions;
- stitched monstrosities;
- spectral artillery;
- plague alchemists;
- lich lords;
- bone dragons;
- cursed relic engines;
- vampiric nobility;
- entire zones of corruption;
- dimensional undead warhosts.

The game should deliver a fantasy of:
1. surviving;
2. corrupting;
3. amassing a terrifying army;
4. converting the dead into infrastructure;
5. restarting stronger;
6. eventually establishing a true undead imperium.

---

## 04. High-level gameplay loop

### Immediate loop (seconds)
- Enemies approach.
- Necromancer and undead attack automatically.
- Enemies die and drop resources.
- Corpses and souls are harvested.
- The player may activate certain spells or tactical abilities if implemented.

### Short loop (minutes)
- Upgrade units, abilities, structures, or passive nodes.
- Unlock new undead.
- Choose where to spend resources.
- Push further into higher waves and tougher regions.
- Complete quests, contracts, or challenges.

### Session loop (tens of minutes)
- Reach a progression wall.
- Improve research and relics.
- Optimize army composition.
- Unlock side systems like the laboratory, mausoleum, reliquary, or graveyard districts.
- Earn prestige currency and reset voluntarily.

### Long loop (days/weeks)
- Perform major prestige resets.
- Build permanent account power.
- Complete collections and codex entries.
- Unlock new biomes, factions, bosses, doctrines, and ascension layers.
- Acquire cosmetics and long-term monetization value.

---

## 05. Core gameplay structure

The battle screen centers around a defended necromantic stronghold. The exact lane structure can be chosen by the AI, but the recommended structure is:

### Recommended battlefield model
A **single broad horizontal battlefield**:
- enemies spawn from the right or upper-right;
- your crypt/fortress is on the left;
- your units emerge from portals, graves, or summoning circles near your stronghold;
- ranged units fire across lanes or open ground;
- melee undead intercept enemies;
- the necromancer can cast periodic support magic.

Why this model:
- easy to read on mobile;
- good for idle and auto-combat;
- simple to simulate;
- allows beautiful pixel scenes and UI overlays;
- easier than full pathfinding-heavy tower defense.

### Battle states
- **Idle battle**: normal automatic combat.
- **Wave boss**: stronger enemy forces or champion squad.
- **Expedition battle**: async battle calculation or short separate encounter screen.
- **Challenge battle**: altered rules.

---

## 06. Primary resources

The economy should support both immediate spending and long-term planning.

### Core currencies

#### 1. Gold
Dropped or awarded for ordinary progress. Used for common upgrades, structure levels, recruitment, and some crafting.

#### 2. Souls
Core magical currency. Earned from defeated living beings. Used for summoning, unit upgrades, dark research, and spells.

#### 3. Corpses
A battlefield-derived resource. Represents recoverable bodies / remains. Used to raise basic undead or process into other materials.

#### 4. Bone Fragments
Produced from corpses or skeletal enemies. Used for skeletal troops, fortifications, and bone structures.

#### 5. Essence
Refined magical resource from souls, elite kills, or ritual conversion. Used for rarer upgrades, evolved summons, or mid-game structures.

#### 6. Blood Vials
Harvested from human knights, beasts, or sacrificial rituals. Used for vampiric, plague, and fleshcraft branches.

#### 7. Relic Shards
Rare drop from champions, bosses, expeditions, or challenges. Used for relic upgrades.

#### 8. Dark Knowledge
Persistent or semi-persistent progression currency generated by research, grimoires, and certain resets.

### Prestige currencies

#### 9. Throne Sigils
First prestige layer reward.

#### 10. Dominion Shards
Second prestige layer reward.

#### 11. Eternal Crowns
Third prestige layer reward.

---

## 07. Unit families

A major source of depth should be that the player does not merely upgrade “damage” but assembles an army from different undead archetypes.

### Skeleton line
Cheap, scalable, numerous.
- Skeleton Thrall
- Skeleton Warrior
- Skeleton Spearman
- Skeleton Archer
- Bone Guard
- Legionnaire
- Royal Skeleton

Role: low-cost frontline and mass army identity.

### Zombie / ghoul line
Durable flesh units, swarmers, plague spreaders.
- Rotting Corpse
- Ghoul
- Bile Ghoul
- Stitched Horror
- Corpse Hulk
- Carrion Brute

Role: attrition and sustained frontline.

### Spirit line
Fast, evasive, magical.
- Lost Soul
- Wisp
- Wraith
- Banshee
- Soul Reaper
- Shade Knight

Role: burst, debuff, ethereal damage.

### Necromantic specialists
Support units and casters.
- Acolyte
- Bone Scribe
- Grave Priest
- Plague Alchemist
- Hex Weaver
- Death Channeler

Role: buffs, curses, corpse conversion, healing undead.

### Elite monstrosities
Big-impact units.
- Abomination
- Grave Colossus
- Bone Ballista Beast
- Crypt Behemoth
- Bone Dragon
- Lich Marshal

Role: mid/late-game spectacle and power spikes.

### Swarm / utility summons
- Bats
- Scarab swarms
- Crawling hands
- Tomb imps
- Plague rats

Role: auxiliary automation, corpse retrieval, passive effects.

---

## 07b. Unit variants and upgrade paths (owner note, 2026-11-30; to design later)

The Art pipeline draws each undead unit in three designs: A, B and C. All of them will be used:
- **Option A** of every unit is the base unit, and it is the only one in the game for now.
- **B and C** become variants that the player unlocks through an **upgrade path for units**. Each unit chooses its path, possibly as a **talent tree** per unit or per family.

Still to design: costs, when the paths unlock, whether a choice can be undone, and how variants change stats and roles. No code yet.

**Archer projectiles.** Each archer variant (longbowman, crossbowman, spine bow, and any later ranged design) gets its own projectile sprite. That sprite must match exactly the arrow, bolt or spine drawn on the unit's model. The game fires these sprites instead of the generic arrow. The same rule should carry over to other ranged units. To follow up later.

---

## 08. Combat stats

To keep the system understandable but deep, use a manageable set of combat stats.

### Recommended core stats
- Damage
- Attack Speed
- Health
- Armor
- Resistance
- Critical Chance
- Critical Power
- Range
- Move Speed
- Life Drain
- Soul Yield Bonus
- Corpse Yield Bonus
- Reanimation Chance
- Summon Capacity Cost

### Secondary mechanics
- Splash damage
- Poison / blight
- Fear
- Stun
- Armor shred
- Soul burn
- Corpse explosion chance
- Resurrection on death
- On-kill summons
- Barrier / ward

---

## 09. Summoning capacity and formation

Army-building needs a limiting factor so choices matter.

### Summoning Capacity
The player has a **Command Capacity** or **Summoning Capacity** value.
Each unit consumes capacity.

Example:
- Skeleton Thrall: 1
- Bone Archer: 2
- Ghoul: 2
- Wraith: 3
- Grave Priest: 4
- Abomination: 8
- Bone Dragon: 20

Capacity can be increased by:
- fortress upgrades;
- necromancer level;
- relics;
- prestige nodes;
- temporary buffs.

### Formation slots
In addition to total capacity, the player may unlock:
- frontline slots;
- backline slots;
- support slots;
- elite slots.

This helps balance army diversity and create more build identity.

---

## 10. Structures and base progression

The fortress should grow visually and mechanically.

### Core structures

#### Crypt Heart
Main structure. If destroyed, run ends. Upgrades overall durability and unlocks systems.

#### Summoning Circle
Controls basic unit recruitment and summon speed.

#### Soul Well
Increases soul storage and harvesting efficiency.

#### Bone Yard
Stores and processes corpses / bones.

#### Graveyard
Generates passive corpses over time; improves raise speed.

#### Plague Lab
Unlocks toxins, stitched horrors, alchemy, debuffs.

#### Reliquary
Stores relics; unlocks relic slots and upgrades.

#### Library of Ash
Unlocks research and grimoires.

#### Mausoleum
Museum-like long-term collection and family-line or champion-history feature.

#### Throne of Night
Prestige-related building that unlocks voluntary reset.

### Visual evolution
Each structure should gain upgraded art or at least layered visual improvements:
- larger silhouettes;
- more torches;
- banners;
- glowing runes;
- added tombs / spires;
- thicker walls;
- bigger ritual circles.

Visual progression matters heavily in this genre.

---

## 11. World progression and regions

The player should not fight infinite generic waves only. The game should be divided into **regions** or **chapters**.

### Proposed early-to-endgame regions
1. **The Fallen Road** — tutorial cemetery outskirts
2. **Ashen Hamlet** — peasants, guards, clergy
3. **Greywall Barricades** — armored infantry, siege units
4. **Blackfen Marsh** — plague enemies, beasts
5. **Sunspire Watch** — templars, priests, anti-undead units
6. **Iron March** — heavy warbands, artillery
7. **Frostgrave Pass** — frost-paladins, wolves, elite trackers
8. **Cathedral of Dawn** — holy specialists, purifiers
9. **King’s Ruin** — knights, champions, royal banners
10. **Dragon Ossuary** — dragons, undead-resistant foes
11. **Veilscar Rift** — spectral/void enemies
12. **Imperial Necropolis** — other necromancers, liches, final ascension content

Each region should introduce:
- new enemies;
- new drops;
- one or more bosses;
- region-specific relics;
- region-specific scenery;
- potentially region-specific unit synergies.

---

## 12. Enemy factions

Enemy identity increases content variety.

### Human militia
Weak but numerous. Good early soul fodder.

### Kingdom soldiers
Balanced infantry and archers.

### Templars / clergy
Strong anti-undead effects; holy damage.

### Beast packs
Fast, lower soul yield, more corpses or blood.

### Alchemists / plague hunters
Inflict poison and burn corpses.

### Dwarven breakers / engineers
Heavy armor, siege tools.

### Elite adventurers
Small squads with high stats and unique gear.

### Rival necromancers
Counter your style using undead and curses.

### Celestial or purging orders
Late-game anti-corruption enemies.

---

## 13. Boss design

Bosses should be major progression checks and monetization-neutral excitement points.

### Boss categories
- Wave bosses
- Region bosses
- Elite champion invasions
- Ritual bosses
- Ascension bosses

### Example bosses
- Sir Aldren the Last Guard
- Mother Mire, Queen of Carrion
- The Sunlit Exorcist
- Iron Marshal Hadrik
- Saint-Cinder of the Cathedral
- The Bonewyrm of Hollow Peak
- Queen Morvessa, Rival Necromancer
- The Ash Crown

### Boss reward types
- large soul bundles;
- relic shards;
- unique corpses;
- named unit unlocks;
- region advancement;
- codex entries;
- prestige qualifiers.

---

## 14. Necromancer progression

The necromancer themselves should be a meaningful entity.

### Necromancer Level
Earned from battles, challenges, research milestones.

### Necromancer talent branches

#### 1. Harvest
Improves resource generation.
- more souls;
- higher corpse recovery;
- faster reanimation;
- better offline gain.

#### 2. Dominion
Improves army scale and command.
- more summon capacity;
- stronger frontline;
- improved elite slots;
- more banners / formation bonuses.

#### 3. Sorcery
Improves spells, curses, essence gain, magical units.

#### 4. Fleshcraft
Improves zombies, stitched abominations, plague lab.

#### 5. Gravecraft
Improves skeletons, bone fortifications, bone structures.

#### 6. Spiritweaving
Improves wraiths, souls, fear, ethereal damage.

Players should be able to hybridize these trees.

---

## 15. Active abilities and tactical depth

Even in an idle game, players should have some satisfying button presses.

### Recommended active abilities
- Raise Dead — instantly summons basic corpses from stored bodies
- Soul Burst — AoE damage and soul gain
- Corpse Detonation — consumes corpses for area damage
- Bone Wall — temporary frontline barrier
- Grave Haste — temporary attack-speed buff
- Curse of Frailty — weaken incoming wave
- Plague Cloud — damage over time zone
- Midnight Recall — emergency healing / reposition effect

These can have cooldowns and automation unlocks later.

### Auto-cast progression
Eventually players can unlock:
- smart casting rules;
- priority triggers;
- manual / auto toggles.

This helps the game transition from active early play to more idle later play.

---

## 16. Research system

Research should provide long-term structure.

### Research categories

#### Corpsecraft
Unlocks unit variants, improved corpse conversion.

#### Bone Architecture
Fortress and skeleton infrastructure.

#### Soul Alchemy
Soul wells, essence refining, magical efficiency.

#### Plague Studies
Poisons, disease spread, rot effects.

#### Ancient Dominion
Prestige and empire-wide persistent bonuses.

#### Relic Studies
More relic slots, identification, enhancement.

### Research mechanics
- time-based tasks;
- specific resource costs;
- prerequisite nodes;
- major branch unlocks;
- some research requiring boss kills or region progression.

---

## 17. Relics and equipment

Relics are a major retention and monetization-adjacent system.

### Relic slots
- Crown slot
- Focus slot
- Banner slot
- Phylactery slot
- Sigil slot
- War Trophy slot

### Relic rarity
- Common
- Uncommon
- Rare
- Epic
- Legendary
- Mythic

### Relic acquisition
- bosses;
- expeditions;
- challenge rewards;
- regional achievements;
- daily / weekly systems;
- supporter packs only as cosmetics or convenience around relic management, not direct paid random relic power.

### Relic design philosophy
Relics should change playstyle, not only increase DPS.

Examples:
- Bone Scepter of Crowding: skeleton units cost less capacity.
- Lantern of the Unshriven: spirits do splash soul burn.
- Banner of the Fallen March: frontline units gain speed per nearby corpse.
- Vial of Ancient Blood: zombies lifesteal from poisoned targets.

---

## 18. Collections and codex

Completion systems help both retention and monetization.

### Bestiary
Every enemy type discovered / killed.

### Ossuary Codex
Every undead unit unlocked, evolved, or maxed.

### Relic Archive
All relics and lore.

### Boss Chronicle
Bosses defeated, special conditions met.

### Banner Collection
Cosmetic banners, emblems, necromancer sigils.

### Mastery Collections
Set bonuses for collecting or mastering certain groups.

Example:
- All Human Militia variants catalogued → bonus soul yield from human enemies.
- All Cathedral bosses defeated → resistance against holy damage.

---

## 18b. Glimpses and Keepsakes

**[Decided, owner 2026-11-30]** Hidden one-off scenes in the battle backdrops that the player has to spot, zoom in on, and tap. They reward players who actually watch their battles.

### What a Glimpse is
- A tiny animated scene in a battle backdrop, about 1 to 1.5 seconds long, that plays at random intervals while the battle screen is open. Example (Frostgrave Pass): a door opens, a villager peeks out, and the door slams shut again.
- **One Glimpse per region.** It sits on one random backdrop out of that region's three, so the player knows the region but not the backdrop.
- Difficulty rises toward the capital. Frostgrave's Glimpse is the easy one that teaches the mechanic. Later ones get much harder to spot (for example eyes blinking in the Blackfen fog, a Cathedral gargoyle that shifts, a cat on an Aurelgard rooftop).

### Catching one
- **Zoom gate:** a tap counts only while the camera is zoomed in, at any level above default, and only while the scene is playing.
- On a catch the NPC reacts in a funny way (for example "eep!") and drops its **Keepsake**: an item that belongs in the scene. Frostgrave's villager drops a brass candle holder.
- A caught Glimpse doesn't appear again for the rest of the current Dominion cycle.

### Pools and draws
- Each region has a **pool** of Glimpses, which grows with content updates and new regions.
- At game start and after every Dominion (prestige II), the game draws one Glimpse per region from its pool, **with replacement**: a Glimpse caught before can be drawn again. That way the pool never runs out. Experienced players recognising one is fine.
- A Glimpse that hasn't been caught stays drawn through every Throne Succession (prestige I) until it's caught or the next Dominion rerolls it.

### Keepsakes
- Every Keepsake is **permanent**. It survives every reign, Dominion and later prestige layer.
- Catching a Glimpse whose Keepsake you already own **ranks that Keepsake up**, up to a rank cap.
- **Intent:** Keepsakes matter. They should be strong enough that every player wants to watch for Glimpses, and they get stronger the closer the region is to the capital. They are not game-breaking.
- **Numbers are deliberately open.** Effects, rank cap and power per rank will come from simulator runs that measure their effect on pacing, the other systems and monetization. Keepsakes are never sold.
- Keepsakes get their own shelf and a "Glimpses" page in the codex (§18). The owner hasn't decided whether they also take part in mastery set bonuses.

### What each part of the game needs (when it's built)
- **Art (stage backdrops):** per region, a pool of Glimpse scenes, each with a short sprite or frame animation, a spot on a specific backdrop (anchor and tap box saved in that stage's JSON, like `portal.json`), the Keepsake drop sprite and its icon. Doors, windows and similar spots need a closed state that matches the backdrop.
- **Code:** pinch-zoom on the battle view, sharing one idle return timer with drag-to-pan (about 3–4 s, to be tuned); a random scheduler for Glimpses (battle screen only); the zoom-gated tap test; the catch reaction and drop; the Keepsake shelf and codex page; the per-region draw at start and on Dominion, saved with the game; Keepsake ranks; and a simulator hook so Keepsakes can be balanced.

---

## 19. Missions, contracts, and events

To reduce monotony:

### Daily objectives
- raise X units;
- defeat X templars;
- clear X elite waves;
- harvest X souls;
- use plague units X times.

### Weekly objectives
- defeat region boss N times;
- perform one prestige;
- complete challenge run;
- craft / upgrade several relics.

### Dark contracts
Optional longer-term contracts with tradeoffs.
Examples:
- “No spirit units this run” → gain extra relic shards.
- “Enemy priests appear more often” → gain more souls.

### Limited seasonal events
Potential future content:
- Harvest Moon
- Feast of Bones
- Crimson Eclipse

These should be additive and not essential for basic progression.

---

## 20. Offline progression

Essential for commercial viability.

### Offline calculations
When player leaves:
- estimate battle output based on current formation, region, and survival ceiling;
- simulate earned resources;
- simulate research progress where allowed;
- simulate passive building generation;
- optionally simulate expedition completion.

### Offline constraints
To prevent abuse and preserve balance:
- cap default offline time (e.g. 8 hours early, 12–16 later);
- allow additional claim via optional rewarded ad or supporter benefit;
- display clear breakdown of earnings.

### Offline report screen
Must be satisfying and readable:
- time elapsed;
- waves cleared or estimated hold line;
- souls earned;
- corpses collected;
- relic / boss results if relevant;
- upgrade suggestions.

---

## 21. Prestige Layer I — Throne Succession

This is the first mandatory prestige system and must appear in alpha.

### Fantasy
The necromancer seals part of their power into the Throne of Night, beginning a new dark reign with lasting dominion.

### Unlock condition
Example:
- defeat the third region boss;
- reach a certain fortress level;
- complete several research nodes.

### Reward currency
**Throne Sigils**

### Resets on succession
- current gold;
- region progression;
- ordinary unit levels;
- ordinary building levels;
- ordinary resource stockpiles;
- wave depth.

### Persists through succession
- Throne Sigils;
- certain relics or a number of relic slots;
- codex entries;
- bestiary;
- cosmetics;
- museum / mausoleum history;
- permanent research branch;
- selected legacy bonuses.

### Throne Sigil tree examples
- +starting gold
- +starting souls
- +offline duration
- +skeleton damage
- +corpse retention
- +rare relic drop chance
- +capacity base
- +active skill automation

This prestige loop should feel rewarding early and become foundational.

---

## 22. Prestige Layer II — Dominion Ascension

Mid/late-game prestige.

### Fantasy
You stop merely surviving and begin establishing a true undead empire. You reforge the land’s laws in your favor.

### Reward currency
**Dominion Shards**

### Main effects
- unlock doctrines;
- alter regional rules;
- choose empire-wide governance modifiers;
- unlock new districts, subfactions, and specialized army builds.

### Doctrines examples
- Legion Doctrine: cheaper skeleton armies.
- Rot Doctrine: plague and flesh units dominate.
- Spectral Doctrine: spirits and curses dominate.
- Sovereign Doctrine: fewer but stronger elite units.

This layer should radically improve replayability and build identity.

---

## 23. Prestige Layer III — Eternal Coronation

Late endgame / expansion content.

### Fantasy
You transcend ordinary necromancy and become an eternal sovereign reshaping death itself.

### Reward currency
**Eternal Crowns**

### Effects
- unlock reality-altering modifiers;
- open alternate timelines or corruption worlds;
- enable radical run mutators;
- support truly late-game scaling.

This is not mandatory for alpha but should be architecturally anticipated.

---

## 24. Meta systems that increase retention

### Army presets
Save builds for different content.

### Region mastery stars
Replay reasons.

### Challenge mutators
Special rules and rewards.

### Endless siege
Leaderboard-free or optional local high score content.

### Expedition system
Send units or heroes into side missions for asynchronous rewards.

### Necro-alchemy crafting
Turn drops into relic enhancement materials.

### Champion capture
Rare boss or elite corpses can unlock special named undead.

### Mausoleum Hall
Display your named creations, best relics, and conquest milestones.

---

## 25. Expedition system

A separate but connected idle loop.

### Mechanics
- send a squad or selected undead contingent to off-screen missions;
- choose duration / risk;
- return with materials, relics, lore, or special corpses.

### Expedition regions
- Haunted Barrows
- Sunken Chapel
- Battlefield of Crows
- Frost Crypts
- Ruined Menagerie
- Lich-Lit Caverns

### Why expeditions matter
- additional retention hook;
- mid-session decision point;
- opportunity for monetized convenience that does not feel predatory;
- content variety without requiring live battle scenes for every system.

---

## 26. Progression phases

### Early game (0–2 hours)
Goals:
- learn combat;
- raise basic skeletons and zombies;
- unlock first buildings;
- grasp souls/corpses;
- reach first boss;
- unlock research.

### Mid game (2–20 hours)
Goals:
- multiple unit families;
- expeditions;
- relic usage;
- region identity;
- real formation choices;
- first prestige;
- challenge mode introduction.

### Late game (20+ hours)
Goals:
- doctrine specialization;
- repeated prestige cycles;
- relic optimization;
- advanced content;
- cosmetics and long-term collection motivations.

---

## 27. Visual direction

This is extremely important.

### Art goals
- premium dark fantasy pixel art;
- dramatic but readable;
- rich lighting;
- atmospheric fog and particles;
- polished UI.

### Strong inspiration direction
The tone can be described as:
- dark fantasy HD-pixel presentation;
- painterly lighting over pixel sprites;
- dynamic glows and spell effects;
- readable silhouettes;
- restrained but impactful post-processing.

Do **not** clone or trace any existing commercial game's assets or UI.

### Scene composition
Battle scenes should include:
- layered parallax background;
- moonlight or torchlight;
- grave markers, broken wagons, ruined walls, braziers;
- strong contrast between enemy side and crypt side;
- crisp attack effects.

### Pixel art quality guidance
- maintain a consistent pixel density;
- use careful sub-pixel or shader-assisted motion sparingly;
- emphasize silhouettes;
- use tasteful bloom on magical effects;
- use screen shake sparingly for weight;
- ensure UI remains readable on phones.

### Shader / post-process suggestions
The implementing AI may use:
- bloom;
- emissive glows;
- soft fog layers;
- palette grading;
- vignette;
- shadow / light overlays;
- outline or rim-light shaders;
- depth-like parallax.

The goal is a game that still qualifies as pixel art but looks expensive and highly polished.

---

## 28. UI / UX goals

### Main screen requirements
Should clearly show:
- region/wave info;
- base health;
- resources;
- active army summary;
- key action buttons;
- spell buttons;
- upgrade access;
- auto status;
- optional event / task widgets.

### Navigation tabs
Recommended major tabs:
- Battle
- Army
- Buildings
- Research
- Relics
- Expeditions
- Codex
- Prestige
- Shop

### UX philosophy
- few taps for common actions;
- avoid nested clutter;
- premium-looking panels;
- readable typography;
- satisfying feedback;
- reduced-motion and accessibility options.

---

## 29. Audio direction

Not mandatory for first mockups, but desired for alpha onward.

### Music
- dark ambient fantasy;
- slow drums;
- choir textures;
- ritual atmosphere.

### SFX
- bone clacks;
- soul siphon sounds;
- plague splashes;
- ghostly shrieks;
- satisfying coin / reward sounds;
- UI clicks with subtle occult flavor.

---

## 30. Monetization philosophy

The game exists to make money, but it must do so intelligently.

### Strategic objective
Generate enough average revenue per user and player lifetime value to support targeted paid acquisition campaigns **without** making the game feel exploitative.

### Anti-slop rules
The game must **not** use:
- forced interstitial ads every few minutes;
- autoplay ads after level ends;
- constant purchase popups;
- fake scarcity every session;
- aggressive energy systems that stop play;
- pay-to-win mandatory bundles;
- misleading “remove ads” offers that don’t remove all ads;
- paid random loot boxes as primary progression.

### Preferred monetization stack
1. Rewarded ads
2. One-time supporter purchase
3. Cosmetic packs
4. A few carefully chosen convenience bundles
5. Possibly a very restrained battle-pass-like seasonal track in the future, but not required at launch

The product should monetize through satisfaction, retention, and optional acceleration—not frustration.

---

## 31. Recommended monetization model

### A. Rewarded ads
These should be a major revenue pillar.

Recommended ad placements:
- bonus offline claim;
- temporary production / soul boost;
- expedition speed-up;
- second daily reward chest;
- revive / continue in a challenge mode;
- daily dark contract reroll.

Rules:
- always optional;
- daily limit on some high-value placements;
- no more than a sensible number per day for balance;
- do not gate basic progression behind them;
- supporter purchase may allow ad-free claiming of some benefits.

### B. One-time supporter purchase
Example: **Imperial Patronage** — €4.99 or similar.

Benefits:
- remove need to watch rewarded ads for selected standard benefits;
- exclusive banner/cosmetic;
- small permanent quality-of-life perks;
- no direct overwhelming power.

### C. Cosmetic packs
- necromancer skins;
- banner themes;
- crypt themes;
- spell VFX styles;
- alternate moon / weather palettes;
- unit skin packs.

These are good fits for pixel-art identity.

### D. Convenience bundles
Possible examples:
- early-game starter bundle;
- prestige preparation bundle;
- expedition support pack.

These should be fixed-value, transparent, and not abusive.

### E. Premium currency?
Preferred answer: **avoid a complicated premium currency at first**.

A direct-purchase model is cleaner and feels less manipulative.
If a premium currency is introduced later, it must be limited and transparent.

---

## 32. Monetization products catalog

### Supporter SKU
**Imperial Patronage**
- one-time purchase
- claim standard rewarded boosts without video
- exclusive title / crest
- cosmetic crypt theme
- maybe +1 additional daily contract slot

### Cosmetic SKU examples
- Moonlit Crypt Theme
- Blood Eclipse Theme
- Frostgrave Theme
- Spectral Spell Effects
- Bone Legion Skin Set
- Crimson Court Banner Pack

### Convenience examples
- Founder’s Starter Coffin (early limited but not mandatory)
- Expedition Ledger Pack
- Relic Archivist Pack

### Pricing philosophy
Use psychologically reasonable, mobile-standard price points.
Examples only:
- €1.99
- €2.99
- €3.99
- €4.99
- €7.99
- €9.99

### What must never be sold directly
- permanent competitive leaderboard dominance;
- mandatory progression keys;
- direct purchase of major prestige currencies in a way that trivializes the game;
- powerful random relic boxes as the core monetization.

---

## 33. Billing and platform rules

Because this is an Android game distributed via Google Play, digital goods should use **Google Play Billing**. Google states that Google Play’s billing system is for selling digital products and content in Android apps, while Google Pay is for physical goods/services use cases【turn650439view0†L69-L77】【turn650439view1†L21-L30】. Product IDs for one-time products need to be unique and can’t be changed or reused once created【turn650439view2†L51-L57】.

The implementing AI should prepare integration scaffolding, but live billing setup may be deferred if external console credentials or product configuration are unavailable.

---

## 34. Live-ops and retention strategy

### Daily return incentives
- login streaks;
- rotating objective set;
- daily chest;
- one special encounter.

### Weekly engagement
- weekly challenge region;
- weekly relic hunt;
- weekly contract ladder.

### Seasonal content
If later added, it should be additive and not oppressive.

### A/B style thinking (without overcomplication)
The AI does not need a full experimentation platform for alpha, but should architect:
- configurable prices;
- configurable reward values;
- remote-like data tables if possible;
- event toggles.

---

## 35. Step 1 deliverable — visual mockups

Mandatory before alpha.

### Requirements
Produce **five distinct fake screenshots**, each assembled from assets created by the AI itself.

Each example should show:
- battlefield;
- pixel art environment;
- units;
- enemies;
- UI;
- resources;
- buttons;
- at least some progression information.

### The five visual directions should vary meaningfully
Possible variation types:
1. Gritty dark realism pixel art
2. More colorful readable fantasy pixel art
3. Rich atmospheric moonlit gothic direction
4. Heavier UI / more “midcore” style
5. Cleaner minimalist-premium mobile layout

### Required assets per mockup
At minimum each mockup should involve a deliberately created set of:
- background layers;
- terrain or floor art;
- at least several unit sprites;
- at least several enemy sprites;
- VFX or placeholder VFX assets;
- UI frame elements;
- icon set or early icon set;
- text treatment.

The owner wants to judge the AI’s style capabilities. The mockups are not optional.

---

## 36. Step 2 deliverable — private playable alpha

After visual approval.

### Minimum alpha content
- tutorial / onboarding;
- one full core battle screen;
- at least 3 regions;
- at least 20 enemy types;
- at least 12 player unit types;
- several structures;
- resource generation;
- research basics;
- relic system basics;
- expeditions basic version;
- first prestige layer;
- optional monetization scaffolding;
- private developer menu.

### Alpha goals
The owner must be able to say:
- this looks good;
- this feels fun;
- I understand the long-term vision;
- I can judge whether to continue.

---

## 37. Step 3 deliverable — full game buildout

After alpha approval.

### Full-game content aspiration
Treat this as a “solo dev spent a year building it” scope.

This means:
- significantly more regions;
- more units;
- more enemy families;
- more relics;
- challenge systems;
- more prestige depth;
- more cosmetics;
- richer meta systems;
- more event design;
- stronger monetization content.

The AI should expand toward this after alpha feedback.

---

## 38. Private developer controls

Mandatory in the alpha and internal builds.

### Required tools
- 1x / 5x / 10x / 100x simulation speed where safe;
- offline time advance buttons (+1m / +10m / +1h / +8h);
- test save reset;
- state inspector;
- profile presets;
- resource diagnostics;
- region unlock toggles or profile setups;
- QA logging export.

### Important restriction
These tools must be **physically excluded** from production builds, not merely hidden.

This means:
- separate build variant if possible;
- no dormant cheat menu in production package;
- no fake billing hooks shipped live;
- no test grant providers shipped.

Because this is a client-side game, it cannot be guaranteed fully cheat-proof; however, developer-only tools must not become accidental exploit surfaces.

---

## 39. Save system and data integrity

### Requirements
- local persistence;
- robust resume after app close;
- offline time handling;
- clear versioning/migration path;
- safe transaction handling;
- corruption fallback or backup strategy.

### Nice-to-have
- export/import save for testing;
- separate dev and player save namespaces.

---

## 40. Analytics priorities

The alpha can use local debug logging if live analytics are unavailable.

Desired metrics eventually:
- tutorial completion;
- session length;
- first prestige timing;
- ad opt-in rates;
- purchase conversion;
- content drop-off points;
- most-used unit families;
- relic usage;
- retention cohort proxies.

This matters because monetization optimization should be data-informed eventually.

---

## 41. Performance targets

Pixel art should still run well.

### Goals
- smooth performance on mainstream Android devices;
- limited overdraw where practical;
- efficient sprite batching;
- scalable effects settings.

### Quality settings
- low / medium / high VFX toggle if needed;
- reduced particles for lower devices;
- reduced post-processing option.

---

## 42. Accessibility / readability

Required considerations:
- readable text size;
- sufficient color contrast;
- icon clarity;
- reduce motion option;
- clear tap targets;
- avoid unreadable overdecorated UI.

---

## 43. Suggested alpha content catalog

### Alpha regions
1. The Fallen Road
2. Ashen Hamlet
3. Greywall Barricades

### Alpha player units
- Skeleton Thrall
- Skeleton Archer
- Bone Guard
- Ghoul
- Rotting Corpse
- Wisp
- Wraith
- Acolyte
- Grave Priest
- Stitched Horror
- Bile Ghoul
- Bone Spearman

### Alpha enemies
- Militia Recruit
- Torch Farmer
- Village Guard
- Archer Scout
- Shieldman
- Priest Acolyte
- Plague Hunter
- War Hound
- Crossbowman
- Knight Initiate
- Heavy Footman
- Banner Captain
- Templar Novice
- Holy Sister
- Siege Sapper
- etc.

### Alpha bosses
- Sir Aldren the Last Guard
- Mother Mire
- The Lantern Priest

### Alpha systems
- combat;
- resources;
- structures;
- research;
- relic basics;
- expeditions v1;
- prestige I;
- shop shell;
- rewarded ad stubs or simulated placement;
- billing stubs or scaffolding.

---

## 44. Full content roadmap concepts

### Future regions
- Blackfen Marsh
- Sunspire Watch
- Iron March
- Cathedral of Dawn
- Frostgrave Pass
- Veilscar Rift
- King’s Ruin
- Imperial Necropolis

### Future units
- Banshee
- Soul Reaper
- Plague Alchemist
- Bone Catapult Beast
- Grave Colossus
- Bone Dragon
- Lich Marshal
- Crimson Court Vampire
- Death Knight
- Tomb Imp Swarm

### Future features
- doctrine specializations;
- champion capture;
- advanced expedition chains;
- artifact fusion;
- challenge ladders;
- seasonal progression;
- banner customizer;
- elite crypt skins;
- narrative codex entries.

---

## 45. Balance principles

### Early game
Should feel quick, responsive, rewarding.

### Mid game
Should introduce tradeoffs and build identity.

### Late game
Should avoid only exponential nonsense. It must still feel like player decisions matter.

### Monetization balance principle
The best free path should still be enjoyable. Monetization should improve convenience, cosmetics, and optional acceleration rather than rescuing a miserable baseline experience.

### Ad design principle
Players should *want* to watch some rewarded ads because the value proposition is fair—not because the game is intolerable without them.

---

## 46. Risks and mitigations

### Risk: generic clone feeling
Mitigation: emphasize corpse conversion, unit families, prestige doctrines, and the imperium fantasy.

### Risk: visual cheapness
Mitigation: high-fidelity pixel art, proper UI, atmosphere, post-processing, good mockup review before coding deep systems.

### Risk: monetization too weak
Mitigation: build strong optional rewarded placements, supporter purchase, cosmetics, and retention loops.

### Risk: monetization too aggressive
Mitigation: enforce no forced ad rule; transparent direct purchases; maintain fun baseline.

### Risk: over-scope
Mitigation: strict three-step staged process; alpha first; full roadmap second.

---

## 47. Mandatory acceptance checklist for Phase 1

The visual mockup phase is accepted only if:
- there are 5 mockups;
- each mockup uses assembled assets rather than one-off image generation;
- the UI looks commercially plausible;
- the art quality is high enough to judge direction;
- differences between mockups are meaningful;
- at least one mockup feels marketable immediately.

---

## 48. Mandatory acceptance checklist for Phase 2

The alpha is accepted only if:
- the owner can install and play it;
- the core loop is fun;
- the selected visual direction has been properly implemented;
- the game demonstrates genuine progression;
- the first prestige works;
- offline progress works;
- the dev tools work in dev build;
- the AI reports what remains unimplemented.

---

## 49. Mandatory acceptance checklist for Phase 3

The full buildout should:
- substantially expand content;
- flesh out monetization products;
- improve retention depth;
- improve visuals and polish further;
- remain aligned with the owner’s alpha feedback.

---

## 50. Final instructions to the implementing AI

You are expected to behave like a capable solo developer with strong product instincts.

That means:
- make judgment calls sensibly;
- avoid low-effort solutions;
- prioritize marketability and fun;
- preserve the tone of dark-fantasy necromantic empire-building;
- do not stop at surface-level prototypes if the current phase requires more;
- always keep the owner’s staged approval process in mind.

You are not merely building “a necromancer idle game.”
You are building a commercially viable, visually striking, ethically monetized mobile product with enough depth and identity to be worth advertising at scale.

