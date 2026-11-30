# Decisions (append only)

Format: date · decision · reason · who decided. Reconstructed entries before 2026-11-29 come from the project thread.

- 2026-11-28 · Stack: TypeScript + Vite in an Android WebView shell, no engine · fast iteration on the Frostgrave pixel-art look, tiny APK, headless logic for simulation · developer, owner accepted the alpha
- 2026-11-28 · Phase 0 replaced by Phase 1 mockups (owner's "visual exploration" phase in concept §01); Frostgrave visuals have priority · owner
- 2026-11-28 · Drawer auto-hide is a setting that can be turned off · owner
- 2026-11-28 · Dev tooling is physically excluded from the prod build (separate chunk, leak check) · owner requirement
- 2026-11-28 · Final package ID `com.necroimperium.game`; dev flavor `com.necroimperium.alpha.dev` · developer, Play app created with it by the operator
- 2026-11-28 · Identity: Firebase Auth (Play Games primary and silent, Google and email as alternatives), cloud save in Firestore. Entitlements live in Play and are restored from Play on every start, not from the cloud save · developer, owner agreed to Play Games sign-in
- 2026-11-28 · Monetization: four one-time non-consumable products (patronage €4.99, founder's coffin €2.99, two cosmetics €1.99); four optional rewarded placements with daily caps; no interstitials, banners, premium currency or loot boxes · concept §30–32 (owner) and developer
- 2026-11-29 · Play Billing Library 8.0.0 and targetSdk 36 · Play requirement (0.8.0 rejected)
- 2026-11-29 · Feedback, purchase verification and refund (voided) checks go through the studio backend api.z2six.dev with a per-app key · guidelines 7.3 / 11, operator built the routes
- 2026-11-29 · Firebase Analytics, Crashlytics and Remote Config; analytics consent mirrors the UMP choice; ad-related consent types denied · developer
- 2026-11-29 · Account deletion in the game (Menu → cloud save → delete account) and by email to privacy@z2six.dev · Play policy
- 2026-11-29 · **Purchases fail closed.** Replaces "grant when the verify server is unreachable". Unconfirmed purchases show as pending and are rechecked with backoff and on every start; Remote Config `live_config.verify_fail_open` is an emergency switch, off by default · guidelines 5.5, operator recommendation, owner relayed it
- 2026-11-29 · Upload keystore moved out of the source tree; passwords only in `local.properties` · guidelines 5.7
- 2026-11-29 · Tier proposed: **M** (one developer agent, commercial intent, paid acquisition planned per the concept). Market test before mass content therefore strongly recommended · developer proposal, **owner to confirm**
- 2026-11-29 · Pacing targets in `docs/ECONOMY.md` are proposals (Assumed) except the concept's §26 hour ranges · developer proposal, **owner to confirm**
- 2026-11-29 · No closed testing for now · owner (trip 2). Personal account: production access may require it (checklist P6)
- 2026-11-29 · Purchase token bound to the first signed-in account; a reused token (409 token_already_used) is never granted or retried · operator built it, developer integrated it in 0.10.3
- 2026-11-29 · Content rating: all enemies are armed combatants, so the rating is resubmitted with "defenceless characters: No" · developer (content check)
- 2026-11-29 · AGP 9 / R8 shrinking not now: the app is a WebView with little Java and reflection-called JavaScript bridges, so R8 brings a small gain for real risk. Revisit at Gate R · developer
- 2026-11-29 · Closed test (12 testers / 14 days) dropped entirely and no production release planned; the app stays on internal testing · owner
- 2026-11-29 · Adopted the studio console guide (GAME_INTEGRATION.md): studio event names replace ad_reward_earned/purchase; ack after server confirmation; gift codes; report retry queue and crash notes; Consent Mode v2 defaults to denied; no analytics user id; no account id in reports · owner asked for full integration
- 2026-11-29 · No backend error alerts (Cloudflare has none for free); GA4's default 'purchase' key event stays at 0 because the game sends purchase_granted · operator return 3, no-spend rule
- 2026-11-29 · Owner's current position (not final): a fast first succession is acceptable if content production can keep engaged players busy for weeks; pacing is to be solved mainly through content volume in Phase 3, not by slowing the early game. Target audience 16+ to be confirmed after the explanation · owner
- 2026-11-29 · Target audience 13+ (13–15, 16–17, 18+), not 16+; ads tag 'under age of consent' set to unspecified (0.10.5). Under-13 not chosen yet: Families policy cost explained to the owner · owner rejected 16+
- 2026-11-29 · 13+ confirmed by the owner. Ads capped at teen rating (T); feedback screenshot off by default; operator request 4 sets Play target audience, AdMob rating and blocked categories, privacy 'Children' section · owner: "we're definitely going to go with 13 plus"
- 2026-11-30 · Conquest and world map (0.11.0). Conquering a region gives a title and a tithe for the reign. The villagers retake it at succession (owner's story), and the map keeps a faded banner. Region rules apply from reign 2. Eternal crypts, built after the 3rd succession, survive succession: built now, but kept out of week 1. Big unlocks come on days 1, 3 and 5, not daily · owner: "we can go ahead and build this"
- 2026-11-30 · Pacing cadence implemented: a 16-hour real-time rite of succession gates the first throne (the typical player's first succession lands on day 3, the engaged player's on day 2). Region rules from reign 3 (day 4–5). Eternal crypts after the 4th succession (after week 1). The world map becomes a painted pixel-art world with live markers · owner: "why didn't you implement this", "the world is just like an empty UI"
- 2026-11-30 · Systems audit: not all design-doc systems exist. Build order: objectives → necromancer talents → challenges/contracts → Dominion + doctrines (with Prestige III scaffolding) → formation/presets → collections/mausoleum/champion capture → plague lab/blood vials/dark knowledge/crafting → live events/endless/mastery stars → Prompt 3 content · doc 'Necro Imperium: systems audit'
- 2026-11-30 · Daily orders (3, midnight) and weekly decrees (3, Monday) built (0.13.0), audit step 3 of the build order · owner: "Proceed"
- 2026-11-30 · 0.14.0: world map is one tall scroll of 8 regions up to Aurelgard (art + live FX, same pixel size); 3 battle backdrops per region (switch at waves 13 and 25) + 1 per capital stage · owner: "doesn't need higher resolution… Octopath… design the map first, then the backgrounds"
- 2026-11-30 · Necromancer level + talents: level never resets; 1 point/level to 60; 6 branches × (3 tiers + mastery), tier gates 0/5/10/15 points in branch; respec free ≤5 points else shards. Pacing (sim): typical lv 10 on day 3, lv 20 by day 11
- 2026-11-30 · Relief armies refined (owner proposal, under discussion): +5 waves retaken per arrival until full; full refill ≈10 days (Ashen Hamlet) to 24 h (beside the capital); free 24 h seal recharging daily, optional $0.99 seal pack
- 2026-11-30 · 0.14.1: challenges (weekly board of 3 from 7, 5–6 waves, bronze/silver/gold at best×0.85 −12/0/+12, mutators) and dark contracts (1 per reign, signed in region 1 from reign 2). Sim: typical cadence still d1/d3/d5 with one challenge attempt a day
- 2026-11-30 · Perspective backdrops: trial only (art/out/persp), awaiting owner's pick; map markers now tied to painted landmarks and the road
