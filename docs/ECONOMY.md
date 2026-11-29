# Economy: model, targets, simulator, measurement

Labels: **[fact]** verified, **[bench]** published benchmark (guidelines appendix B, 29 Nov 2026), **[est]** estimate, **[Decided]** owner, **[Assumed]** proposal awaiting the owner.

## 1. What is sold, what ads reward, what is never sold
| Item | Type | Price | What it gives | Value in play time (simulator) |
|---|---|---|---|---|
| Imperial Patronage `ni_imperial_patronage` | one-time | €4.99 | rewarded bonuses without video, +2 h offline cap, +1 expedition slot, jade throne theme and crest | same pace as an engaged ad-watcher (first succession 0.42 h vs 0.42 h). It sells convenience, not power **[fact, sim]** |
| Founder's Coffin `ni_founders_coffin` | one-time | €2.99 | epic relic, 30 shards, 60 essence, 400 corpses | no measurable gain over an engaged ad-watcher (0.41 h vs 0.42 h) **[fact, sim]** |
| Moonlit Crypt, Spectral VFX | one-time cosmetic | €1.99 each | cosmetic only | 0 |
| Rewarded: double offline, soul surge, hasten, extra chest | optional video, 3/3/3/1 per day | n/a | see `content/store.ts`, remotely tunable | engaged: first succession 0.67 h → 0.42 h (37 % faster) **[fact, sim]** |

Never sold (concept §32, **[Decided]**): leaderboard dominance, mandatory progression keys, prestige currency, random power boxes. No interstitials, no banners, no premium currency.

**Revenue ceiling [fact]:** the whole catalogue costs €11.46 once, so lifetime purchase revenue per payer is capped at about €9.74 after the 15 % fee. Nothing repeatable is on sale.

## 2. Unit economics (90-day horizon unless noted)
Retention curve: power law fitted to D1 and D7. Ads: rewarded views per DAU × eCPM. Purchases: lifetime payer share × spend per payer × 0.85.

| Input | Low | Base | High | Source |
|---|---|---|---|---|
| D1 / D7 | 22 % / 4 % | 30 % / 8 % | 38 % / 12 % | [bench] GameAnalytics 2025 median and top decile; AppsFlyer Q3 2026 sim/RPG paid Android |
| Rewarded views per DAU | 1.5 | 3 | 5 | [est] caps allow 10 per day |
| Rewarded eCPM (blended geos) | $4 | $8 | $15 | [bench] low end of the appendix B ranges |
| Payer share of installs (lifetime) | 1.5 % | 3 % | 5 % | [est] no traceable benchmark |
| Spend per payer (lifetime) | $4 | $7 | $10 | [est] capped by the €11.46 catalogue |
| **Active days to day 30 / day 90** | 2.1 / 2.5 | 3.0 / 4.2 | 4.0 / 6.1 | computed |
| Ad revenue per install, 90 d | $0.02 | $0.10 | $0.46 | computed |
| Purchase revenue per install | $0.05 | $0.18 | $0.43 | computed |
| **Net LTV 90 d = break-even CPI** | **$0.07** | **$0.28** | **$0.88** | computed; variable cost ≈ $0 (Firebase free tier, studio backend) |

Comparison: Android CPI, simulation genre, US $2.50, Germany $2.05, Brazil $0.12; RPG India $0.38 **[bench, AppsFlyer Q3 2026]**.

**Reading [est]:** with this catalogue, paid installs in tier-1 markets cannot pay back, even in the high case. Paid acquisition is plausible only in cheap geographies (Brazil, India, SEA), with organic reach, or after adding repeatable value. Concept §31–32 already lists candidates: cosmetic packs (several themes), convenience bundles (expedition ledger, relic archivist), a prestige preparation bundle. Each needs a simulator run and an owner decision. **This is a commercial decision for the owner before any spend.**

## 3. Pacing targets
| Target | Source | Status (sim 2026-11-29) |
|---|---|---|
| First boss within the first 2 active hours | concept §26 [Decided] | MET (0.34 h) |
| First succession after ≥ 2 active hours, engaged free | concept §26 "mid game 2–20 h" [Decided] | **MISS (0.67 h)** |
| First succession on day 3–5, engaged free | guidelines 6.5 example [Assumed] | **MISS (day 1)** |
| First succession on day 5–8, casual free | [Assumed] | **MISS (day 3)** |
| Region 3 not before day 3, engaged free | [Assumed] | **MISS (day 1)** |
| Launch content lasts ≥ 7 days for an engaged payer | guidelines R1 [Assumed] | **MISS (second succession on day 1)** |
| No product more than halves time to first succession | developer invariant, enforced in `simulate` | MET |
| Ads never slow progress | developer invariant, enforced | MET |

**Diagnosis [est]:** continuous play reaches the first succession in about 3.7 h (dev profiles). Daily sessions get there in 0.7 active hours because offline income (60 % efficiency, 8 h cap) runs between every session. The greedy bot also plays better than a person, so real players will be slower, but not 3× slower. Levers, for a balance pass with the owner: offline efficiency or cap, succession requirements (throne cost, minimum wave), region length, and research times. Content volume (3 regions, 14 units, 28 enemies) is the larger issue: it lasts about a day for an engaged player. Fixing it is Phase 3 work, so the market test needs a decision (section 5).

**Owner position (2026-11-29, not final):** fast early pacing is fine if content keeps engaged players busy for weeks. Phase 3 consequence (estimate from the sim): each region currently lasts an engaged player only about 10–20 active minutes, and later reigns go faster, so regions alone can't fill weeks. The long-lasting layers are the concept's Later systems: doctrines, challenge mode, Dominion Shards and Eternal Crowns (second and third prestige layers), relic collection and mastery. Plan: measure "active hours per content unit" with the simulator for each new batch, then set the production cadence from that number.

## 4. Simulator
`npm run simulate` (in `game/`): six profiles × 7 days through the real logic core. The bot plays the sessions, the real offline code covers the gaps, and real ad and product grants apply. Output: `docs/sim-latest.md` (committed). `verify` runs a 1-day smoke version.

| Profile | Sessions/day × minutes | Ads | Purchases |
|---|---|---|---|
| free, casual | 3 × 4 | no | none |
| free, engaged | 6 × 10 | no | none |
| ad-watcher, casual | 3 × 4 | every available | none |
| ad-watcher, engaged | 6 × 10 | every available | none |
| payer, small | 6 × 10 | every available | Founder's Coffin, day 1 |
| payer, large | 6 × 10 | via patronage | all four, day 1 |

Limits: the bot is greedy and near-optimal, sessions are evenly spaced, and it does not measure fun.

## 5. Market test (stage M): proposal, nothing approved
Tier M → market test strongly recommended before mass content. Proposed shape for the owner to decide: a limited release in 1–2 cheap Play markets, budget cap €150–300, 2 weeks, thresholds per guidelines 6.7 (Scale D1 ≥ 30 % and D7 ≥ 10 %; Iterate D1 22–30 %; Park D1 < 22 % and D7 < 5 %), at most 2 iterate rounds. Precondition: about 7 days of intended play (section 3), which today needs a balance pass first.

## 6. Event plan (Firebase / GA4 property 566179385; names follow the studio guide GAME_INTEGRATION.md §6)
Retention = calendar-day return from first open, UTC. Firebase adds first_open, session_start, user_engagement, app_update, in_app_purchase and ad_impression (once AdMob is linked). No user id, no personal data in parameters. Collected only with analytics consent where it is required (Consent Mode v2).
| Event | When | Params | Key event |
|---|---|---|---|
| `tutorial_step` / `tutorial_complete` | tutorial | step / play_min | ✓ (complete) |
| `level_start` / `level_end` | the next new wave begins / is beaten (success) or lost (retreat) | level, success, duration_s | |
| `wave_reached` | every 5th best wave | wave, reign, play_min | |
| `region_unlocked` | new region | region, play_min | |
| `prestige` (+ `first_succession` / `succession`) | throne succession | layer = 1, count / reign, play_min | ✓ (first_succession) |
| `earn_virtual_currency` / `spend_virtual_currency` | batched every 10 min and on pause | virtual_currency_name, value (+ item_name: summon, unit_level, structure, research, relic_upgrade, sigil) | |
| `offline_claim` | offline report claimed | away_min, mult | |
| `ad_start` / `ad_reward_granted` / `patron_claim` | rewarded ad by placement | placement | ✓ (ad_reward_granted) |
| `tab_open` | drawer tab opened (shop = store funnel) | tab | |
| `purchase_start` / `purchase_result` | store flow | product_id, result | |
| `purchase_granted` | a verified purchase was granted (new or restored) | product_id | ✓ |
| `purchase_revoked` | refund detected | product_id | |
| `code_redeemed` | gift code granted | reward | |
| `feedback_sent` | report sent or queued | kind | |
| `first_use` | first research, expedition, relic equip, structure | system, play_min | |
| `reminders_on`, `account_deleted` | settings | n/a | |
