# State (rewritten each session) · 2026-11-29 · source 0.13.0 (versionCode 19)

**Stage:** 2 · Foundation, in progress. Gate 2 is **not ready** (rows below). Process docs adopted today; checklist tailored with retro entries.

## Verified now
- `npm run verify` → VERIFY: OK (26 unit tests, simulator smoke, prod leak check, secret scan).
- Play: app live on internal testing at 0.9.0 (vc 10); 0.10.1 (vc 12) built; 0.10.2 (vc 13) built with `tools\release.ps1` and checked (signer, package, targetSdk 36, no native code, AD_ID present) in `C:\Programming\NecroImperium\alpha\apk-0.10.2\`; next upload. Products active; App Signing on.
- Backend purchase verify route live (operator: made-up token → 404). Client now fails closed.
- Firebase Analytics, Crashlytics and Remote Config in the build, with config files from the operator.

## In progress
- Audience 13+ (owner decision): 0.10.5 built; operator trip 4 `docs/OPERATOR_REQUEST_4.md` (target audience, AdMob T rating, privacy Children section).
- 0.17.0 (vc 31): relief armies, reclaim sieges and seals (free 6 h, bought 12 h stacking; core/relief.ts), seal store stub; basic Blood Vials and Dark Knowledge; 13 new tests.
- 0.16.3 (vc 30): rim light default is "glow only" (bloom layer only); dev menu rim style switch.
- 0.16.2 (vc 29): Frostgrave v2 art (gate double door, lantern removed, 12 fire patches, 20-frame startle).
- 0.16.1 (vc 28): Frostgrave live layers (render/stagefx.ts): 14 fire/lamp patches with per-frame light levels, 12 particle emitters, Glimpse peek every 40-90 s (click/zoom/keepsake collection not built).
- 0.16.0 (vc 27): 39 animated undead forms (A base, B/C dev preview; content/forms.ts), per-unit projectile sprites, rim lighting from key.json (dir/point array) + nearest fire.
- 0.15.4 (vc 26): animated necromancer (per-state sheet: idle, cast, hurt, death, spawn); necro bolt released on the cast hit frame (0.25 s in). Spec: docs/ANIMATION_SPEC.md.
- 0.15.3 (vc 25): local point-light shadows (fires, lamps, braziers) on top of the moon shadow.
- 0.15.2 (vc 24): live cast shadows from the key light (moon) for crypt, units, props; crypt grounds rearranged for the new crypt.
- 0.15.1 (vc 23): wide Frostgrave from the art pipeline, rendered crypt with shadow/glow/portal, moon glow, camera drag, live lights. Further pipeline stages integrate as they arrive.
- 0.15.0 (vc 22): Dominion, doctrines and edicts; built battle stages for all 9 shipped backdrops. Next in the audit: capital and relief armies (awaiting owner answer on refill/seal), then formation/presets.
- 0.14.1: challenges and dark contracts; map markers on landmarks/road; new trees. Next in the audit: Dominion + doctrines (with Prestige III scaffolding), capital and relief armies.
- 0.14.0: tall world map to Aurelgard with live FX; 24 battle backdrops (3 per region); necromancer level and talents (next in the audit: challenges/contracts).
- 0.12.0: pacing cadence (days 1/3/5 for the typical player) and the painted world map. Systems audit: many design-doc systems missing (doc 'Necro Imperium: systems audit'); objectives done in 0.13.0; next is necromancer level and talents.
- Known: engaged players chain many short reigns after the first (15 reigns in 7 days in the simulator). Dominion (Prestige II) is the planned answer.

## Next three actions
1. Done: 0.10.3 live on internal testing; rating now PEGI 7 / IARC 7+ (return 2b).
2. Operator: OPERATOR_REQUEST_4 (13+ audience, 0.10.5 upload). Trip 3 done.
3. Owner: docs/DEVICE_TEST.md on the phone, then paste the log to the operator (trip 2 Part 2) → E3 evidence for P4, P5, B2–B6, D3, M2, M3, S1, S2, V4, V5.
4. Balance pass proposal for the owner: pacing misses in ECONOMY.md §3 (first succession on day 1). This must be fixed before a market test.

## Known defects and risks
- Pacing: content lasts about one day for engaged players (simulator). Blocks R1 and a meaningful market test.
- Commercial: the catalogue caps revenue per payer at €11.46; break-even CPI is $0.07–$0.88. Paid tier-1 UA does not pay back.
- Daily rollover and RNG seeds read the device clock directly (A5 gap). Clock-forward exploit bounded by the 8 h offline cap.
- Firebase browser API key has no application restriction (setup report). It can't be Android-restricted, because the WebView calls REST. Firestore rules limit each user to their own document. App Check is the later fix.
- Old source zips (0.2.0–0.10.1) in project files contain the old keystore and its password.
- Not a git repository until 0.10.2 (local history starts there).

## Owner queue (only the owner can do these)
1. Install from the internal-testing opt-in link and run the short device test script (about 30 min) → P4, P5, B2–B6, D3, S1, S2, V4, V5.
2. (Closed test dropped by the owner; no production release planned.)
3. Confirm: tier M; target audience 16+; contact email for the listing; countries; whether to fix pacing before or after a market test.
4. Create a private GitHub repository for the source (optional but recommended) and tell me its name.
5. Decide on the commercial levers (ECONOMY.md §2) before any ad spend.
