# The world of Necro Imperium (act I: the kingdom)

Owner decisions of 2026-11-30:
- The map is one tall scroll, from your crypt in the frozen pass up to the royal capital.
- The capital is a region of its own: the last and hardest, made of several stages, with big rewards.
- Until you take it, the capital sends **relief armies** that retake conquered land. The closer a region is to the capital, the sooner help arrives. The frozen pass is never retaken.
- Retaken land loses its banner and tithe. A short **reclaim siege** (about 5 waves) wins it back and pays a bounty. At most two regions fall per absence. Upgrades can slow the armies by up to about +60%, never stop them.
- Taking the capital opens **Dominion** (prestige II). Until the capital is built, Dominion opens in reign 5 once Greywall is conquered (owner, 2026-11-30).
- Art: simple pixel art made gorgeous with light, fog, particles and grading, the approach of mockups 3 and 4. Every region has three backgrounds (early waves, the mid boss stretch, the boss), all from the same biome but not the same.

## Regions, bottom of the map to the top

| # | Region | Biome and mood | Landmarks on the map | Enemies (faction) | Rule (from reign 3) | Relief army reaches it in |
|---|---|---|---|---|---|---|
| 1 | Frostgrave Pass | snow, pines, graves under a cold moon | your crypt, the last guard's tower | militia, wolves, frost paladins | deep snow | never (too cold) |
| 2 | Ashen Hamlet | burning farms, embers, smoke, rain | Mother Mire's bog, the lantern chapel | peasants, guards, clergy | choking smoke | 12 h |
| 3 | Greywall Barricades | the kingdom's wall under a crimson eclipse | the barricades, Hadrik's keep | soldiers, sappers, templars | crimson eclipse | 10 h |
| 4 | Blackfen Marsh | green fog, drowned trees, stilt huts, fireflies | the plague hospice, the sunken shrine | plague hunters, beasts, alchemists | rot water: poison +, healing − | 8 h |
| 5 | Sunspire Watch | sunlit cliffs at dawn, beacon towers, gold light | the beacon chain, the high spire | templars, priests, purifiers | dawn light: holy damage +, your spirits faster | 6 h |
| 6 | Iron March | war camps, forges, artillery, black smoke | the foundry, the siege park | heavy warbands, artillery, dwarven breakers | iron rain: ranged +, armor + | 4 h |
| 7 | Cathedral of Dawn | a vast cathedral, stained glass, candles | the cloister, the rose window | holy specialists, inquisitors | consecrated ground: undead heal − | 2 h |
| 8 | Aurelgard, the crown city | the royal capital at night: walls, lanterns, palace | outer walls, lower city, the palace | royal guard, knights, champions, the king | the king's banner | — (it is the source) |

The capital has three stages, each a region of 30 waves: the outer walls, the lower city, and the palace. Its final boss is the king.

## Map layout (the scroll)
- **Bottom:** your crypt in a graveyard, glowing jade.
- **Regions 1–7:** stacked upward, each about one screen tall. The road winds through every region's landmarks.
- **Between regions:** a border feature: a ridge, the wall, a river crossing, cliffs, a bridge.
- **Top:** Aurelgard behind its walls. Above it, the sky.
- **Fog:** unexplored regions sit under fog that lifts as you reach them.
- **Live markers:** your legion, landmarks, banners (bright while held, faded "held in reign N"), crypts, and marching relief armies with their countdowns.

## FX layers in the game (over the painted map)
- **Particles per biome:** snow, embers and rain, ash, fireflies and spores, dawn motes, sparks, candle dust.
- **Weather and light:** drifting fog layers, flickering light pulses on fires and windows, slow god rays at Sunspire and the cathedral.
- **Framing:** a tilt-shift vignette at the scroll edges.
- Everything is reduced or switched off with "reduce motion" and the low quality setting.

## Relief armies (owner decision 2026-12-01; built in 0.17.0)
- Each arrival retakes **5 waves** at the front of a region, repeating until the region is full again (30, or its own length).
- A fixed **time to full refill** per region sets the pace: about 10 days for the Ashen Hamlet, down to 24 hours for the Cathedral of Dawn beside the capital. The gap between arrivals is that time divided by the number of 5-wave steps.
- The tithe shrinks with each arrival; the banner only falls when the region is fully retaken. Re-clearing lost waves pays a bounty per wave.
- **Seal (ward):** a necromancer's seal stops relief at one region for a while. The free seal holds **6 hours** and comes back 24 hours after use. A bought seal ($0.99) holds **12 hours**; buy it again to stack: 24, 36 hours and on (owner, 2026-12-01). Seals matter most near the capital, where arrivals come fastest.
- The old cap of two regions per absence is no longer needed.

As built (0.17.0, `game/src/core/relief.ts`):
- Times to full refill: Ashen Hamlet 240 h (5 waves every 40 h), Greywall 150 h (every 25 h). Planned: Blackfen 96 h, Sunspire 60 h, Iron March 38 h, Cathedral of Dawn 24 h. Frostgrave is never retaken.
- The crown retakes the waves nearest the capital first (30 down to 26, then 25 down to 21, and so on).
- The region your legion stands in is defended: no relief lands there while you fight or farm in it.
- Time runs on the game clock, so an absence counts in full when you come back.
- Reclaim siege: march to the region on the map ("reclaim N waves"). You fight from the lowest lost wave up; each wave won pays a bounty (25× the wave reward in gold and in souls) and is yours again. When the last one falls you return to the exact wave you left at the front. If the crypt breaks, you go back to the front and keep the waves you retook.
- Seals: the free seal holds 6 h and recharges 24 h after use; a bought seal (€0.99 each, consumable) holds 12 h. Seals on a sealed region add their time, so bought seals stack 12, 24, 36 h. The store item is a stub: it works with the dev store; Play Billing needs consumable support in the Android shell before launch.
- Succession clears relief progress with the realm; bought seals are kept.
- Not yet built: upgrades that slow the armies (up to +60%), relief notifications, and the capital itself.

## Battle stages (0.15.0)
Owner direction 2026-11-30: a level is a built place seen from a little above, with volume (walls, stairs, bridges, towers, arches), not a painted ground under a horizon. The lane stays y 366–460; the crypt stands at the left, foes come in at the right (usually out of a gate, tunnel or arch).

| Backdrop | Place |
|---|---|
| frost | the watch terrace: bastion, gatehouse, stair, parapet over the valley |
| frost_1 | the frozen bridge: balustrade with lamp pillars, gorge with a lower bridge, tunnel in the rock |
| frost_2 | the last guard's tower: ruined court, round tower with beacon, stair to its door |
| ash | the burning street: timber houses gable-on, the well, the village gate |
| ash_1 | Mother Mire's bog: plank boardwalk on posts, drowned trees, stilt hut |
| ash_2 | the lantern chapel: churchyard, steps to open doors, bell tower, rose window |
| eclipse | the Greywall breach: torn wall, rubble slope, stakes, camps beyond |
| eclipse_1 | the rampart: wall-walk between towers, the plain full of camps below |
| eclipse_2 | Hadrik's keep: inner court, grand stair, arcades |
Regions 4–8 still have painted-plain backdrops in art/out/future_bgs; they get built stages when their content is made.
