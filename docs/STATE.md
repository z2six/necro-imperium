# State (rewritten each session) · 2026-11-29 · source 0.10.3 (versionCode 14)

**Stage:** 2 · Foundation, in progress. Gate 2 is **not ready** (rows below). Process docs adopted today; checklist tailored with retro entries.

## Verified now
- `npm run verify` → VERIFY: OK (26 unit tests, simulator smoke, prod leak check, secret scan).
- Play: app live on internal testing at 0.9.0 (vc 10); 0.10.1 (vc 12) built; 0.10.2 (vc 13) built with `tools\release.ps1` and checked (signer, package, targetSdk 36, no native code, AD_ID present) in `C:\Programming\NecroImperium\alpha\apk-0.10.2\`; next upload. Products active; App Signing on.
- Backend purchase verify route live (operator: made-up token → 404). Client now fails closed.
- Firebase Analytics, Crashlytics and Remote Config in the build, with config files from the operator.

## In progress
- Operator trip 2: `docs/OPERATOR_REQUEST_2.md`.

## Next three actions
1. Operator: OPERATOR_REQUEST_2b (upload 0.10.3, rating resubmit, wording, production-access check).
2. Owner: docs/DEVICE_TEST.md on the phone, then paste the log to the operator (trip 2 Part 2) → E3 evidence for P4, P5, B2–B6, D3, M2, M3, S1, S2, V4, V5.
3. Balance pass proposal for the owner: pacing misses in ECONOMY.md §3 (first succession on day 1). This must be fixed before a market test.

## Known defects and risks
- Pacing: content lasts about one day for engaged players (simulator). Blocks R1 and a meaningful market test.
- Commercial: the catalogue caps revenue per payer at €11.46; break-even CPI is $0.07–$0.88. Paid tier-1 UA does not pay back.
- Daily rollover and RNG seeds read the device clock directly (A5 gap). Clock-forward exploit bounded by the 8 h offline cap.
- Firebase browser API key has no application restriction (setup report). It can't be Android-restricted, because the WebView calls REST. Firestore rules limit each user to their own document. App Check is the later fix.
- Old source zips (0.2.0–0.10.1) in project files contain the old keystore and its password.
- Not a git repository until 0.10.2 (local history starts there).

## Owner queue (only the owner can do these)
1. Install from the internal-testing opt-in link and run the short device test script (about 30 min) → P4, P5, B2–B6, D3, S1, S2, V4, V5.
2. Closed test: you chose none for now. The account is **Personal**. If Play shows the production-access requirement (request 2b task 4), there's no production release or market test without 12 testers for 14 days.
3. Confirm: tier M; target audience 16+; contact email for the listing; countries; whether to fix pacing before or after a market test.
4. Create a private GitHub repository for the source (optional but recommended) and tell me its name.
5. Decide on the commercial levers (ECONOMY.md §2) before any ad spend.
