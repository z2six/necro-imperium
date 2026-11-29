# Project master checklist: Necro Imperium

**Template 2.0 (29 Nov 2026), tailored 2026-11-29.** Rules: `AI_DEVELOPMENT_GUIDELINES.md` §2.6, 3, 4, 8. Evidence levels: E0 coded · E1 automated · E2 on device · E3 real service in test mode · E4 production. "Verify" means `cd game && npm run verify` on the build named.

| Project | Package ID | Tier | Stack | Current stage | Last updated |
|---|---|---|---|---|---|
| Necro Imperium: Idle Defense | com.necroimperium.game (dev: com.necroimperium.alpha.dev) | M (proposed, owner to confirm) | TypeScript + Vite in an Android WebView shell | 2 · Foundation (in progress) | 2026-11-29, source 0.10.2 |

Honesty note: this project started before the process docs existed. Rows marked **retro** were met in substance before the docs were written; their evidence is the thread history and the source zips, not a gate record.

## T · Triage and C · Concept (Gate C)

| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| C1 | Brief, competitor scan, go decision | Core | ✓ | N/A (retro) | Owner went straight to a full concept. No competitor scan on file; covered in part by ECONOMY.md §2 |
| C2 | Concept as `docs/CONCEPT.md`, systems tagged Launch/Later, Decided/Assumed | Core | ✓ | DOING | CONCEPT.md is the owner's GDD verbatim. Launch/Later tagging not done (see A4 list for what is built) |
| C3 | Concept audit | Core | ✓ | TODO | No written audit. Known gap: concept §26 pacing versus actual (ECONOMY.md §3) |
| C4 | Monetization inside the economy | If: commercial | ✓ | DONE | ECONOMY.md §1; concept §30–32 |
| C5 ★ | Unit economics low/base/high, break-even CPI | If: commercial | ✓ | DONE | ECONOMY.md §2: break-even CPI at 90 days $0.07 / $0.28 / $0.88. **Paid tier-1 acquisition does not pay back with this catalogue** |
| C6 | Player timeline | Core | ✓ | DOING | Concept §26 hour ranges; no day-by-day timeline yet |
| C7 | Tier, stack, asset pipeline | Core | ✓ | DOING | Stack and pipeline decided (DECISIONS). Tier M proposed, owner to confirm |
| C8 | Data inventory | Core | ✓ | DONE | docs/store/app-content-answers.md |
| C9 ★ | Platform rules checked; date | Core | ✓ | DONE | Checked on: 2026-11-29 (guidelines appendix A): API 36 ✓, Billing 8 ✓, 16 KB: no own native code (AdMob/Firebase AARs, see P1) |
| C10 | Long-lead items identified | Core | ✓ | DONE | Closed test 12×14 days, identity verification, payment profile, app-ads.txt crawl: see the operator request and the Owner queue in STATE.md |
| C11 | Checklist tailored, plan approved | Core | ✓ | DOING | This file. Owner approval pending |

## 0 · Prove (Gate 0)

| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| F1 | Run or skip Phase 0 | Core | ✓ | DONE (retro) | Replaced by the owner's Phase 1 visual mockups (concept §01) |
| F2 | Runnable proof with the real pipeline | If: Phase 0 | E2 | DONE (retro) | Frostgrave mockups → alpha running on the owner's phone |
| F3 | Measured what the proof was for | If: Phase 0 | E2 | N/A (retro) | Not measured; performance target set in AGENTS.md is Assumed |
| F4 | Appeal test | Opt | ✓ | N/A (not chosen) | |
| F5 | Owner chose a direction | If: Phase 0 | ✓ | DONE (retro) | Frostgrave visuals have priority (DECISIONS) |

## 1 · Alpha (Gate 1)

| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| A1 | AGENTS.md, STATE.md, DECISIONS.md, this file | Core | ✓ | DONE | 0.10.2 source. **No git repository yet**: source travels as zips; a local git history starts at 0.10.2 (Owner queue: private GitHub repo) |
| A2 | Single headless `verify` | Core | E1 | DONE (E1) | `npm run verify` → "VERIFY: OK" on 0.10.2, 2026-11-29 (type check, content, 26 tests, sim smoke, 2 builds, leak check, secret scan) |
| A3 | 1a core-loop checkpoint played and accepted | If: tier M/L | E2 | DONE (E2, retro) | Owner played the alpha on device in the thread (0.2.0 onwards) |
| A4 | Every Launch system works end to end with thin content | Core | E2 | DONE (E2) | Owner's device play plus browser tests; see the list below |
| A5 | Deterministic core, injected time/random/storage | If: game | E1 | DOING (E1) | Core separate from UI, headless sim works. **Gaps:** daily rollover and RNG seeds read `Date.now()` directly (overridable, not injected) |
| A6 ★ | Save versioned, atomic, backup, migration, survives kill | If: persistent data | E2 | DOING (E1) | Tests: checksum, backup fallback, tamper refusal, migration (test.ts). localStorage writes are per-key atomic. **Process kill and update-over not yet observed on device** (P5) |
| A7 | Simulator with profiles; targets in ECONOMY.md | If: progression | E1 | DONE (E1) | `npm run simulate`: 6 profiles × 7 days, docs/sim-latest.md. Targets mostly MISSED (see N6) |
| A8 | Monetization stubs in simulator | If: ads/purchases | E1 | DONE (E1) | Fake billing/ads in the dev flavor; products and ads in the simulator profiles |
| A9 | Event plan; call sites behind an interface | If: commercial | E1 | DONE (E1) | ECONOMY.md §6; `platform/telemetry.ts` `track`; foundtest.mjs records events |
| A10 | Dev controls compiled out of release | If: game | E2 | DONE (E2) | Dev menu on the dev flavor on device; `verify-prod.mjs` proves absence in prod output |
| A11 | Time safety: clock, offline cap, rollback, big numbers | If: idle | E1 | DONE (E1) | test.ts: offline cap, zero/negative elapsed, 1e300 finite. Rollback forward-jump is bounded by the 8 h cap (accepted risk) |
| A12 | Identity, server state, entitlements, package ID decided | Core | ✓ | DONE | DECISIONS 2026-11-28 |
| A13 | Later systems have data hooks | If: Later | E0 | TODO | Needs the Launch/Later tagging from C2 (doctrines, challenge mode, Dominion Shards, Eternal Crowns) |
| A14 | Independent gate audit | If: tier M/L | ✓ | TODO | Run the audit prompt in a fresh session before Gate 2 |
| A15 | Owner accepts the alpha baseline | Core | ✓ | DONE (retro) | Owner: "we now have an alpha, we've played around with it" (2026-11-29) |

**Launch systems** (built; all reached E2 on the owner's device in the alpha unless noted)

| System | Representative content in alpha | Status | Evidence |
|---|---|---|---|
| Battle and waves | 3 regions × 30 waves, 28 enemies, bosses | DONE (E2) | device play |
| Legion: summon, level, capacity | 14 units | DONE (E2) | device play |
| Spells | 5 (4 on the bar + auto-cast) | DONE (E2) | device play |
| Structures | 8 | DONE (E2) | device play |
| Research | 21 | DONE (E2) | device play |
| Relics and slots | 15 | DONE (E2) | device play |
| Expeditions | 5 | DONE (E2) | device play |
| Succession (prestige) and sigils | 9 sigil nodes | DONE (E2) | device play; test.ts succession test (E1) |
| Offline progress | 8 h cap | DONE (E2) | device play; test.ts |
| Daily chest, ad placements, store | 4 placements, 4 products | DONE (E2 dev fakes) | real services: see 2c/2d |
| Codex, settings, cloud save, feedback, reminders | | DONE (E2) | device play (reminders: E1 only) |

## 2 · Foundation (Gate 2)

### 2a · Distribution
| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| P1 ★ | Target API, billing version, 16 KB pages | Core | E1 | DONE (E1) | 0.10.2 vc 13 (2026-11-29, PC build): targetSdk 36 (aapt2), Billing 8.0.0, **no .so files in APK or AAB**, so 16 KB doesn't apply; zipalign -P 16 passes |
| P2 | One command builds a signed bundle; key outside the repo | Core | E2 | DONE (E2) | `tools\release.ps1` on the PC, 2026-11-29: verify OK → Gradle → apk-0.10.2 (AAB 7.3 MB), signer SHA-1 29:66:…:5A, package and vc checked. Key in `C:\Programming\NecroImperium\secrets\`. Upload to the track is the next step (service account, operator task 8). PC note: system PATH is ~17,500 chars; the build ran from a shortened PATH |
| P3 `[OP]` | Play app, App Signing, fingerprints | Core | E3 | DONE (E3) | App 4972979032999638756; app-signing SHA-1 2F:4B:0D:…:EF:09 (operator FYI) |
| P4 `[OP]` | Build installed from a Play test track on a device | Core | E3 | TODO | 0.9.0 is live on internal testing; **owner to install from the opt-in link and confirm** |
| P5 ★ | Update over the previous build keeps save and entitlements | Core | E3 | TODO | Test script in OPERATOR_REQUEST_2 / Owner queue: install vc 12 from Play, play, then update to vc 13 from Play |
| P6 ★ `[OP]` `[OWNER]` | Closed test ≥ 12 testers, 14 days | If: personal account after 13 Nov 2023 | ✓ | BLOCKED (owner/operator: account type unknown; tester recruiting) | Clock started: ___ |
| P7 `[OP]` | Draft store listing | Core | ✓ | TODO | Material ready: docs/store/listing.md, icon, feature graphic, 4 screenshots |
| P8 `[OWNER]` | Identity verification, payment profile | Core | ✓ | TODO (unknown) | Products are active, so a payment profile likely exists; operator to read back |

### 2b · Privacy and policy
| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| V1 ★ | Privacy policy matches data and SDKs; public; linked in app and listing | Core | E3 | DOING (E2) | Page live, linked in Menu. **Must be rechecked against app-content-answers.md** (AdMob location/IDs, feedback screenshot, purchase checks). Listing link pending (P7) |
| V2 ★ `[OP]` | Data safety form from the inventory, incl. deletion | Core | ✓ | TODO | Answers ready: docs/store/app-content-answers.md. Earlier draft by the operator to be replaced |
| V3 `[OP]` | Rating, audience, ads declaration, app access | Core | ✓ | TODO | Answers ready (same file) |
| V4 ★ | Account deletion: in-app + web link; data really deleted | If: accounts | E3 | DOING (E1) | In-app path built, browser test passes (foundtest). **Not yet run on device against real Firebase**; web URL = privacy page |
| V5 ★ | Consent before analytics/ad IDs in EEA/UK/CH; changeable | If: ads/analytics | E3 | DOING (E0) | UMP before ad load; analytics consent mirrors it; Menu entry. **Not observed on device with an EEA test geography** |
| V6 `[OWNER]` | Trader declaration, public contact | If: EU earnings | ✓ | TODO | Owner decision; operator can enter it |
| V7 | US age-signal rules checked | If: US | ✓ | TODO | Recheck at Gate R (appendix A) |

### 2c · Ads
| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| D1 `[OP]` | AdMob app and units; linked to analytics | If: ads | ✓ | DOING | App and 4 units ✓. **AdMob ↔ Firebase link not confirmed** |
| D2 | SDK; test IDs in debug, real only in release | If: ads | E2 | DOING (E1) | build.gradle flavors; adtest.mjs. Device observation of dev test ads pending |
| D3 ★ | Rewarded: complete, cancel, no fill, error, backgrounded; reward once | If: rewarded | E3 | DOING (E1) | adtest.mjs covers the JS side. **Device run with Google test ads needed** |
| D4 | Caps from the economy; remotely tunable | If: ads | E2 | DONE (E1) | AD_LIMITS + Remote Config `ad_limits` (bounds tested) |
| D5 `[OP]` | app-ads.txt published and matched | If: ads | E3 | TODO | Line: `google.com, pub-4518521739084425, DIRECT, f08c47fec0942fa0` at https://z2six.dev/app-ads.txt; developer website in the listing must be z2six.dev |
| D6 | Impressions and revenue per placement in analytics | If: ads | E3 | TODO | Needs the AdMob ↔ Firebase link (D1) |
| D7 | Other formats | If: used | E2 | N/A (rewarded only; no banners or interstitials) | |

### 2d · Purchases
| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| B1 `[OP]` | Products created; licence testers | If: purchases | ✓ | DOING | 4 products active ✓. **Licence testers not confirmed** |
| B2 ★ | Licence-tester purchase: success, pending, cancel, decline; granted once; survives restart | If: purchases | E3 | DOING (E1) | billtest.mjs + test.ts. **Device run with a licence tester needed** (test cards, no money) |
| B3 ★ | Every purchase acknowledged | If: purchases | E3 | DOING (E0) | Billing.java acknowledges. Proof = order shows "acknowledged" in the Order management / verify response |
| B4 ★ | Server-side verification; reuse rejected; server grants | If: purchases with value | E3 | DOING (E3 partial) | Route live (operator: made-up token → 404). Client fails closed (0.10.2, test.ts). **Token reuse across accounts: operator to confirm the backend stores tokens and rejects reuse** |
| B5 ★ | Refund removes the entitlement | If: purchases | E3 | DOING (E1) | `/voided` → `revokeEntitlement` (test.ts, foundtest). Device + console refund of a licence-tester order needed |
| B6 | Restore after reinstall | If: purchases | E3 | DOING (E1) | Restore on start + button. Device run needed |
| B7 | Catalogue is data; priced through the simulator | If: purchases | E1 | DONE (E1) | content/store.ts; simulator invariant "no product halves progress" |

### 2e · Measurement and operations
| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| M1 `[OP]` | Analytics project, config file | If: commercial | ✓ | DONE | Firebase necro-imperium, GA4 566179385, google-services.json for both flavors |
| M2 | Events arrive with version/cohort; funnel visible | If: commercial | E3 | TODO | Needs a DebugView check (trip 2) |
| M3 | Forced test crash appears with readable stack; alert | If: commercial | E3 | TODO | **No test-crash trigger yet**: add to the dev menu (next build) or use a JS error report; alert config by the operator |
| M4 | In-app feedback arrives in the dashboard | If: dashboard | E3 | DONE (E3) | Report sent from the dev build reached the hub earlier (thread); recheck in trip 2 |
| M5 | Telemetry to the owner's backend; app works when it is down | If: backend | E3 | N/A (no telemetry to the studio backend; Firebase only) | |
| M6 | Remote config validated, cached, defaults, outage | If: live tuning | E3 | DOING (E1) | applyConfig bounds tested; Firebase caches; defaults built in. Console-side fetch on device not observed |
| M7 ★ | Backend: per-app key, rate limit, validation, cost cap, alerts | If: server | E3 | DOING | Per-app key ✓, rate limit on reports ✓ (hub spec). Verify/voided rate limits, cost cap and alerts: operator to confirm |
| M8 ★ | No secrets in repo/client/logs; debug absent from release | Core | E1 | DONE (E1) | scan-secrets + verify-prod in verify (0.10.2). Hub key ships in the client by design (identifies the app only). **Older zips 0.2.0–0.10.1 in project files contain the old keystore and password** (private storage; recorded risk) |

### 2f · Identity and data
| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| S1 | Sign-in, sign-out, recovery; data per user | If: accounts | E3 | DOING (E2) | Email and Google sign-in worked on device earlier; Play Games silent sign-in on a Play-installed build not yet observed; Firestore rules per uid ✓ |
| S2 ★ | Cloud save: reinstall, second device, conflict, offline, upgrade | If: cloud save | E3 | DOING (E1) | Conflict prompt and upload are browser-tested. Device matrix still needed |
| S3 `[OP]` | Play Games project; achievements | If: PGS | E3 | DOING | Project + credentials ✓ (APP_ID 107840599257); **app-signing SHA-1 credential and publishing the PGS config not confirmed**; no achievements (not in scope) |
| S4 | Push/notifications | If: push | E3 | DOING (E1) | Local reminders only (no server push). Device delivery not observed |
| S5 | Report/block/moderation | If: UGC | E2 | N/A (no user-to-user content) | |

### 2g · Product readiness for the market test
| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| R1 | First session release quality; ~7 days of intended play | If: market test | E2 | **TODO: fails** | Simulator: engaged players finish all 3 regions and the first succession on day 1 (ECONOMY.md §3) |
| R2 | Performance on the named low-end device | Core | E2 | TODO | Device not named (Assumed target in AGENTS.md) |
| R3 | Small/large screens, cutouts, font scaling | Core | E2 | DOING (E2) | Portrait/landscape and phones checked in browser and on the owner's phone; font scale not checked |
| R4 | Content pipeline proven with a sample batch | If: Phase 3 | E1 | DONE (E1) | content/ + validator in every build (0.10.0) |
| R5 | Asset and SDK licences recorded | Core | ✓ | TODO | Assets are generated in code (art/ scripts, own font). SDK licences not yet listed |
| R6 | Audio plays, mixes, mutes, survives pause | If: audio | E2 | DONE (E2) | Synth audio with a mute setting on device |
| R7 | Independent gate audit | Core | ✓ | TODO | |
| R8 | Owner approves Gate 2 | Core | ✓ | TODO | |

### Operator trip plan
| Trip | When | Developer supplies | Operator does and returns | Request sent | Return received |
|---|---|---|---|---|---|
| 1 · Setup | Start of Phase 2 | (done in four unplanned rounds, see below) | Play app, Firebase, PGS, AdMob, products, hub, verify routes, Remote Config, GA4 | 2026-11-28/29 | 2026-11-29 |
| 2 · Verify + gaps | Now (0.10.2) | OPERATOR_REQUEST_2.md with test script | Listing draft, app content, closed test, app-ads.txt, licence testers, links, console evidence | 2026-11-29 | |
| 3 · Release | Gate R | | | | |

Unplanned trips
| Date | What was missing | Fix for the request template |
|---|---|---|
| 2026-11-28 | Products could not be created: no BILLING build uploaded yet | Upload a billing build in the same trip before products (8.2 order) |
| 2026-11-29 | Play rejected Billing 7.1.1 / targetSdk 35 | Check appendix A before building trip-1 bundle |
| 2026-11-29 | Firebase Analytics/Crashlytics/Remote Config and verify routes requested separately | List every Firebase product and backend route in trip 1 |

## M · Market test (Gate M)
| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| T1 | Budget, geos, duration, thresholds written; spend approved | If: market test | ✓ | TODO | Proposal in ECONOMY.md §5; owner decides |
| T2 `[OP]` | Limited release + campaign | If: market test | E4 | TODO | |
| T3 | Results with ranges | If: market test | ✓ | TODO | |
| T4 | Model updated | If: market test | ✓ | TODO | |
| T5 | Owner decision recorded | If: market test | ✓ | TODO | |

## 3 · Content and balance (Gate 3)
| ID | Requirement | Class | Needs | Status | Evidence / note |
|---|---|---|---|---|---|
| N1 | CONTENT_GUIDE | Core | ✓ | DOING | game/src/content/README.md (schemas, how to add); style references and acceptance criteria missing |
| N2 | Validator in verify | Core | E1 | DONE (E1) | check-content in verify |
| N3 | First batch approved before scaling | Core | ✓ | TODO | |
| N4 | Launch content complete vs concept volumes | Core | E2 | TODO | |
| N5 | Asset provenance manifest | Core | ✓ | TODO | |
| N6 | Simulator within targets; products and ads valued | If: progression | E1 | **TODO: 5 of 6 targets missed** | docs/sim-latest.md |
| N7 | Regression after each batch | Core | E2 | TODO | |
| N8 | Final balance pass (free, ads, paying) | If: game | E1 | TODO | |
| N9 | Performance and size with full content | Core | E2 | TODO | |
| N10 | Gate audit; owner accepts scope | Core | ✓ | TODO | |

## R · Release (Gate R) and L · Live
All rows TODO. Notes: L4 (one real production purchase by the owner, refunded) and L5 (real ad served, not clicked) need the owner's explicit approval at that time; nothing is spent before then.

## Service IDs (non-secret)
| Item | Value | Environment | Source |
|---|---|---|---|
| Package ID | com.necroimperium.game · dev com.necroimperium.alpha.dev | prod / dev | setup report 2026-11-28 |
| Play Console app ID | 4972979032999638756 | | setup report |
| Play App Signing SHA-1 / SHA-256 | 2F:4B:0D:18:51:39:44:AA:29:8F:71:39:2D:70:93:FD:77:84:EF:09 / 08:B4:0C:F7:A1:44:BF:60:E2:93:3F:1C:D5:E1:66:4E:93:BD:AA:15:7B:E9:54:A6:8F:F4:51:E3:E8:2D:0A:6E | prod | operator FYI 2026-11-29 |
| Upload key SHA-1 | 29:66:C7:98:6C:7B:09:A8:EB:87:A7:93:17:41:8E:38:90:97:B7:5A | all | keytool |
| AdMob app / units | ca-app-pub-4518521739084425~3252263459 · offline2x /1771981621 · surge /6832736618 · hasten /1011891735 · chest /9221554249 | prod | operator 2026-11-29 |
| Product IDs | ni_imperial_patronage 4.99 · ni_founders_coffin 2.99 · ni_theme_moonlit 1.99 · ni_vfx_spectral 1.99 (EUR, one-time) | prod | operator |
| Firebase / GA4 | project necro-imperium (107840599257), GA4 property 566179385, Android app 1:107840599257:android:5783d352bc960a4e76bac8 | | operator |
| Web OAuth client | 107840599257-fl5jkfm0ipm8adlvvbkqdc97hkbhlj5k.apps.googleusercontent.com | | setup report |
| Play Games APP_ID | 107840599257 | | setup report |
| Backend | https://api.z2six.dev: /v1/reports, /v1/purchases/verify, /v1/purchases/voided; app slug necro-imperium | | operator |
| Internal testing opt-in | https://play.google.com/apps/internaltest/4701603062133312848 | | operator |
| Secret locations (names only) | hub key: C:\Programming\GPOperator\.secrets\hub-app-keys\necro-imperium.txt · upload keystore: C:\Programming\NecroImperium\secrets\upload.keystore · passwords: android\local.properties | PC | |

## Waivers and exceptions
| Date | Row | What was waived or changed | Reason | Decided by |
|---|---|---|---|---|
| 2026-11-29 | C1, C3 (retro) | Process docs adopted mid-project | Proposed; owner to accept | developer proposal |

## Gate record
| Gate | Decision | Date | Audit run by | Notes |
|---|---|---|---|---|
| T / C | retro | 2026-11-28 | – | concept by owner |
| 0 (or skipped) | replaced by Phase 1 mockups | 2026-11-28 | – | |
| 1 | retro: alpha accepted | 2026-11-29 | not run | |
| 2 | open | | | |
