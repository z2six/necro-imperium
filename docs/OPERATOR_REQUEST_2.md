# OPERATOR REQUEST · Necro Imperium · trip 2 (foundation gaps + verification) · 2026-11-29

**Project:** Necro Imperium: Idle Defense · **Package:** `com.necroimperium.game` (dev build: `com.necroimperium.alpha.dev`) · **Play Console app ID:** 4972979032999638756
**Purpose:** finish every console item still open for Gate 2 in one pass (Part 1), then confirm the console side of the device tests (Part 2, after the owner pastes the device log).

## Limits (apply unless the owner's approval box below says otherwise)
- No production or open-testing release. Do not publish the store listing, and no pre-registration, ad spend, paid plans or billing changes.
- Do not accept new legal agreements, change payment or tax details, or delete any project, app, product, key, secret or data.
- Touch only Necro Imperium (Play app above, Firebase/Cloud project `necro-imperium`, AdMob app `ca-app-pub-4518521739084425~3252263459`, the studio backend's `necro-imperium` app, and z2six.dev pages named here).
- Never paste a secret value in the reply. Store secrets under `C:\Programming\GPOperator\.secrets\` and report only the location.
- Do not make real purchases. Test purchases only from licence-tester accounts (no charge).

## Owner approval box (the owner fills this in before pasting; blank = not approved)
- A. Start a **closed test** release (sends the app to Google review; testers only, not public): ______
- B. Move the Google **OAuth consent screen** from Testing to In production (basic scopes only: openid, email, profile; no verification needed). Without this, Google sign-in works only for listed test users: ______
- C. **Publish the Play Games Services configuration** (lets players who aren't on the PGS tester list sign in; it doesn't publish the app): ______
- D. Closed-test tester emails (at least 12 Google accounts), or the name of an existing Google Group: ______
- E. Licence-tester accounts besides the owner's (optional): ______
- F. Store listing contact email (default privacy@z2six.dev): ______

## Attachments (all on the studio PC)
| File | Path | Use |
|---|---|---|
| App bundle 0.10.2 (vc 13) | `C:\Programming\NecroImperium\alpha\apk-0.10.2\necro-imperium-0.10.2-prod.aab` | task 2 |
| Listing text | `C:\Programming\NecroImperium\alpha\necro-alpha-0.10.2\docs\store\listing.md` | task 5 |
| App content answers | `...\necro-alpha-0.10.2\docs\store\app-content-answers.md` | tasks 6, 19 |
| Icon 512 | `...\necro-alpha-0.10.2\docs\store\icon-512.png` | task 5 |
| Feature graphic 1024×500 | `...\necro-alpha-0.10.2\docs\store\feature-graphic-1024x500.png` | task 5 |
| Phone screenshots 1080×1920 (4) | `...\necro-alpha-0.10.2\docs\store\screens\shot-1-battle.png`, `shot-2-legion.png`, `shot-3-relics.png`, `shot-4-throne.png` | task 5 |

## Decisions already made (don't ask about these)
Free app, Game → Strategy, English (US) only. Rewarded video only (no banners or interstitials). Four one-time products, already active, prices unchanged. Target audience 16–17 and 18+, not designed for children. Countries: all available. Privacy policy https://z2six.dev/en/apps/necro-imperium/privacy. Website https://z2six.dev. Purchases are checked by the studio backend; the game fails closed.

---

## PART 1 · Do now (dependency order)

### Play Console
1. **Account facts (read only).** Settings → Developer account: account type (personal or organization) and creation date; identity verification status; Android developer verification status; payment profile status; trader status (EU). Return: `account_type`, `account_created`, `identity_verified`, `dev_verification`, `payments_profile`, `trader_status`. Change nothing here.
2. **Internal testing release 0.10.2.** Testing → Internal testing → Create new release → upload the 0.10.2 `.aab` (versionCode 13). Release name `0.10.2-alpha`, notes: "Purchases unlock only after Google Play confirms them. Fixes and tests." Roll out to internal testers. Return: the release status, plus any warning text from the bundle explorer or the release page, verbatim. Look especially for **16 KB page size**, target API, permissions and AD_ID.
3. **Licence testing.** Settings → License testing: add the owner's Google account (the one on the "Necro testers" list) and the accounts in approval box E. Licence response: `RESPOND_NORMALLY`. Return: the count of accounts added.
4. **Internal testers.** Make sure the owner's account is on "Necro testers" and the list is ticked for internal testing. Return: the opt-in URL (expected https://play.google.com/apps/internaltest/4701603062133312848).
5. **Store listing draft.** Grow → Store presence → Main store listing: enter name, short and full description, icon, feature graphic and 4 phone screenshots from the attachments. Store settings: category **Strategy**, tags as listed if offered, contact email per box F, website https://z2six.dev. **Save, don't publish.** Return: saved yes/no, plus any validation message.
6. **App content** (Policy → App content), using `app-content-answers.md` exactly:
   a. Privacy policy URL. b. Ads: contains ads = Yes. c. App access: all functionality available without special access. d. Target audience 16–17 and 18+, "appeals to children" No. e. Content rating questionnaire: submit the answers in the file; return the ratings Play assigns (IARC, PEGI, ESRB, USK). f. Data safety: **replace** the earlier draft with the table in the file, including the deletion answers and the Delete account URL from task 20. Save. g. Advertising ID: Yes, Advertising + Analytics. h. Government, financial, health and news: No.
   Return each sub-task's status, plus any answer you had to choose that the file doesn't cover.
7. **Closed testing**, only if approval box A is filled. Testing → Closed testing → create the track "Necro closed alpha". Tester list from box D (create an email list "Necro closed testers" or use the Google Group). Countries: all. Promote the 0.10.2 release from internal testing. Send for review. Return: the track name, review status, the **opt-in URL**, and today's date. When the operator later sees ≥ 12 testers opted in, record that date as the **14-day clock start**. If box A is empty, create the track and tester list, but don't release, and say so.
8. **Play Developer API service account for uploads.** If an existing studio service account already has Play Console access (studio-operator@… or hammerheir-publisher@…), grant it, **for this app only**, the permissions "View app information" and "Release apps to testing tracks". Give it no production release permission. If none is suitable, create `necro-uploader` in Cloud project `necro-imperium`, create a JSON key, store it at `C:\Programming\GPOperator\.secrets\play-api\necro-imperium-uploader.json`, invite it in Play Console with those two permissions, for this app only. Return: the account email and key location (never the key).

### Firebase and Google Cloud (project `necro-imperium`)
9. **Fingerprints.** Firebase → Project settings → Android app `com.necroimperium.game`: make sure **both** the upload key (SHA-1 `29:66:C7:98:6C:7B:09:A8:EB:87:A7:93:17:41:8E:38:90:97:B7:5A`) and the Play App Signing key (SHA-1 `2F:4B:0D:18:51:39:44:AA:29:8F:71:39:2D:70:93:FD:77:84:EF:09`, SHA-256 `08:B4:0C:F7:A1:44:BF:60:E2:93:3F:1C:D5:E1:66:4E:93:BD:AA:15:7B:E9:54:A6:8F:F4:51:E3:E8:2D:0A:6E`) are listed. Add any that are missing. Return the SHA-1 list as shown. If you add one, also download the new `google-services.json` to `C:\Programming\NecroImperium\alpha\firebase\google-services-prod.json`, overwriting is fine. Say whether it changed.
10. **AdMob ↔ Firebase link.** AdMob → Apps → Necro Imperium → App settings → Link to Firebase (project necro-imperium, app com.necroimperium.game). Return linked yes/no.
11. **Crashlytics alerts.** Firebase → Crashlytics: email alerts on for new fatal issues, regressed issues and velocity alerts, to the project owner. Return the settings.
12. **Analytics.** GA4 property 566179385: data retention → **14 months**. Confirm key events: tutorial_complete, first_succession, purchase, ad_reward_earned. Return both.
13. **Remote Config.** Read back the current `live_config` value. It must **not** contain `verify_fail_open`. Change nothing. Return the value.
14. **Play Games Services.** Confirm that an Android OAuth credential exists for `com.necroimperium.game` with the **app-signing SHA-1** `2F:4B:…:EF:09`. Without it, Play Games sign-in fails on builds installed from Play. Add it if it's missing, linked to PGS. Add the closed-test accounts from box D and the licence testers to PGS → Testers. If box C is filled, publish the PGS configuration. Return the credential client IDs with their SHA-1, the tester count and the publish status.
15. **OAuth consent screen.** If box B is filled, move it to In production (basic scopes only; Google says no verification is needed). Otherwise add every account from box D as a test user. Return the status.

### AdMob and website
16. **app-ads.txt.** Publish at **https://z2six.dev/app-ads.txt** (plain text, HTTP 200, no redirect) with this line:
    `google.com, pub-4518521739084425, DIRECT, f08c47fec0942fa0`
    If the file exists, append the line and keep the rest. Return the URL and the AdMob app-ads.txt status. "Not found yet" is fine: AdMob only crawls once the listing with the website is published, so report it as pending with today's date.
17. **AdMob app status.** Return the approval status of the AdMob app and whether it's linked to a store listing. Don't link it yet if the listing isn't published.

### Studio backend (api.z2six.dev) and website
18. **Purchase routes, read and report.** For `/v1/purchases/verify` and `/v1/purchases/voided`, report:
    a. whether the purchase token is stored as a unique key, and what a **second verify of the same token from a different firebase_uid** returns (status and body);
    b. the rate limits;
    c. any daily cost or request cap;
    d. error alerts, and where they go;
    e. whether the backend acknowledges purchases or leaves that to the app (the app acknowledges).
    If reuse is **not** rejected today, change nothing. Say so, and say what it would take.
19. **Privacy policy.** Update https://z2six.dev/en/apps/necro-imperium/privacy to match the *Data inventory* table in `app-content-answers.md`. In particular, cover:
    - AdMob: advertising ID, approximate location from IP, and consent through Google's UMP.
    - Firebase Analytics and Crashlytics.
    - Purchase checks with Google Play through the studio backend.
    - Feedback reports: message, optional email, optional screenshot, and device model.
    - Firestore cloud saves stored in the EU.
    - Retention periods.
    - How to delete: in game, by email, and on the web.
    Return the change summary and the date.
20. **Deletion URL.** Give the deletion section of the privacy page an anchor (for example `#delete`), or publish a separate deletion page. It must explain the in-game path (Menu → Cloud save → Delete account) and the email path (privacy@z2six.dev), and what is deleted and kept. Return the exact URL. Use it in task 6f.

---

## PART 2 · After the owner pastes the device log (same conversation)
The owner will install 0.10.2 from the internal-testing link on a phone, as a licence tester, and paste a log like the one below. For each line, find the console evidence and report what you saw, where, and when.

| # | Owner action (device, build 0.10.2 vc 13, time in the owner's zone) | Console evidence to look for |
|---|---|---|
| 1 | Installed from the internal-testing link; first launch at __:__ | Play Console → Statistics/Android vitals shows an install of vc 13 (may lag); Firebase Analytics **DebugView or Realtime**: `first_open` or `session_start` |
| 2 | Finished the tutorial at __:__ | Analytics: `tutorial_complete` |
| 3 | Dev APK (sideloaded from apk-0.10.2): watched a rewarded **test** ad at __:__ | Analytics (dev app): `ad_reward_earned`; AdMob → test device requests |
| 4 | Bought **Moonlit Crypt** as licence tester ("Test card, always approves") at __:__ | Play Console → Order management: a **test** order for `ni_theme_moonlit`, with its order ID and **acknowledged** state. Backend log: a verify call with state purchased |
| 5 | Tried **Spectral VFX** with "Test card, always declines" at __:__ | No order, or a declined one |
| 6 | Tried **Founder's Coffin** with "Slow test card, approves after a few minutes" at __:__ | A pending, then completed, test order |
| 7 | Asked the operator to **refund and revoke** the Moonlit test order (Order management → Refund, tick "remove entitlement") at __:__ | Order shows refunded; backend `/voided` lists it on the next app start. The owner confirms the theme disappeared |
| 8 | Dev APK: Menu → DEV → "force native crash" at __:__, then reopened the app | Crashlytics (app com.necroimperium.alpha.dev): an issue "Necro test crash (dev menu)" with a readable Java stack trace; and an email alert, if alerts were set up |
| 9 | Sent feedback "trip 2 test" from the store build at __:__ | Studio dashboard: report under necro-imperium with app_version 0.10.2-alpha |
| 10 | Signed in with Play Games (automatic) and saw cloud save at __:__ | Firebase Auth: a user with provider playgames.google.com; Firestore `saves/{uid}` updated |
| 11 | Menu → Cloud save → Delete account at __:__ | Firebase Auth: that user is gone; Firestore: the `saves/{uid}` document is gone |

---

## If something fails
Continue with every task that doesn't depend on it. Record the exact error text (copy it) and a screenshot path. Never improvise a different configuration. If a task needs owner approval that isn't in the box, skip it and say so.

## Return format (fill in the values; keep the keys)
```text
OPERATOR RETURN · Necro Imperium · trip 2 · <date>
TASKS
  1: …  2: …  3: …  4: …  5: …  6a–h: …  7: …  8: …  9: …  10: …
  11: …  12: …  13: …  14: …  15: …  16: …  17: …  18: …  19: …  20: …
VALUES (non-secret)
  account_type: …  account_created: …  identity_verified: …  dev_verification: …  payments_profile: …  trader_status: …
  internal_release_0.10.2: …   bundle_warnings: …   sixteen_kb_warning: yes|no
  licence_testers_added: …     internal_optin_url: …
  listing_saved: …             ratings: IARC … PEGI … ESRB … USK …
  data_safety: saved|submitted  delete_account_url: …
  closed_track: …  closed_review_status: …  closed_optin_url: …  closed_testers_opted_in: …  clock_start: …
  upload_service_account: …
  firebase_sha1_list: …        google_services_json_changed: yes|no
  admob_firebase_linked: …     crashlytics_alerts: …     ga4_retention: …   key_events: …
  remote_config_live_config: …
  pgs_android_credentials: <client id → sha1>, …   pgs_testers: …   pgs_published: yes|no
  oauth_consent_status: …
  app_ads_txt_url: …           app_ads_txt_status: …     admob_app_status: …
  verify_token_reuse: <status/body for same token, different uid>   verify_rate_limit: …   cost_cap: …   backend_alerts: …
  privacy_policy_updated: <date, summary>
FILES
  <name> → <where it was put>
SECRETS (locations only)
  <name> → <location>
PENDING (waiting on a third party)
  <item>: <what> – expected by <date>    (closed-test review, 14-day clock, app-ads.txt crawl, AdMob review, Data safety review)
CONSOLE EVIDENCE (Part 2)
  <log #>: <what was seen, where, at what time>
DEVIATIONS
  …
NEEDS FROM DEVELOPER OR OWNER
  …
```
