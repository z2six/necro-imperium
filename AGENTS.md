# AGENTS.md: Necro Imperium: Idle Defense

Last updated 2026-12-05 · Coordinator · **Pipeline: 2.11** (`AI_DEVELOPMENT_GUIDELINES.md`, `TOKEN_EFFICIENCY.md` 1.12, `ENTRY_GAME_COORDINATOR.md` 2.11). Thread roles and the files each owns: the project folder's `AGENTS.md` (`C:\Programming\NecroImperium\AGENTS.md`).

How to work in this repository. Rules: `AI_DEVELOPMENT_GUIDELINES.md` (studio process, binding). Project documents live only on the owner's PC in `C:\Programming\NecroImperium\docs\` (studio docs layout, `C:\Programming\DevManagement\Process\PROJECT_DOCS_LAYOUT.md`): product `MASTER_GAME_DESIGN_DOCUMENT.md`, status `STATE.md`, decisions `DECISIONS.md`, gate tracker `PROJECT_MASTER_CHECKLIST.md`, economy `ECONOMY.md`, art rules `MASTER_ART_DIRECTION_DOCUMENT.md` (MADD), operator trips in `operator\`. Working documents (WORLD, ENTITIES, ANIMATION_SPEC, ALPHA_SYSTEMS, ART_INVENTORY, DEVICE_TEST, sim-latest, store) are in `C:\Programming\NecroImperium\notes\`, next to `docs\`. This repository keeps no copies of them.

## Stack and layout
- **Game:** TypeScript + Vite, canvas renderer, no engine. `game/`
  - `src/core/`: deterministic logic (state, battle, economy, save, live config). No DOM.
  - `src/content/`: all game data, one file per kind, validated by `content/validate.ts` (see `content/README.md`).
  - `src/platform/`: native bridge wrappers: billing, ads, cloud save (Firebase REST), purchase verify, telemetry, reminders.
  - `src/ui/`, `src/render/`: DOM UI and canvas rendering.
  - `src/dev/`: developer menu, fake store and ads, bot, test profiles. **Only imported behind `__DEV_TOOLS__`**. The prod build must not contain it (`scripts/verify-prod.mjs` enforces this).
- **Android shell:** `android/` (Gradle, AGP 8.9.1, compile/target SDK 36, min SDK 24). A WebView serves the web build from `https://appassets.necroimperium/` and exposes `window.NecroNative` (`src/gradle/java/.../MainActivity.java`).
  - Flavors: `dev` = `com.necroimperium.alpha.dev` (dev menu, fake store, test ads) · `prod` = `com.necroimperium.game` (the Play app).
  - Native modules: `Billing.java` (Play Billing 8), `Ads.java` (AdMob + UMP), `Hub.java` (studio backend), `Notify.java` (local reminders), `Telemetry.java` (Firebase; `telemetry-on/off` source sets).

## Commands
| What | Command |
|---|---|
| **Verify (run before every commit and handover)** | `cd game && npm run verify` |
| Unit tests only | `npm run test` |
| Economy simulator, 6 profiles × 7 days → `C:\Programming\NecroImperium\notes\sim-latest.md` (or the path in `SIM_OUT`) | `npm run simulate` |
| Dev server in a browser | `npm run serve` |
| Release build on the PC (verify + signed AAB + APKs + checks) | `powershell -ExecutionPolicy Bypass -File tools\release.ps1` |
| Browser flow tests with a mocked bridge (needs Playwright) | `node billtest.mjs`, `adtest.mjs`, `foundtest.mjs`, `settest.mjs`, `pgtest.mjs`, `tabtest.mjs` (repo root) |

`verify` = type check → content validation → unit tests → simulator smoke run → prod build + dev-leak check → dev build → secret scan. It exits non-zero on any failure.

## Configuration (one place each)
- `android/local.properties` (never committed, never printed): `sdk.dir`, `HUB_KEY`, `VERIFY_PURCHASES=true`, `UPLOAD_STORE_FILE`, `UPLOAD_STORE_PASSWORD`, `UPLOAD_KEY_ALIAS`, `UPLOAD_KEY_PASSWORD`. Optional AdMob overrides `ADMOB_*`.
- Upload keystore: outside the source tree (on the PC: `C:\Programming\NecroImperium\secrets\upload.keystore`). Play App Signing holds the app signing key.
- `game/.env` (not packaged): `VITE_FB_API_KEY`, `VITE_FB_PROJECT`, `VITE_GOOGLE_WEB_CLIENT_ID` (public client identifiers).
- `android/src/{prod,dev}/google-services.json`: Firebase config from the operator (ships in the app, not secret).
- Non-secret service IDs: `docs\PROJECT_MASTER_CHECKLIST.md` (PC) → *Service IDs*.
- Remote values: Firebase Remote Config `live_config` (validated in `platform/telemetry.ts` `applyConfig`), `events`, `min_version_code`.

## Invariants
- Purchases **fail closed**: grant only on a server-confirmed `purchased`. Never grant on an ambiguous answer (`platform/verify.ts`).
- Every purchase is acknowledged by the shell; entitlements are granted once (`Game.grantEntitlement`) and survive succession.
- Saves: checksummed, versioned (`state.ts` `SAVE_VERSION`, `migrate`), previous good copy kept as a backup. Never overwrite a good save with one that fails its checksum.
- Dev and prod use separate save namespaces. Dev tooling never ships in prod.
- Rewarded ads are optional, capped per day (`content/store.ts` `AD_LIMITS`, remotely tunable), and never interstitial. Nothing is sold that the concept §32 says must never be sold.
- Any change to prices, products, ad rewards or progression values needs `npm run simulate`, and its table is written to `notes\sim-latest.md` on the PC with it.
- No secrets in the repository, logs or docs. The scan in `verify` enforces it.

## Device targets (Assumed until the owner names a device)
- Low-end target: Android 8, 2 GB RAM, Snapdragon 4xx class. Battle at ≥ 30 fps, cold start to a playable screen ≤ 5 s, memory ≤ 300 MB.
- Layouts: 16:9 to 21:9 phones, notches and cutouts, system font scale up to 130 %.

## Developer workflow (know-how, keep current)
**Release a local alpha (cloud session, PC via folder tools + Remote Control).** Nothing is ever uploaded.
1. Bump `game/package.json` version and `android/build.gradle` versionCode (+1) / versionName `'X-alpha'`; add a "What changed in X" section at the top of `README.md` (line 1 holds the version too).
2. `cd game && npm run verify`, commit (`git pull --rebase origin main` first, never force-push), `git -c push.negotiate=true push origin HEAD:main`.
3. Zip the repo including `.git`: `(cd necro && { git ls-files; find .git -type f; } | sed 's#^#necro/#') | zip -q necro-src-X.zip -@`, copy it to the project files `necro-alpha/`, wait ~10 s and compare sha256 (network mount).
4. Commit the zip to `C:\Programming\NecroImperium\alpha\`. With `device_bash` in `alpha`: create the next free `tmpNNN` folder, unzip there, `mv necro ../necro-alpha-X`, `mkdir -p android/src/dev android/src/prod`, copy `android/local.properties`, both `google-services.json` and `game/.env` from the previous `necro-alpha-*` (never print them).
5. Start Remote Control on the project folder `C:\Programming\NecroImperium` (never `C:\Programming` itself) and have it run `tools\release.ps1` in `necro-alpha-X` with JDK 21, a shortened PATH, Start-Process with logs in a new `tmpNNN`; it confirms versionCode/versionName and the signatures. Outputs go to `alpha\apk-X\`. Stop Remote Control afterwards.
6. Update `docs\STATE.md` (Latest build, New in, Owner queue) on the PC.

**Release directly on the PC (Remote Control session in `C:\Programming\NecroImperium`).** No zip or upload round trip:
1. Next free `alpha\tmpNNN`; `git clone -q necro-alpha-<prev> tmpNNN/necro`, set `origin` to GitHub, `git fetch`, `git checkout -B main origin/main`, then cherry-pick any local-only commits of the previous folder (a plain `pull --rebase` in the clone dropped them once; check `git log`); `mv` it to `necro-alpha-X`; copy `android/local.properties`, both `google-services.json` and `game/.env` from the previous folder (never print them).
2. `npm ci` fails in Claude's shell (`'node' is not recognized` from cmd). If `package-lock.json` is unchanged (compare ignoring CRLF), copy `game/node_modules` from the previous folder instead.
3. Verify from Git bash: `npm run verify --script-shell="C:\Program Files\Git\bin\bash.exe"`.
4. Bump as in step 1 above; commit, and push to `main` at the end of the working session (pipeline 2.11; never force-push).
5. Build from PowerShell in the background with JDK 21 and a short PATH: `$env:JAVA_HOME='C:\Program Files\Eclipse Adoptium\jdk-21.0.9.10-hotspot'; $env:Path="C:\Program Files\nodejs;$env:JAVA_HOME\bin;C:\Windows\System32;C:\Windows;C:\Windows\System32\WindowsPowerShell\v1.0;C:\Program Files\Git\cmd"`, then `powershell -ExecutionPolicy Bypass -File tools\release.ps1 *> ..\tmpNNN\release.log`. The short PATH is what lets cmd find node. Ends with `== OK: ...apk-X`.
6. foetest on the PC: no `playwright` in this repo; make a patched copy in `tmpNNN` with `sed`: import from `file:///C:/Programming/ReviewDesk/node_modules/playwright/index.mjs`, `dir` = this folder's `game/dist-dev`, Chrome `C:/Program Files/Google/Chrome/Application/chrome.exe`, shots into `tmpNNN/shots`. The battle sits at y ≈ 430-560 of the 412x915 shot.

## Conventions and traps
**Conventions.**
- Game data only in `game/src/content/*.ts`, one file per kind, checked by `content/validate.ts` (in `verify`). Enemy `sprite` must exist in the atlas; `anim` names a sheet when it differs.
- `core/` is deterministic and DOM-free (seeded `rng.ts`); UI and render read state, never own it. Save changes bump `SAVE_VERSION` with a `migrate` step.
- Dev tooling only behind `__DEV_TOOLS__`; prod stays free of `src/dev/` (`verify-prod.mjs`).
- One owner per file (guidelines 1.5): art and audio folders, `art-pipeline/` and the MADD/MSDD belong to Art and Sound; balance numbers (`content/store.ts` prices and rewards, `ECONOMY.md`) to Balance. Developer wires them in, never redraws or retunes.
- Each build is its own folder `alpha/necro-alpha-X` and `alpha/apk-X`; `README.md` holds the per-build "What changed in X".
- **Testing (pipeline 2.7, still in force):** `verify` on every commit; otherwise only the test-map checks for the areas the diff touches. No full smoke run, full UI walkthrough or full test suite without the owner's OK: ask in one line with the reason and rough cost. Last full smoke run: `docs/STATE.md`.
- Anything in Play Console, Firebase, AdMob, Google Cloud, Cloudflare or the Z2SIX API config goes into the next operator request (`docs/operator/`), never done directly (guidelines 1.1a).

**Traps.**
- While Remote Control runs, the folder tools are withheld; after stopping it they may come back only later (or be blocked by a permission rule): do the folder steps before starting it, or ask the owner to re-allow them.
- Deletes on the PC are not allowed: move old things into a new `tmpNNN` folder instead.
- `docs/` and `notes/` live only on the PC (see the top of this file); the repo keeps no copies. Art owns `game/public/assets/` promotions, `art-pipeline/` and `docs\MASTER_ART_DIRECTION_DOCUMENT.md`; Developer only wires art in code.
- Enemy sheets wire themselves: `render/assets.ts` loads `units/<anim ?? sprite>_anim` for every ENEMIES/BOSSES entry and its attack projectile from `units/proj/<sheet>_<projectile>`. Set `anim` on the enemy when the sheet name differs from the atlas `sprite` (the content check requires `sprite` to be in the atlas; e.g. pavise pikeman: `sprite: 'pikeman', anim: 'pavise'`). Missing sheets show as harmless 404s at start-up.
- Lobbed shots: enemy field `lob` (arc factor) makes ranged attacks `kind: 'bomb'` projectiles with `arc`/`d0`; they burst with the explode fx.
- **Running checks from Claude's shell on the PC:** `npx`/`tsx` are not on PATH. Use `export PATH="/c/Program Files/nodejs:$PATH"` then `node node_modules/typescript/bin/tsc --noEmit -p .`, `node node_modules/tsx/dist/cli.mjs scripts/check-content.ts`, `... scripts/test.ts`, `... scripts/simulate.ts --smoke`. A whole `npm run verify` (it builds prod and dev) was blocked once by the auto-mode permission check: ask the owner, run the parts above meanwhile.
- **Unlock order:** `core/unlocks.ts` holds the triggers (sticky in `st.unl`, kept through succession); every gate number lives in `content/gates.ts` (Balance's). Wave gates stay on the entries (`unlockGw`, 0-based global wave). Per-region boss and elite waves: `regions.ts` `bossAt`, `eliteAt`, `waveSize`. Unit tests build `Game` with every system open; use `BaseGame` to test gates.
- **Enemy traits:** `trait` on each enemy (ENTITIES §3); counters in `content/traits.ts` `traitMult`, read from how the attacker fights, so new units and B/C forms count without a list.
- `npm run simulate` writes to `C:/Programming/NecroImperium/notes/sim-latest.md` only when that folder exists (set `SIM_OUT` elsewhere).

**Visual checks (cloud).** After `verify` (it builds `game/dist-dev`): `FOES=id,id,... node foetest.mjs` spawns up to 8 foes against undead and writes `shots/foe-0..9.png`; `rimtest.mjs` and `relieftest.mjs` cover rim light and relief armies. Downscale or crop before looking.

## Test map (targeted checks; browser scripts in the repo root, PC copies per the steps above)
| Area | Main files | Targeted check |
|---|---|---|
| Core rules, economy, saves | `core/state.ts`, `save.ts`, `game.ts`, `necro.ts` | `npm run test` (in `verify`); progression values: `npm run simulate` (Balance; `SIM_ONLY=id,id` for chosen profiles, the whole run needs the owner's OK) |
| Content data | `content/*.ts`, `validate.ts` | `tsx scripts/check-content.ts` (in `verify`) |
| Battle, units, enemies | `core/battle.ts`, `content/units.ts`, `enemies.ts`, `render/assets.ts` | `fighttest`, `atktest`, `unittest`, `FOES=... foetest` |
| Art wiring, stages, light | `render/scene.ts`, `stagefx.ts`, `post.ts`, `game/public/assets/` | `stagetest`, `rimtest`, `bgtest`, `foetest` |
| World map, regions, relief | `ui/worldmap.ts`, `content/worldmap.ts`, `core/relief.ts` | `maptest`, `relieftest` |
| Heroes, talents, challenges, dominion | `ui/talents.ts`, `content/talents.ts`, `challenges.ts`, `dominion.ts` | `herotest`, `taltest`, `chaltest`, `domtest` |
| Store and purchases | `platform/monetization.ts`, `verify.ts`, `content/store.ts`, `Billing.java` | `billtest`, `foundtest`, purchase unit tests |
| Ads | `platform/monetization.ts`, `Ads.java`, `AD_LIMITS` | `adtest` |
| Menus, settings, tabs, codes | `ui/ui.ts`, `menus.ts`, `panes.ts` | `settest`, `tabtest`, `pgtest`, `codetest` |
| Cloud save, telemetry, native bridge | `platform/cloud.ts`, `telemetry.ts`, `native.ts`, `MainActivity.java` | `cloudtest`; native changes: release build plus an on-device check by the owner |

## Forbidden without the owner
Publishing anything, spending money, real purchases, clicking live ads, changing product IDs or prices, deleting data or console items, adding SDKs or paid services, changing the concept.
