# Content guide

Kept by the art pipeline (art-pipeline-3d thread). Main Dev syncs it into `docs/` with each build. Review flow: `C:\Programming\DevManagement\Process\ASSET_REVIEW.md`. Review folder: `C:\Programming\NecroImperium\review\`.

## Naming and layout (all under `game/public/assets/`)

- **Units and enemies:** `units/<id>_anim.png`, `units/<id>_anim_e.png` (emissive), `units/<id>_anim.json`, one row per state, in the format of `docs/ANIMATION_SPEC.md`. `<id>` matches FORMS in `game/src/content/forms.ts` (enemies: their sprite key, for example `recruit`, `aldren`).
- **Projectiles:** `units/proj/<sprite>_<name>.png`, `_e.png`, `.json`.
- **Stages:** `bg_<id>.png`, `bg_<id>_e.png`, `bg_<id>.lights.json`, plus `bg_<id>.key.json` (key lights) and `bg_<id>.moon.json` where used. Ids: `frost`, `frost_1`, `frost_2`, `ash`, `ash_1`, `ash_2`, `eclipse`, `eclipse_1`, `eclipse_2`.
- **Live layers:** `fx/<bgId>/bg_<bgId>.fire.json`, `.particles.json`, `.glimpse.json`, with sprites `<name>_col.png` and `<name>_em.png`.
- Names are lowercase snake_case.
- Undead face right, the living face left. Frames are stored already facing their final direction.

## Promotion

There is no shared git remote yet. Approved files go to `project-files/necro-alpha/promote/<batch>/`, mirroring the repo paths, with a `MANIFEST.md` (file, review approval, commit message). Main Dev copies them byte for byte onto main as a separate commit tagged "art pipeline", and replies with the hash. The owner's `edited_file` replaces the original when there is one.

## Provenance

Every asset keeps a line in its package README: how it was made (tool, script, source) and licence. All pipeline art is drawn or rendered in code from the art-pipeline-3d repository (Blender and Python), with no generative image AI and no bought packs.

## Rules learned from reviews

(none yet)

## Approved reference set

(none yet)
