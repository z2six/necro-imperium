# OPERATOR REQUEST · Necro Imperium · trip 3 (studio console integration) · 2026-11-29

Same limits as trip 2: no publishing, no spend, no deletes, secrets by location only, Necro Imperium only. This request is the game's hand-back for **GAME_INTEGRATION.md §11**. It replaces the device log's event names: on **0.10.4 and later**, use the names below.

## Attachments
- App bundle **0.10.4 (vc 15)**: `C:\Programming\NecroImperium\alpha\apk-0.10.4\necro-imperium-0.10.4-prod.aab`
- Data inventory: `C:\Programming\NecroImperium\alpha\necro-alpha-0.10.4\docs\store\app-content-answers.md`

## Hand-back (GAME_INTEGRATION.md §11)
1. **Hub slug:** `necro-imperium`. **Implemented:**
   - reports: form, offline retry queue and crash notes
   - gift codes
   - purchases: verify before granting, acknowledge after granting, daily voided check (done on every start)
   - analytics: the studio's event names
   - Crashlytics: custom keys
   - ads: AdMob rewarded with UMP consent, plus Consent Mode v2 for analytics
2. **Reward strings the game understands:**
   - `theme_moonlit`, `vfx_spectral`
   - `shards_N` (1–500), `essence_N` (1–2000), `corpses_N` (1–5000), `bones_N` (1–5000)
   - `chest_N` (1–5 dark chests)
   - `surge_N` (5–240 minutes)
   Anything else is refused with "this code isn't valid for this version". **Product IDs** (prefix `ni_`): `ni_imperial_patronage`, `ni_founders_coffin`, `ni_theme_moonlit`, `ni_vfx_spectral`.
3. **Firebase / analytics:** project `necro-imperium`, GA4 property `566179385`. AdMob is not linked yet; it can't be until the listing is live.
4. **Data flows:** see `app-content-answers.md`. New since trip 2: crash notes (exception type, message, top of the stack, app version, device), gift-code redemption (code + random install ID), and reports no longer carry the account ID.
5. **First build with all of this:** `0.10.4-alpha` / versionCode **15**.

## Tasks
1. **Internal testing release 0.10.4.** Upload the AAB. Name `0.10.4-alpha`. Notes: "Redeem codes in the menu. Reports are kept and sent later when you're offline. Privacy and analytics fixes." Roll out to internal testers. Return the status and any warnings.
2. **Catalog.** In `backend/studio_catalog.json`, mark Necro Imperium's sources: reports (live), gift codes (live), purchases (verify + voided), analytics GA4 566179385, Crashlytics, AdMob (pending store link). Return what you set.
3. **Key events (GA4 566179385).** Mark as key events: `tutorial_complete`, `first_succession`, `ad_reward_granted`, `purchase_granted`. Un-mark `purchase` if it's marked: from 0.10.4 the game sends `purchase_granted` instead, and `ad_reward_earned` is gone too. Events show up only after a device sends them, so mark them as they arrive (Part 2 of trip 2). Return the key-event list.
4. **Test gift codes.** Create two codes for `necro-imperium`, max_uses 5, expiring in 30 days: one with reward `shards_40`, one with reward `premium_30d`. The second checks that the game refuses unknown rewards. Return both codes. They aren't secrets: they're test codes for the owner's device log.
5. **Privacy policy.** Add to https://z2six.dev/en/apps/necro-imperium/privacy:
   - **Crash notes:** after a fatal crash, the next start sends the exception type, message, top of the stack trace, app version and device model to the studio inbox.
   - **Gift codes:** the code and a random install ID are sent to the studio backend so each code is granted once per install.
   - **Analytics consent:** analytics only runs after consent where it's required (Consent Mode v2), and no analytics user ID is set.

   Data safety: crash notes fall under Crash logs (already declared), and the install ID under Device or other IDs (already declared), so the form needs no change. Say if you disagree. Return the change date.
6. **Backend alerts (open from trip 2, M7).** If the Worker platform offers it at no cost, set up an email alert for Worker errors and for verify/redeem error spikes on `necro-imperium`. If that isn't possible without a paid plan, say so and change nothing.

## Device log additions (owner, on 0.10.4)
| # | Owner action | Console evidence |
|---|---|---|
| G1 | Menu → redeem a code → the `shards_40` code | the toast says "code redeemed: 40 shards"; console: redemption count 1; GA4: `code_redeemed` |
| G2 | Same code again | "already redeemed"; no second reward |
| G3 | The `premium_30d` code | "isn't valid for this version"; nothing granted |
| G4 | Airplane mode → send feedback "queued test" → airplane mode off → close and reopen the app | toast "saved and will be sent automatically"; the report arrives in the inbox after the reopen |
| G5 | DEV app: force native crash → reopen | Crashlytics issue + an inbox report of kind `crash`, "Crash: java.lang.RuntimeException: Necro test crash…" |

## Return
Use the trip 2 return format: tasks 1–6, the key-event list, the two test codes, the privacy change date, and the alert status. Add evidence for G1–G5 once the owner has run them.
