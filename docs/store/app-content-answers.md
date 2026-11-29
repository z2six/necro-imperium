# App content answers (Play Console → Policy → App content)

Derived from the data inventory below and the shipped build (0.10.2). Verified against the code on 2026-11-29. If a Play question isn't covered here, choose the more disclosing answer and report it as a deviation.

## Data inventory (what the app and its SDKs collect)
| Data | Where it comes from | Where it goes | Purpose | Optional? |
|---|---|---|---|---|
| Email address | email sign-in for cloud save; optional contact email in the feedback form | Firebase Auth; studio backend (feedback) | account, cloud save, replying to feedback | yes |
| User IDs | Firebase uid; Play Games player ID (silent sign-in on the store build) | Firebase Auth / Firestore; studio backend (purchase checks, feedback) | account, cloud save, purchase checks | no (automatic) |
| Game progress | the save | Firestore `saves/{uid}` (EU, eur3) | cloud save | yes (sign-out turns it off) |
| Purchase history | Play Billing order ID and token | studio backend `/v1/purchases/verify`, `/voided` → Google Play Developer API | grant and refund checks, fraud prevention | no (when buying) |
| App interactions | Firebase Analytics events (docs/ECONOMY.md §6) | Google Analytics | analytics | consent-gated in EEA/UK/CH |
| Crash logs, diagnostics | Crashlytics; device model, OS and locale in feedback | Firebase; studio backend | stability | no |
| Other user content | feedback text and optional screenshot | studio backend | support | yes |
| Crash notes | after a fatal crash: exception type, message, top of the stack trace, app version, device model (next start) | studio backend (reports, kind crash) | stability | no |
| Gift code redemption | the code and the random install ID | studio backend `/v1/codes/redeem` | granting the reward once per install | yes (only when a code is entered) |
| Device or other IDs | advertising ID (AdMob), Firebase installation ID, random install ID (feedback) | Google AdMob, Firebase, studio backend | advertising, analytics, fraud prevention | ads personalisation per UMP consent |
| Approximate location | IP address seen by AdMob and the studio backend (country) | Google AdMob, studio backend | advertising, fraud prevention, analytics | no |
Not collected: name, phone, address, contacts, precise location, photos (except a screenshot the player chooses to attach to feedback), files, messages, health, financial account details.

## Data safety form
- Does the app collect or share any of the required user data types? **Yes**
- Is all user data encrypted in transit? **Yes** (HTTPS only)
- Do you provide a way for users to request that their data is deleted? **Yes**. In the game: Menu → Cloud save → Delete account. By email: privacy@z2six.dev. Web: https://z2six.dev/en/apps/necro-imperium/privacy (deletion section). Use the privacy page as the **Delete account URL** unless the operator has a dedicated deletion page.
- Account creation: **Yes**, with username/password and OAuth (Google, Play Games).

| Type | Collected | Shared | Ephemeral | Required/optional | Purposes |
|---|---|---|---|---|---|
| Personal info → Email address | ✓ | – | no | optional | App functionality, Account management, Developer communications |
| Personal info → User IDs | ✓ | – | no | required | App functionality, Account management, Fraud prevention |
| Financial info → Purchase history | ✓ | – | no | required | App functionality, Fraud prevention |
| App activity → App interactions | ✓ | – | no | required | Analytics |
| App activity → Other user-generated content | ✓ | – | no | optional | App functionality (support) |
| App info and performance → Crash logs | ✓ | – | no | required | Analytics |
| App info and performance → Diagnostics | ✓ | – | no | required | Analytics |
| Device or other IDs | ✓ | ✓ (AdMob, advertising) | no | required | Advertising or marketing, Analytics, Fraud prevention |
| Location → Approximate location | ✓ | ✓ (AdMob, advertising) | no | required | Advertising or marketing, Fraud prevention, Analytics |
Before saving, compare the AdMob and Firebase rows with Google's own SDK disclosure pages (AdMob "Data disclosure", Firebase "Data disclosure"). If they list a type not shown here, add it and report it as a deviation.

## Content rating (IARC questionnaire)
- Category: **Game**
- Violence: **yes**. Fantasy combat between pixel-art undead and human soldiers and villagers. Not realistic, and no blood, gore or dismemberment. Players don't kill humans in a realistic way.
- Fear: **yes, mild**. Undead, graveyards and a dark theme, with no jump scares.
- Sexuality, nudity: no · Language: no · Controlled substances: no (a "plague" spell is fantasy, not drugs)
- Gambling: no real or simulated gambling. Purchases are fixed items, with **no random paid items**.
- User interaction: no chat, no user-to-user content, no location sharing.
- In-app purchases of digital goods: **yes**
- Expected result: PEGI 7 or 12, ESRB Everyone 10+, USK 12. Report what Play actually assigns.

## Target audience and content
- Target age groups: **13–15, 16–17 and 18+** (owner, 2026-11-29). From 0.10.5 the ads no longer claim players are over the age of consent (tag unspecified) and are capped at teen-rated (T) content. Under 13 is excluded: it would bring the Families policy.
- Could the app unintentionally appeal to children? **No** (dark undead theme, strategy depth, not designed for children)
- Store listing not designed for children.

## Ads
- Contains ads: **Yes** (AdMob rewarded video only, always optional)

## App access
- **All functionality is available without special access.** Sign-in is optional. Play Games signs in silently, and the game is fully playable signed out.

## Other declarations
- Government app: no · Financial features: none · Health: no · News: no · Data safety for children: not applicable
- Advertising ID: **Yes**, used for advertising and analytics (AdMob). The AD_ID permission is in the merged manifest.
