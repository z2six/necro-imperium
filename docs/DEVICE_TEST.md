# Device test for the owner (about 30 minutes, no money spent)

Use the newest internal build (0.10.4 once the operator has uploaded it) and add the gift-code and offline-report steps G1–G5 from OPERATOR_REQUEST_3.md. Test codes: **T7X7-F6VZ-NZZH** (should give 40 shards, then "already redeemed" the second time) and **YAZ3-55HQ-TSHA** (should be refused).

Write down the time of each step (your phone's clock), then paste the filled-in log to the Play operator. Purchases use Google's **test cards**, because your account is a licence tester. Nothing is charged. Never tap a real ad. The store build's ads are real, so ads are tested only in the DEV app.

## Update test (only if a Play-installed older version is still on your phone)
| # | Do this | Time | What you saw |
|---|---|---|---|
| U1 | If Necro Imperium from Play (0.9.0–0.10.2) is still installed: note your wave and souls, update to 0.10.3 from the Play Store, reopen, and check they're kept. Otherwise write "skipped" and install from https://play.google.com/apps/internaltest/4701603062133312848 | | |

## Store build 0.10.3 (from Play)
| # | Do this | Time | What you saw |
|---|---|---|---|
| 1 | Open the app. If the consent form appears, choose **Consent** (analytics needs it) | | |
| 2 | Shop: buy **Moonlit Crypt** and pick "Test card, always approves". The theme should unlock | | |
| 3 | Shop: buy **Spectral Spell Effects** with "Test card, always declines". Nothing should unlock | | |
| 4 | Shop: buy **Founder's Coffin** with "Slow test card, approves after a few minutes". You should see "payment pending", and the coffin unlocks a few minutes later | | |
| 5 | Close the app fully (swipe away), reopen, and check Moonlit and the Coffin are still owned | | |
| 6 | Ask the operator to refund **Moonlit** with "remove entitlement". Then close and reopen the app: the theme should be gone ("was refunded" message) | | |
| 7 | Menu → Feedback: send "trip 2 test" | | |
| 8 | Menu → Cloud save: check you are signed in through Play Games (automatic) and the status says synced | | |
| 9 | Menu → Privacy settings: open it and close it again (only shown where consent applies) | | |
| 10 | **Last:** Menu → Cloud save → Delete account → confirm. You should be signed out | | |

## DEV app 0.10.3 (sideload `apk-0.10.3\necro-imperium-0.10.3-dev.apk`)
This also sends the three events the operator needs to mark as key events.
| # | Do this | Time | What you saw |
|---|---|---|---|
| D1 | Open the app and choose **Consent** on the consent form if it appears | | |
| D2 | DEV menu → test profiles → **pre-succession** (this counts as tutorial complete) | | |
| D3 | Throne tab: take the **succession** | | |
| D4 | Shop: watch a rewarded ad (Google **test** ad, labelled "Test Ad") to the end | | |
| D5 | DEV menu → **force native crash**, then open the app again | | |
