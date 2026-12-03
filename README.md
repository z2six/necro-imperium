# Necro Imperium: Idle Defense · private Android alpha 0.20.1

## Install
Two APKs, signed with a throwaway alpha key. They install side by side.

| file | app name | what it is |
|---|---|---|
| `apk/necro-imperium-0.4.1-alpha-dev.apk` | Necro DEV | test build with the developer menu, simulated store and simulated rewarded ads. Separate save. |
| `apk/necro-imperium-0.4.1-alpha-prod.apk` | Necro Imperium | production flavor. No dev tooling in the package at all, store shows "not connected", no ads. |

Copy the APK to the phone and open it (allow "install unknown apps" for your file manager when Android asks). Android 7.0+.

## What changed in 0.20.1
- **Keepsake reveal:** catching a Glimpse opens a full-screen reveal above the game and the menus: the item breathes in front of turning multicolour rays, with a glow, a shine, item-specific particles, its name, rank pips, effect and a flavour line. Tap to close. The toast shows above it.

## What changed in 0.20.0
- **Pinch-zoom** on the battle view, smooth with the fingers up to 3x; two fingers also move the view. It eases back 12 s after the last zoom; a pan returns after 3.5 s.
- **Glimpses and Keepsakes:** zoom in on Frostgrave's inn door while the innkeeper peeks out and tap him. He startles and drops a brass chamberstick, a permanent Keepsake (+10% gold per rank, rank 5 max). New codex shelf and Glimpses page. Save v10.
- **Formation:** each unit stands in the front, middle or back row (expand a unit in the legion tab). **Two army presets** save and load formation and dual-form splits.
- The **necromancer** stands mid-lane before his crypt door; raised units walk out of the door.
- **Drawer:** pinned by default (it stays until you swipe it down; older saves switch too, save v11); the pin button is quieter; the spell row fits on narrow phones.
- **Tutorial:** "level up your thralls" and "raise" now point at the thrall's own buttons.

## What changed in 0.19.0
- **The Catacombs** (MGDD §07b, basic version): a maze behind locked doors, one wing per region (a wing opens with that region's first conquest). Doors open only next to an open one and cost **Tomb Keys** (first conquest of each region, first kill of each boss, each Dominion; keys bank up before the Catacombs open and never reset). Door types: small chambers, shrines, sealed vaults, a spell crypt (new spell **drinking dark**), and 13 unit tombs. Opens with the first Blackfen conquest (`GATES.catacombs`). Entry: the legion tab.
- **B/C unit forms**: opening a unit's tomb lets you pick its B or C form; the pick is saved (save v9), the legion fields it (stats, counters and look), and it holds through succession. Each form leans on one trait counter. The form roles are a proposal until the owner sets them in the art pipeline thread.
- **Exhumation Writ**: resets a unit's pick; the first reset is free, writs come from the weekly decree bonus and each region boss's first kill.
- **Dual forms**: the Dominion edict "twin graves" lets up to 3 units field both forms with a split (50/50, then 75/25 ... 100/0).
- Doors and form picks reset on Dominion. The talents are now called **the Grimoire** in the interface.
- **Balance (pass 4):** Frostgrave's teaching pace (spawn gap ×2.8, waves ×2) applies in reign 1 only; the rite of succession needs 3 conquests; dread majesty compounds (×1.2 per level); eternal crypts after the 2nd succession again (0.18.0 had lost this change). Simulator: typical profile with a 40-minute first session, targets per ECONOMY.md §3; `scripts/pace.ts` measures waves 10/20/30.

## What changed in 0.18.0 (the realm opens in order)
- Unlock order (UNLOCK_PLAN v3): systems open on in-game triggers. Frostgrave's elite at wave 10, Huntmaster Brann at wave 20 with his raisable hound, Aldren at wave 30. Save v8; every gate value lives in `content/gates.ts`.
- Enemy traits with counters, armour shred and slow.
- Balance pass-3 values: Summoning Circle opens at wave 9, Bone Yard at wave 12; level 2 needs 130 XP.

## What changed in 0.17.7 (the crypts wake sooner)
- Eternal crypts unlock after the 2nd succession instead of the 4th (owner-approved design change, 2 Dec).
- Seal analytics: `free_seal_used`, `region_sealed` and `relief_arrival` events.
- Simulator: the bot uses the free 6 h seal, a new `seal-buyer` profile, `SIM_ONLY` to run chosen profiles.

## What changed in 0.17.6 (the hounds run)
- The Tracker Wolf (Frostgrave) and the War Hound (Ashen Hamlet) use their own animated sheets (`units/wolf_anim`, `units/hound_anim`): they run, bite, and die rolling onto their side.

## What changed in 0.17.5 (the knight learns his forehand)
- The Templar (Knight) Initiate uses his own animated sheet (`units/initiate_anim`): a right-handed forehand that sweeps from his right to his left. All nine Greywall enemies are now animated.

## What changed in 0.17.4 (the sapper gets his bombs)
- The siege sapper uses his own animated sheet (`units/sapper_anim`): he lights the fuse and throws, and the bomb he carries goes off when he falls.
- His bomb flies as its own sprite (`proj/sapper_bomb`, fuse burning) instead of the generic shot.

## What changed in 0.17.3 (Greywall marches in its own colours)
- Animated sheets for Greywall (arbalester and bolt, pavise pikeman, heavy footman, templar novice, banner captain, the Sunlit Exorcist and her light, Iron Marshal Hadrik), the Priest Acolyte, Mother Mire and the Lantern Priest with his flame.
- The pavise pikeman uses its own sheet (`units/pavise_anim`, enemy field `anim`) instead of the undead pikeman form.
- The siege sapper no longer runs in and explodes: it stays back (range 120) and lobs bombs on a high arc that burst on impact (9 damage, 60 % to neighbours, every 2.2 s). Its sheet and `proj/sapper_bomb` come next from the art pipeline.

## What changed in 0.17.2 (the hamlet takes up arms)
- Ashen Hamlet foes now use their animated sheets: Torch Farmer, Village Guard, Archer Scout (with its arrow), Plague Hunter and Shieldman.

## What changed in 0.17.1 (the living get their new look)
- Enemies and bosses with an approved art-pipeline sheet now use it: idle, walk, attack (synced to its hit frame), death (bosses fall slower), and the heal row for healers. Frostgrave: militia recruit, torchbearer, pass warden, snow ranger, holy sister, frost paladin, Huntmaster Brann, Sir Aldren; Greywall: pavise pikeman. Ranged foes fire their own projectiles (warden bolt, ranger arrow, holy light). Foes without a sheet yet (the tracker wolf, Ashen Hamlet, the rest of Greywall) keep their old sprite and pick theirs up automatically once it lands in units/.

## What changed in 0.17.0 (relief armies, Blood Vials, Dark Knowledge)
- Relief armies: the crown retakes conquered regions 5 waves at a time (Ashen Hamlet every 40 h, Greywall every 25 h; Frostgrave never). Each arrival shrinks the region's tithe; the banner falls when all 30 waves are retaken. The region your legion stands in is defended.
- Reclaim siege: on the world map, "reclaim N waves" marches you back to re-clear the lost waves for a bounty, then returns you to the exact wave you left.
- Seals: the free seal holds a region for 6 h and comes back 24 h after use. A bought seal (€0.99) holds 12 h, and bought seals stack (12, 24, 36 h). The store item is a stub until Play Billing consumables are wired.
- World map: marching relief army markers with countdowns, lost waves on banners and the region card, the seal bar.
- Dev menu, time tab: relief tools (arrival now, away 24 h, refill free seal, +3 seals, clear lost waves).
- Blood Vials: beasts (6%) and armored foes (5%) drop one; every boss drops 2 + 2 per region. Fleshcraft research now costs vials (flesh binding 3, miasma 15, master stitching 60). Shown in the resource bar once earned; reset on succession.
- Dark Knowledge: +1 per finished research, +3 every 5 necromancer levels, and 3 + √sigils at each new reign. Kept forever. Paid for the permanent nodes (the dreaming dead 5, cartography 8, relic studies 12) and two new Ancient Dominion nodes: the old tongue (research +15%) and sovereign memory (tithes +25%).

## What changed in 0.16.3 (rim light)
- Rim light is now "glow only": a soft halo on the side facing the light, drawn into the bloom layer, so sprite pixels stay as drawn. Picked from a 5 style × 4 light comparison.
- Dev menu, time tab: rim light switch (current, soft, tinted, outer edge, glow only) to compare on device.

## What changed in 0.16.2 (Frostgrave fixes)
- The gatehouse arch holds a closed double door (no more gap), and the stray lantern in front of the left gate torch is gone.
- The innkeeper's startle is longer and clearer: a "!" over his head, the chamberstick lands on the step and sputters out while he stares at it, then he backs in and shuts the door.

## What changed in 0.16.1 (Frostgrave comes alive)
- **Living fire light:** Frostgrave's braziers, torches, lanterns and lamp posts are animated from the 3D scene: flames are hand-animated pixel fire and each light pool on the walls and snow grows and shrinks with it, out of sync with its neighbours. The live glow follows each flame's power.
- **Particles:** embers rising from every fire, brazier and chimney smoke, two layers of snowfall (behind and in front of the fighters) and twinkling glints on moonlit snow. Fewer on medium and low quality, none with reduce motion.
- **The Glimpse (visuals only):** every 40-90 s the innkeeper opens the inn door, peeks out with his candle, looks around and goes back in. Clicking him (startle, dropped chamberstick, keepsake) comes later; the dev menu can preview it.
- Rim key light now comes from the art pipeline's Frostgrave file.

## What changed in 0.16.0 (animated undead army, rim light)
- **Every undead unit is animated** from the art pipeline: rising from the grave (or gathering out of soul light), idle, walk, attack with the blow landing on the hit frame, death (falling apart, onto their face, or bursting) and, for the casters, a heal. Option A of each unit is the base look; the B and C designs (the future upgrade variants) can be previewed from the dev menu (time tab, "unit looks").
- **Own projectiles:** archers, wisps, acolytes and grave priests shoot the arrow, bolt, shard, flame, orb, page or toll drawn on their model, nose-first at the target.
- **Rim light:** every fighter and the necromancer catch a 1 px edge of the scene's key light on the side facing it (Frostgrave: cool moonlight from behind, upper left), plus a warm edge from the nearest fire, fading with distance. Scenes describe their key lights in bg_<id>.key.json (distant or point lights, several allowed).
- Depth scaling, moon and fire shadows apply to all the new units.

## What changed in 0.15.4 (the new necromancer)
- **New animated necromancer** from the art pipeline: rises out of a soul portal when you arrive in a region and after a breach, breathes and flickers at idle, gathers and throws on each cast (the soul bolt now leaves his palm on the release frame), recoils when the crypt is struck, and folds into his robes when the crypt is breached. Casts his own moon and fire shadows.
- The game now reads per-state animation sheets (one row per state with fps, loop, hit frame and emit point), so other sprites can move over one at a time.

## What changed in 0.15.3 (fire shadows)
- **Fires and lamps cast shadows too:** torches, campfires, lamps and the crypt's braziers each throw a shadow straight away from themselves, on top of the moon's. Strength fades with distance (far from a fire, no shadow), the nearer the fire the longer the shadow, and it flickers with the flame. A fighter between the moon and a fire gets two shadows; between two fires, three.

## What changed in 0.15.2 (cast shadows, crypt grounds)
- **Cast shadows:** the crypt, every fighter, the necromancer and the crypt's buildings throw a live shadow away from the scene's key light (the moon where a backdrop has one). Shadows fan out left and right from under the moon and follow each frame of animation. Off on low quality.
- **Crypt grounds** rearranged for the new crypt: braziers flank the door, the skull crown sits on the roof ridge, the yard and well stand by the west wall, and the chapel, reliquary, bone throne and graves move into the graveyard west of the crypt.

## What changed in 0.15.1 (wide Frostgrave, new crypt, camera drag, lights)
- **Battle camera:** starts on the necromancer; drag left and right to look over the whole backdrop.
- **Frostgrave** is now a wide, hand-painted moonlit valley from the art pipeline, with a soft breathing moon glow.
- **New crypt:** a rendered crypt with a shadow cast from the scene's lights, a warm glow layer and an animated portal.
- **Live lights:** fires flicker and lamps breathe (off with reduce motion or low quality).
- Mild depth scaling of units by their foot line; the crypt stays on its original line.

## What changed in 0.15.0 (Dominion, built battle stages)
- **Dominion** (prestige II, throne tab): after reign 5 with Greywall held, ascend for dominion shards; pick a doctrine (legion, rot, spectral, sovereign) and rank it; buy edicts. Kept across successions. Coronation is shown but not yet playable.
- **Battle stages:** the nine shipped backdrops are rebuilt as places (castle terraces, bridges, towers, streets, chapels, ramparts) instead of flat ground and horizon. Fixed the pine seam, the trunk gap and floating tree rows.

## What changed in 0.14.1 (challenges, dark contracts, map and tree fixes)
- **Challenges** (rites tab, after the first region): three a week, each 5–6 waves under altered rules (frenzy, ironclad, swarm, glass legion, silence, no spirits, champions, zeal, famine), in bronze, silver and gold (starting wave from your best). Your legion fights as it stands; the campaign position is kept and restored; a retreat just ends the attempt. Rewards: relic shards, essence, experience. New weekly decree: win 2 challenges.
- **Dark contracts** (rites tab, from the second reign): one pact per reign, signed while still in the first region: harder foes for +30% sigils, a holy choir for +40% souls, no spirits for +50% shards, no spells for +25% sigils. Breaking it forfeits the reward.
- **World map:** the legion walks the painted road; boss pins sit on their buildings; the Ashen Hamlet is a village by the road with its name on it; fixed a straight seam at the field edges; tiered pines and round broadleaf trees.
- **Battle pines** rebuilt from drooping, snow-laden boughs.

## What changed in 0.14.0 (the world to Aurelgard, three backdrops per region, necromancer talents)
- **World map:** repainted as one tall scroll from your crypt through eight regions to Aurelgard, the crown city, under the night sky (notes\WORLD.md on the PC). Hill-shaded land with cast shadows, glowing windows and fires, bloom, fog between regions, god rays. A live layer adds snow, embers, fireflies, dust and lanterns, flickering lights and drifting fog (off with reduce motion, halved on low quality). Lands not yet in the game sit under fog; Aurelgard is named at the top.
- **Battle backdrops:** every region has three (early waves, the mid boss stretch from wave 13, the boss from wave 25); Aurelgard has one per stage. The three current regions switch in battle; the five future ones are painted and kept in art/out until their content lands.
- **Necromancer level and talents:** experience from waves, bosses, conquest, research, orders and offline kills; levels are never lost. One point per level (to 60) across six branches (harvest, command, sorcery, fleshcraft, gravecraft, spiritweaving), three tiers and a mastery each, opened by points spent in that branch. Unbinding is free up to 5 points, then costs relic shards. Older saves get experience for the play they already did. Save version 6.

## What changed in 0.13.0 (daily orders and weekly decrees)
- **3 daily orders** (new at local midnight) and **3 weekly decrees** (new on Monday), picked from pools of 10 and 7:
  - Examples: slay N of the living, holy foes or beasts; clear N waves; raise N undead; cast N spells; defeat champions; bring back expeditions; begin studies; build; conquer regions; perform a succession; empower relics.
  - Targets scale with your best wave.
  - An order only appears once you've reached what it needs.
  - No two orders count the same thing.
  - The same day always gives the same orders.
- **Rewards:** each order pays shards, essence and corpses. Claiming all three dailies opens a dark chest; all three weeklies opens three.
- **Where they show:** on top of the codex tab, with a completion toast. An "orders N" chip on the HUD shows how many are ready to claim and opens the tab.
- **Survive succession:** progress is read from growing counters (`st.tally`), so orders and their progress carry over.
- Save version 5.
- New events: `objective_complete`, `objective_claim`, `objective_set`.

## What changed in 0.12.0 (pacing cadence, painted world map)
- **Pacing (owner's cadence: a big unlock on days 1, 3 and 5):**
  - The throne now also needs the **rite of succession**, a research of 16 real hours. It runs while you're away, and library and sigil speed-ups don't apply. You perform it once, and it stays for later reigns. Older saves that already beat the lantern priest keep their throne path.
  - Region rules start in **reign 3**.
  - Eternal crypts start after the **2nd succession** (was the 4th until 0.17.7).
  - Simulator, typical player: day 1 first region conquered, day 3 first succession, day 4 reign 3 with region rules, eternal crypts after week 1. Engaged players: first succession on day 2. The simulator now checks the CADENCE targets.
- **World map is a painted world** (`art/world_map.py` → `assets/worldmap.png`). From the bottom up:
  - your crypt
  - Frostgrave Pass: snow, pines, a frozen stream, the last guard's tower
  - Ashen Hamlet: burning farms, embers, smoke, Mother Mire's bog, the lantern chapel
  - Greywall Barricades: tents, barricades, the wall and its keep
  - fog beyond the wall

  Live markers sit on top: landmarks, your legion on the road, banners (bright when held, faded "held in reign N"), crypt levels, and fog over regions you haven't reached. Tap a region's plaque to see its card.

## What changed in 0.11.0 (conquest and the world map)
- **Conquest:** beating a region's last boss makes it yours for the reign. A ceremony card gives you a title (warden of the frozen dead, lord of cinders, breaker of the wall) and a tithe while you hold it: +10% souls, +15% corpses or +5% legion damage. It queues behind any open card, such as a relic drop.
- **Succession:** the villagers take the land back. The map keeps a faded banner, "held in reign N".
- **Region rules** from the second reign: deep snow (everyone slower, legion health +10%), choking smoke (ranged reach −20% on both sides, melee +10%), crimson eclipse (enemy healing +50%, legion damage +10%).
- **Eternal crypts** after the third succession: built in regions you once ruled, paid in relic shards (25 × level^1.5), up to level 10. They survive succession and add their region's tithe every reign.
- **World map:** a vertical road with the gate, the mid boss, the boss and your legion for each region, and fog beyond the wall. Opens from the new "map" chip and from the menu, which no longer has the region buttons. You march to a region from its card.
- Save version 4. Older saves count the regions they already passed this reign as held.
- New events: `region_conquered`, `map_open`, `eternal_crypt`.

## What changed in 0.10.5 (audience 13+)
- **Target audience 13+** (13–15, 16–17, 18+), decided by the owner. Ad requests no longer claim players are over the age of consent (tag unspecified) and ads are capped at teen rating (T). Still not child-directed; under 13 stays excluded (Families policy).
- **Feedback screenshot off by default:** players tick the box if they want to attach one.

## What changed in 0.10.4 (studio console integration, GAME_INTEGRATION.md)
- **Gift codes:** Menu → "redeem a code" (`/v1/codes/redeem`). Rewards the game understands: `theme_moonlit`, `vfx_spectral`, `shards_N` (1–500), `essence_N` (1–2000), `corpses_N`, `bones_N` (1–5000), `chest_N` (1–5), `surge_N` (5–240 minutes). Each code is granted once per install and kept on succession. Unknown rewards are refused.
- **Purchases:** with server checks on, the game acknowledges a purchase only after the backend confirmed it and the item was granted. An unconfirmed purchase is never acknowledged, so Play refunds it after 3 days. A purchase without a token is never granted.
- **Reports:** reports that can't be sent (offline or rate limited) are kept, without the screenshot, and sent on the next start. A fatal crash leaves a short note (type, message, top of the stack) that goes to the studio inbox as `kind: crash` on the next start. Reports no longer include the account id.
- **Analytics (studio event names):** `ad_reward_granted`, `purchase_granted` (product_id), `prestige` (layer, count), `level_start` and `level_end` (new best wave; success, duration_s), `earn_virtual_currency` and `spend_virtual_currency` (batched every 10 minutes and on pause), `code_redeemed`, `feedback_sent`. `ad_reward_earned` and `purchase` are gone. No analytics user id.
- **Consent Mode v2:** analytics storage is denied until Google's consent form answers: granted where consent isn't required, or with TCF purpose 1. Before 0.10.4 it was granted by default.
- **Crashlytics keys:** screen, wave, region, reign, save_version.

## What changed in 0.10.3
- A purchase that the studio backend reports as **already used by another account** (409 `token_already_used`) never unlocks and is never retried. The player is told to sign in with the account that bought it. A purchase Google can't confirm now says so, instead of "store not connected".
- Dev menu: "send test error" and "force native crash", to check Crashlytics.
- New analytics events: `tab_open` (store funnel) and `first_use` per system.
- Store listing wording: cloud save works through Play Games, Google or email sign-in. It doesn't use Play Games saved games.

## What changed in 0.10.2
- **Purchases fail closed:** an item unlocks only when api.z2six.dev confirms the purchase. If the server can't be reached the player sees "payment pending" and the game rechecks (30 s, 2 min, 10 min, 30 min, hourly, and on every start). Remote Config `live_config.verify_fail_open: true` is the emergency switch back to the old behaviour.
- **Upload key out of the source tree:** `android/local.properties` names it (`UPLOAD_STORE_FILE`, `UPLOAD_STORE_PASSWORD`, `UPLOAD_KEY_ALIAS`, `UPLOAD_KEY_PASSWORD`). The build refuses to run without it.
- **`npm run verify`** (in `game/`): type check, content validation, 26 unit tests, simulator smoke run, both web builds, dev-tool leak check, secret scan.
- **`npm run simulate`**: six player profiles over seven simulated days; result table in `docs/sim-latest.md` (now `notes\sim-latest.md` on the PC).
- **`tools/release.ps1`**: one command on the PC builds and checks the signed bundle and APKs.
- Project docs per the studio process (since 2026-12-01 they live in `C:\Programming\NecroImperium\docs\` on the PC, not in this repository).

## What changed in 0.10.1
- Firebase switched on: the operator's `google-services.json` files go to `android/src/prod/` and `android/src/dev/`, which turns on Analytics, Crashlytics and Remote Config (GA4 property 566179385).
- New `purchase` analytics event on a completed purchase (key events: tutorial_complete, first_succession, purchase, ad_reward_earned).
- Purchase checks on (`VERIFY_PURCHASES=true` in `android/local.properties`). While Google activates the server's access the check answers 502, and the game grants the purchase anyway; refunds reported by `/v1/purchases/voided` are revoked.

## What changed in 0.10.0
- **Account deletion** in the game (Menu → cloud save → delete account): deletes the cloud save and the Firebase account, asking the player to sign in again when Firebase requires it. Sign-out and deletion stop Play Games from silently signing back in.
- **Reminders** (opt-in, offered once after a long absence, toggle in the menu): crypt full, expedition back, daily chest. Local only, no server.
- **Analytics, crash reports and remote config** hooks: tutorial, waves, regions, successions, ads, purchases, offline claims; game errors become crash reports; remote ad caps, chest/offline multipliers, surge length, banner, events and a minimum version. They switch on when `android/src/prod/google-services.json` and `android/src/dev/google-services.json` exist; until then the build uses no-op stubs.
- **Purchase checks and refunds** through api.z2six.dev (`/v1/purchases/verify`, `/v1/purchases/voided`). Off until `VERIFY_PURCHASES=true` is set in `android/local.properties`.
- **Content restructure:** `game/src/content/` has one file per kind of content, a validator (`npm run check:content`, part of every build) and a how-to (`content/README.md`). The UI is split into `ui.ts`, `panes.ts` (drawer tabs) and `menus.ts` (menu, account, feedback).

## What changed in 0.9.0
- **Play Billing Library 8.0.0** (Play rejected 0.8.0 for using 7.1.1). versionCode 10.
- **Android 16:** targetSdk/compileSdk 36, AGP 8.9.1. Back button uses the new predictive-back callback (Android 16 no longer calls onBackPressed); with nothing open, back sends the game to the background.
- **Real AdMob IDs** in the store build; DEV keeps Google's test ads and registers the owner's test device. Ad requests are tagged as not child-directed, age of consent unspecified (audience 13+), and capped at teen-rated (T) ad content.
- Menu: **privacy settings** (Google's consent options, shown where required), **privacy policy** link, and how to request data deletion (privacy@z2six.dev).

## What changed in 0.8.0
- **AdMob rewarded videos** (Google Mobile Ads SDK 23.6.0) for the four optional placements: double offline earnings, soul surge, hasten, extra dark chest. No banners, no interstitials. Imperial Patronage still skips the video.
- **Consent first:** Google's consent form (UMP 3.1.0) runs before any ad loads, where the law requires it. When it applies, the menu shows "ad privacy settings" so players can change their choice.
- Uses Google's official **test** App ID and ad units until the real ones are put in `android/local.properties` (`ADMOB_APP_ID`, `ADMOB_OFFLINE2X`, `ADMOB_SURGE`, `ADMOB_HASTEN`, `ADMOB_CHEST`). The DEV build always uses test ads.

## What changed in 0.7.0
- **Google Play Billing** (store build): Play Billing Library 7.1.1, BILLING permission, live prices from Play, purchase flow, acknowledgement, pending payments, automatic restore on start and a "restore purchases" button in the shop. All products are one-time, non-consumable:
  `ni_imperial_patronage`, `ni_founders_coffin`, `ni_theme_moonlit`, `ni_vfx_spectral`.
  Purchases are checked on the device only (no server receipt check yet). The DEV build keeps the fake store.

## What changed in 0.6.0
- The store build is now **com.necroimperium.game** (the permanent Play package). It installs as a new app next to the old "Necro Imperium" alpha; bring progress over with cloud save. The DEV build keeps com.necroimperium.alpha.dev.
- **Play Games sign-in** (store build only): signs in silently at start, so new players get a cloud save with no button. Players already signed in with Google or email get Play Games linked to that account once. There's also a "play games" button in the cloud save menu.
- **Sign in with Google** is switched on (Web client ID in `game/.env`).
- **Menu → feedback / bug report**: bug or feedback, message, optional email, optional screenshot. Sent natively to the studio hub (api.z2six.dev). Needs `HUB_KEY=` in `android/local.properties`; without it the option is hidden.
- Added the INTERNET permission, which earlier APKs were missing (cloud save couldn't reach Firebase on the phone).

## What changed in 0.5.0
- Real Android build (Gradle, AGP 8.7.3), targeting Android 15 (SDK 35). Built on the PC: in `android/` run `gradlew.bat assembleDevRelease assembleProdRelease` (needs `local.properties` with `sdk.dir`).
- Sign in with Google for cloud save, through Android Credential Manager and Firebase. It shows up once `VITE_GOOGLE_WEB_CLIENT_ID` is set in `game/.env` and the Android apps are registered in Firebase with the alpha key's SHA-1.
- Same signing key as before, so it installs over 0.4.x and keeps the save.

## What changed in 0.4.1
- Cloud save is live (Firebase project necro-imperium): menu → cloud save. Verified against the real project: sign-up, upload, download, and that one account cannot read another account's save.

## What changed in 0.4.0
- Drag left/right on the battlefield to pan; after 6 s the camera eases back to follow the fighting. In landscape the drawer now opens with a swipe from the right edge (or the handle).
- The necromancer stands on the summoning circle in front of the crypt; the legion forms up further right.
- Spell effects redone: the bone wall is a row of skull-topped bone columns that bursts out of the ground, cracks when damaged and sinks away; plague leaves a bubbling poison pool with drifting toxic mist; soul burst gathers, detonates with a white core, a soul-fire shockwave, flying spirit skulls and a smouldering scorch mark.
- Undead now claw their way out of a fresh grave mound (spirits fade in) when raised, summoned or respawning.
- The crypt grounds grow with upgrades: soul well, chapel library (taller at 5), reliquary shrine, throne of night, graves per graveyard level, bone piles, standing stones around the circle, braziers, banner, palisade and a skull crown at crypt heart 20.
- You can't level unit types you don't have yet; it says "raise one first" and the level they will join at.
- Dev: 0.25x slow motion (slows the effects too) for inspecting animations.

## What changed in 0.3.0
- Every character now has drawn animation frames (2 idle, 4 walk, windup/strike/follow-through/recover). Each frame is re-drawn from the character's shapes rather than shifted, so bodies stay connected (fixes the 1-pixel hip gap).
- Idle legion stands in loose ranks across the lanes instead of one column; melee fighters spread around their target.
- New sound effects: hits, bone clacks, soul burst, explosions (new), raise, bone wall, plague, crypt thumps, with a compressor and a short reverb. Background ambience unchanged. Dev builds have a sound test under dev → grants.
- Cloud save (Firebase email + password) built and tested against a simulated server; switched on once the Firebase config is added (see below). A newer cloud save prompts "use cloud / keep this device". Uploads every 5 minutes and when the app goes to the background.
- 0.3.0 installs over 0.2.0 and keeps your save.

## Turning on cloud save
1. Firebase console: create a project, enable Authentication → Email/Password, create a Firestore database.
2. Firestore rules (Firestore → Rules):
```
rules_version = '2';
service cloud.firestore { match /databases/{db}/documents {
  match /{col}/{uid} { allow read, write: if request.auth != null && request.auth.uid == uid && (col == 'saves' || col == 'saves_dev'); } } }
```
3. Put the web config in `game/.env`: `VITE_FB_API_KEY=...` and `VITE_FB_PROJECT=...`, then rebuild. Dev and prod builds use separate collections.

## How to play
- The legion fights on its own. Kills give souls and gold; fallen enemies leave corpses.
- **Swipe up** (portrait) or **swipe left from the right half** (landscape), or tap the handle, to open the drawer. Swipe it down/right to close.
- **The drawer auto-hides after 6 s idle. Tap `pin` in the drawer header to keep it open**, or turn auto-hide off / change the delay (3, 6, 10 s) in `menu`.
- Tabs: legion (level up, raise new skeletons from corpses; x1/x10/max; hold a button to repeat), crypt (structures; crypt heart = legion capacity), research, relics, rites (expeditions), throne (succession prestige + sigil tree), codex, shop.
- Skills: raise, burst, wall, plague (rail on the right, or in the drawer). `auto` casting unlocks via research.
- If the crypt falls the legion retreats one wave and farms; tap `farming · advance` to push again.
- Bosses: huntmaster (w15) and Sir Aldren, the Last Guard (w30) in Frostgrave; Mother Mire and the Lantern Priest in the Ashen Hamlet; the Exorcist and Lord Hadrik at the Greywall barricades. Region 3 continues endlessly past wave 30.
- Offline: up to 8 h (more with research/sigils) at 60 % efficiency, measured from your own live income rate. Research and expedition timers keep running.

## Developer menu (Necro DEV only)
Tap `dev` (bottom right) or `menu` → dev.
- **time**: speed 1x/5x/10x/100x, pause; skip +1m/+10m/+1h/+8h (plays the real battle headlessly, a sim hour takes about a second); "away 10m/1h/8h/24h" runs the real offline-return path; autoplay bot.
- **profiles**: fresh game, Frostgrave w12, before Sir Aldren, Ashen Hamlet start, Greywall start, pre-succession, second reign. Reset save, corrupt-save backup test, export/import save string.
- **grants**: labelled test grants (resources, relics, regions, jump to boss, finish research/expeditions, kill all, crypt to 1 hp, restart tutorial, new day).
- **store**: simulated purchase sheet (success / cancel / store down) and simulated rewarded video (watched / closed early, toggle no-fill).
- **diag**: fps, frame time, entity counts, rates, offline projection. **state**: inspector for every save section and computed modifiers. **qa**: event/error log, copy or download as .txt (includes save string).

How dev tools are kept out of production: the dev code only loads through `if (__DEV_TOOLS__) import('./dev/dev')`. The prod build sets `__DEV_TOOLS__` to the literal `false`, so the bundler never emits the dev chunk, and `scripts/verify-prod.mjs` fails the build if any dev marker, fake provider, profile data or source map appears in `dist-prod`. Dev and prod also use different package names and save namespaces.

## Source layout
- `art/` Python pixel-art pipeline (sprites, icons, backgrounds, Vesper font). `python3 art/game_assets.py game/public/assets`
- `game/` TypeScript + Vite game (platform independent; the PC version can reuse it as-is in a desktop shell).
  `npm install`, `npm run serve` (dev in a browser), `npm run build:dev`, `npm run build:prod`, `npm run balance -- 4` (bot pacing log), `npx tsx scripts/make-profiles.ts`.
- `android/` WebView shell. `build-apk.sh dev|prod` builds without Gradle (what produced these APKs). `build.gradle` is an Android Studio project for the PC (flavors dev/prod, targetSdk 34); it has not been built yet.

## Status
**Implemented and tested in phone-sized Chrome (portrait 412×915 and landscape 915×412, WebGL):** Frostgrave look with lighting, bloom, fog, grading, grain and weather per region; 3 regions with their own backdrops; 13 undead types, 21 invader types, 6 bosses with named boss bar, timer and enrage; automatic combat with ranks, projectiles, healers, auras, corpses; 4 spells with auto-cast; gold, souls, corpses, bones, essence (refined), shards, sigils; 8 structures; 20 research nodes; 14 relics in 7 slots with signature boss drops; 4 expeditions; Throne Succession with a sigil tree; offline progress report with x2 claim; daily chest, optional rewarded placements with daily caps; supporter purchase and cosmetic hooks; save with checksum, backup slot, migration; 7-step tutorial; settings (auto-hide, delay, sound, numbers, shake, reduce motion, quality); procedural ambient audio and SFX; Android back closes modal, then drawer.
**Checked but not run on a phone:** both APKs verify with apksigner and aapt; the prod web bundle was loaded through the same virtual https origin the app uses and ran without errors. No Android emulator is available in my build environment, so first real-device run is yours.
**Partial:** audio is synthesized, no composed music; cloud save sign-in is email/password only (Google sign-in needs Google's Android library, which this build environment cannot download yet); balance tuned with a greedy bot (it clears region 1 in about 20 minutes and reaches the first worthwhile succession around 3.5 hours; real players will be slower); unit roster art for later units is simpler than the hero sprites.
**Deferred:** real Google Play Billing and an ad network (the interfaces and the prod "not connected" providers are in place), Google sign-in, PC build, localization, analytics, notifications.
**Blocked:** nothing hard. Store products need a Play Console listing before billing can be wired.
