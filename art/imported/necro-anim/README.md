# Necromancer (Hollow Hood): animation

The states follow the developer's spec (`necro-alpha/docs/ANIMATION_SPEC.md`). There is one row per state in a
single sheet, a matching emissive sheet, and a JSON file for the per-state loader. The old 10-frame row is included
as a fallback.

| Row | State | Frames | fps | Notes |
|---|---|---|---|---|
| 0 | idle | 6 | 6 | Loops. Breathing, sway of the cloak and hem, the flame flickers, the crystal swings, and the eyes dim for one frame. |
| 1 | walk | 6 | 8 | Loops. He levitates a few pixels off the ground and glides with a slow bob. The cloak and robe stream back with a ripple running down them, and soul mist trails off the hem. The dev says the hero doesn't need it; it's included in case. |
| 2 | cast | 6 | 12 | Gather (arm up, flame swells), throw, **release on frame index 3** (`hit: 3`, the bolt leaves the palm), follow-through, recover. |
| 3 | hurt | 4 | 12 | In the spawn's spectral style. On the blow he flashes pale cyan, a glowing cyan line runs round his silhouette, a dithered after-image is knocked back out of him, and soul shards fly from his chest. Then the cyan drains off as he recovers. |
| 4 | death | 8 | 10 | Struck, staggers, folds into the robes; the staff crumbles to soul dust, the soul leaves as a wisp, and a heap of cloth and the staff's skull stay. **Hold the last frame.** |
| 5 | spawn | 10 | 12 | A soul portal opens at his feet, he rises through it soaked in cyan light, stands, the light drains off him, the eyes flare and the portal closes. |

Files:

- `necromancer_anim.png` and `necromancer_anim_e.png`: the sheet and its glow map. Frames are 96x90, with 10 columns and 6 rows; shorter rows are padded with empty frames.
- `necromancer_anim.json`: `w`, `h`, `cx` (foot x), `foot` (foot row), and `states`. For each state it gives `row`, `frames`, `fps` and `loop`, plus `hit` and `emit` for cast and `hold` for death. `emit` is the bolt's origin, measured from the foot: the palm, not the staff tip as before.
- `necromancer_10f.png`, `_e.png` and `.json`: the old layout (idle 0-1, walk 2-5, windup 6, strike 7, follow-through 8, recover 9), at the same 96x90 frame size and anchor.
- `necromancer_anim_preview.png`: every row at 2x, labelled.
- `gifs/`: each state at 3x.
- `necromancer_all.gif`: every state playing side by side at its own speed, at 3x.
- `necromancer_frostgrave.gif`: the necromancer at the crypt door among the original units, at 2x. It plays spawn, idle, cast, idle, cast, idle, hurt, idle and a gliding walk.

Frames face right; the game never flips. The frames have clean alpha, so they work as cast-shadow silhouettes.

## How it works

`source/scenes/necro_anim.py` draws the same shapes as the still (`necro3.py`), grouped into parts. Each part is drawn
through its own joint:

- the cloak and the robe swing as a shear that grows toward the hem;
- the torso;
- the hood, which turns about the neck;
- the far arm, which turns at the shoulder and the elbow;
- the near arm;
- the staff, carried by the near hand.

A frame is a set of joint values, redrawn at pixel size, so lines stay clean and nothing is rotated as pixels. The
cloth texture moves with each part. Skulls are only moved, never rotated. Flames, eyes and particles stay upright.

The death collapse squashes and spreads the figure about the foot. Spawn sinks the figure into the portal, cuts it at
the ground line, and tints it toward cyan near the portal.

Hands are simple solid shapes: a cupped palm with a flame, a palm pushed forward, or an open, limp hand. None of them
has separate fingers.

    python tools/necro_anim_out.py out/necro_anim
