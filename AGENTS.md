# AGENTS.md: Necro Imperium: Idle Defense

How to work in this repository. Rules: `AI_DEVELOPMENT_GUIDELINES.md` (studio process, binding). Project documents live only on the owner's PC in `C:\Programming\NecroImperium\docs\` (studio docs layout, `C:\Programming\DevManagement\Process\PROJECT_DOCS_LAYOUT.md`): product `MASTER_GAME_DESIGN_DOCUMENT.md`, status `STATE.md`, decisions `DECISIONS.md`, gate tracker `PROJECT_MASTER_CHECKLIST.md`, economy `ECONOMY.md`, art rules `CONTENT_GUIDE.md`, operator trips in `operator\`. Working documents (WORLD, ENTITIES, ANIMATION_SPEC, ALPHA_SYSTEMS, ART_INVENTORY, DEVICE_TEST, sim-latest, store) are in `C:\Programming\NecroImperium\notes\`, next to `docs\`. This repository keeps no copies of them.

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

## Forbidden without the owner
Publishing anything, spending money, real purchases, clicking live ads, changing product IDs or prices, deleting data or console items, adding SDKs or paid services, changing the concept.
