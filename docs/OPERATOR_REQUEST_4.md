# OPERATOR REQUEST · Necro Imperium · trip 4 (target audience 13+) · 2026-11-29

## Cover prompt (read first)
The owner has decided that Necro Imperium is for **players aged 13 and over**. Until now the Play Console said 16–17 and 18+. That cut off young teens, who are a large share of idle and strategy players, and the owner doesn't want that. **Under 13 stays excluded**, because including it would put the app under Google's Families policy (age screen, certified ad networks only, child-directed ad handling, stricter review). Nothing in the game is aimed at children, and the ratings (IARC 7+, PEGI 7, ESRB E10+, USK 12) already allow a 13+ audience.

The game side is done in **0.10.5 (versionCode 16)**:
- ad requests no longer claim players are over the age of consent (tag unspecified)
- ads are capped at teen-rated (T) content
- still not child-directed

Your part is to make the consoles match. Same limits as earlier trips: no publishing to production, no spend, no deletes, no agreements without the owner's approval, secrets by location only, Necro Imperium only. If any screen offers the Families program or "Designed for Families", **decline** it and report it.

## Attachments
- App bundle **0.10.5 (vc 16)**: `C:\Programming\NecroImperium\alpha\apk-0.10.5\necro-imperium-0.10.5-prod.aab`
- Answers file: `C:\Programming\NecroImperium\alpha\necro-alpha-0.10.5\docs\store\app-content-answers.md` (section "Target audience and content")
- Listing: `...\docs\store\listing.md`, screenshots in `...\docs\store\screens\`

## Tasks
1. **Internal testing release 0.10.5.** Upload the AAB. Name `0.10.5-alpha`. Notes: "Audience 13+ ad settings. Feedback screenshot is now off by default." Roll out to internal testers. Return the status and any warnings.
2. **Target audience and content (Play Console → App content).**
   - Set target age groups to **13–15, 16–17 and 18+**. Leave every group under 13 unticked.
   - "Could the app unintentionally appeal to children?": **No**.
   - Answer any follow-up questions as in the answers file. If Play asks something the file doesn't cover, stop and report the exact question.
   - Return the saved state and any review notice.
3. **AdMob (app Necro Imperium):**
   - Blocking controls → content rating: set the maximum ad content rating to **T (Teen)**. This matches the code.
   - Sensitive categories: block **Dating**, **Gambling & betting**, **Alcohol** and **Get rich quick**, where they are offered and free to change.
   - Return what you set and what wasn't available.
4. **Privacy policy** (https://z2six.dev/en/apps/necro-imperium/privacy). Add a "Children" section:
   - the game is meant for players aged 13 and over and is not directed at children under 13
   - we don't knowingly collect data from children under 13
   - a parent who believes their child under 13 has used the game can write to privacy@z2six.dev, and we will delete that player's cloud save and reports
   - where local law requires a parent's consent for data processing, the consent form shown at first start applies

   Return the change date.
5. **Listing check (no change expected).** Look over the store text, icon, feature graphic and four screenshots for anything that would read as aimed at children, or as mature beyond the ratings. The developer sees nothing to change. Return "no change", or name the asset and the issue. Don't edit assets yourself.
6. **Ratings check.** Confirm that the target audience change didn't trigger a new rating questionnaire. If it did, resubmit the same answers as in trip 2b and return the new ratings.

## Return
Use the trip 2 return format, with tasks 1–6. Include:
- the target audience as saved
- the AdMob rating and the blocked categories
- the privacy change date
- the listing check result
- any Families or review notice, quoted exactly
