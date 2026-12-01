# Alpha systems check: every system in a basic working version (2026-12-01)

**Owner goal (2026-12-01):** before the first alpha, every system in the design doc (`docs/CONCEPT.md`) exists in a basic version that works and can be expanded later. After that, the remaining work is content (more units, enemies, regions, nodes, relics) and testing.

This file checks each system against the game as it is in **0.17.0** (updated after 0.16.0–0.17.0). For each one it gives the state and the **minimum version** needed for the alpha. Numbers come from the balance pass, not from here. "§" refers to CONCEPT.md.

**State key:** **Built** works in the game. **Partial** exists but is missing a piece the design needs. **Missing** is designed but not in the game.

---

## 1. Systems that need a basic version (the build list)

Ordered by dependency: each one only needs the ones above it.

| # | System | § | State | Minimum version for the alpha |
|---|---|---|---|---|
| 1 | **Enemy traits** (sometimes called affinities) | 12 | Missing. Enemies only carry `kind` (human, beast, holy) and an `armor` value | A `trait` field on every enemy (one at most, as listed in ENTITIES §3). A counter multiplier for each trait on units, using the four counters in §12. A trait icon on the enemy and in the bestiary. A simulator check that every region can be won with any build. |
| 2 | **Combat mechanics the counters need** | 08 | Partial. Armor, holy damage, splash, poison, healing, aura and taunt are built. Slow exists on one relic | Armour shred and slow as general unit effects, so the armored and swift counters exist. Fear, stun, life drain and the rest can wait for content. |
| 3 | **Unit forms A/B/C in the game** | 07b | Partial. All 39 forms in game since 0.16.0 (`content/forms.ts`), A live, B/C dev preview | Players pick B or C through the Catacombs (row 4). A unit keeps its chosen form in the save. B and C differ from A in stats, role and trait counters. Their roles are decided per unit in the art pipeline thread. |
| 4 | **The Catacombs + Tomb Keys** | 07b | Missing | A small maze with doors that open only when connected to an open one. All 5 door types, at least one of each: chamber, shrine, sealed vault, spell crypt, unit tomb. Keys come from first conquests, bosses and Dominions. Unspent keys carry over forever; doors and B/C picks reset on Dominion. A simple catacomb screen and map (the art comes later). |
| 5 | **Exhumation Writ** | 07b | Missing | An item that resets one unit's B/C pick. The first reset is free, writs are earned from weekly decrees and bosses, and a store item exists (a convenience). |
| 6 | **Dual forms (Dominion)** | 07b, 22 | Missing | One edict that lets up to 3 units field both forms with a split slider (100/0 to 0/100). |
| 7 | **The Grimoire** | 14 | Built as "talents" | Rename it in the UI. Nothing else is needed. |
| 8 | **Pinch-zoom** | 18b | Missing. Drag-to-pan is built | Pinch to zoom the battle view. It shares the idle timer with panning and eases back after a few seconds. |
| 9 | **Glimpses and Keepsakes** | 18b | Partial. Frostgrave's peek plays every 40–90 s (0.16.1, visuals only) | A scheduler that runs only on the battle screen, one Glimpse per alpha region drawn from a pool (one entry each is enough for now), the zoom-gated tap and the catch reaction. Each Glimpse drops its Keepsake, with ranks on repeat catches. Add a Keepsake shelf and a Glimpses codex page. Glimpses reroll on Dominion and are saved with the game. |
| 10 | **Relief armies and the capital** | 11, WORLD.md | **Built in 0.17.0** (`core/relief.ts`, see WORLD.md "As built"), except the slow-down upgrades, relief notifications and the capital | The refined model in `docs/WORLD.md` (decided 2026-12-01): each arrival retakes 5 waves at the front of a region until it is full; each region has a time to full refill; the tithe shrinks per arrival and the banner falls only when the region is fully retaken; re-cleared waves pay a bounty; one free seal every 24 h stops relief at one region for 24 h; a $0.99 seal pack. Aurelgard can be a locked placeholder, because Dominion already opens in reign 5. |
| 11 | **Formation** | 09 | Partial. Units form up loosely by themselves | A front, middle or back row preference per unit, set in the legion tab. |
| 12 | **Army presets** | 24 | Missing | Save and load at least 2 legion setups: unit levels, B/C picks and formation. |
| 13 | **Plague Lab and Mausoleum** (structures) | 10 | Missing. 8 of 10 structures are built | Plague Lab: levels that boost poison, flesh units and the plague spell. Mausoleum: shows captured champions (see 14) and gives a small bonus per champion. |
| 14 | **Champion capture** | 24 | Missing | Defeated named bosses can be raised once as unique undead allies, starting with Sir Aldren. This needs undead versions of those bosses from the art pipeline. |
| 15 | **Research categories** | 16 | Partial. 22 nodes in 3 branches (corpsecraft, gravecraft, fleshcraft) | At least one node in each of the 6 designed categories. Soul Alchemy, Ancient Dominion and Relic Studies are the missing ones. |
| 16 | **Codex collections** | 18 | Partial. The bestiary and a stats "chronicle" are built | Add a relic archive, a boss chronicle and the Glimpses page. Mastery collections: one set bonus, for example completing a region's bestiary. Banner collection: the conquest banners already shown on the map. |
| 17 | **Region mastery stars** | 24 | Missing | 1 to 3 stars per region from simple goals (conquered, conquered fast, conquered with no crypt breach). Each star gives a small permanent bonus. |
| 18 | **Endless siege** | 24 | Partial. Greywall continues endlessly past wave 30 | Make it a separate mode with a best-wave record. |
| 19 | **Necro-alchemy crafting** | 24 | Missing | A recipe screen that turns surplus resources into relic shards or upgrades, with a few recipes. |
| 20 | **Seasonal events** | 19 | Partial. The Remote Config event framework is built (`core/live.ts`) | One test event that runs end to end from Remote Config. For example, double corpses for a weekend, with its own banner. |
| 21 | **Eternal Coronation (prestige III)** | 23 | Partial. The state and the screen are there, but it is "sealed" | Make it playable: an unlock condition, Eternal Crowns, and 2 or 3 modifiers to buy. The design says it should be architected for the alpha, and this is the smallest playable version. |
| 22 | **Store items for the new systems** | 31–32 | Partial. The seal pack is a store stub (0.17.0); Play Billing needs consumables in the Android shell | Exhumation Writ, extra Tomb Keys, and the seal pack for relief armies. Prices come from the balance pass. |
| 23 | **Music** | 29 | Partial. Ambience and sound effects are synthesized, with no music | One music track per region, or one battle track to start. |
| 24 | **Blood Vials** (currency) | 06 | Missing. "Vial of ancient blood" exists only as a relic name | Drops from human knights, beasts and bosses (more from armored and beast foes). Spent in the Plague Lab and in flesh and plague research, and later in vampiric content. Shown in the resource bar once first earned. Resets on succession like the other run resources. |
| 25 | **Dark Knowledge** (currency) | 06 | Missing. Research is paid in gold, bones and essence | Earned from finished research, from Grimoire milestones and at each succession. It is persistent: kept through succession and Dominion. Spent on the permanent research nodes (Ancient Dominion and Relic Studies) so it gives research a long-term layer. |

## 2. Systems that are already built (no work for the alpha beyond content and balance)

| System | § | What's there |
|---|---|---|
| Battle loop, waves, bosses with bar and enrage | 04, 05, 13 | 3 regions × 30 waves, 6 bosses, endless after Greywall |
| Resources | 06 | Gold, souls, corpses, bones, essence, relic shards, throne sigils and Dominion shards. Blood Vials and Dark Knowledge are rows 24 and 25 above. |
| Unit families and capacity | 07, 09 | 13 units in 5 families, capacity per unit, capacity from the Crypt Heart |
| Structures | 10 | Crypt heart, summoning circle, soul well, bone yard, graveyard, library of ash, reliquary, throne of night |
| World map, conquest, region rules, eternal crypts | 11 | Tall map to Aurelgard, tithes, rules from reign 3 |
| Necromancer level and talents (the Grimoire) | 14 | 60 levels, 6 branches, unbinding |
| Spells and auto-cast | 15 | Raise, soul burst, bone wall, plague |
| Relics | 17 | 15 relics in 6 slots, signature boss drops |
| Daily orders, weekly decrees, challenges, dark contracts | 19 | 3 + 3 orders, weekly challenges with mutators, one pact per reign |
| Offline progress | 20 | Up to 8 h at 60%, with a report and a ×2 claim |
| Throne Succession (prestige I) and the sigil tree | 21 | Built |
| Dominion (prestige II) | 22 | 4 doctrines with ranks, plus edicts |
| Expeditions | 25 | 5 expeditions |
| UI: drawer, pin and auto-hide, portrait and landscape | 28 | Built |
| Monetization | 30–32 | Rewarded ads (4 placements), Imperial Patronage, Founder's Coffin, 2 cosmetics, gift codes, server-checked purchases |
| Save, cloud save, dev tools, analytics, quality settings, reduce motion | 38–42 | Built |

## 3. Owner decisions (2026-12-01)
1. **Blood Vials and Dark Knowledge stay** and get a basic version (rows 24 and 25).
2. **Relief armies:** the refined model in `docs/WORLD.md` is the one to build. Built in 0.17.0.

## 4. What this means for the art pipeline
Art the basic versions need, beyond `docs/ART_INVENTORY.md`: trait icons (4), the catacomb screen (passage, door, key, map) and door-type icons, Tomb Key and Exhumation Writ icons, a Keepsake shelf, undead versions of captured champions (Sir Aldren first), and Plague Lab and Mausoleum sprites for the crypt grounds.
