# Frostgrave, wide and moonlit (bg_frost)

The first stage built to the new rules: 1040 px wide for the drag camera, the moon drives all the light, the sky,
mountains and valley are drawn pixel art over the 3D render, and the crypt is a separate sprite with its own moon
shadow and jade glow layers, so the game can still move, shake or flash it.

All coordinates are backdrop pixels of the 1040x480 image unless they say "world". World x = pixel x - 260
(today's x 0 is pixel 260). Rows are unchanged: horizon row 140, lane rows 366-460.

## v2: scene fixes from the 0.16.1 review

Only the gate corner changed (backdrop x 699 to 760, y 311 to 373, plus the light around it). Every other pixel
of `bg_frost.png` and `bg_frost_e.png` is identical to v1.

- **Lantern post removed.** The lantern post that stood right in front of the left gate torch is gone, with its
  light. The torch's own bracket now shows.
- **Gatehouse double door.** What looked like a single door with a gap on its left was a slab of the wall's core
  left standing inside the arch (a bug in the wall builder when a window sits over the passage). The slab is
  gone, and a closed double door of planks with iron straps, studs, ring handles and a meeting stile fills the
  whole arch. The light that used to shine out of the passage is off, because the gate is shut.
- **Lights.** `bg_frost.lights.json` now has 25 lights (6 fires). Removed: the lantern `[448.1, 346.9, ..., 'lamp']`
  and the passage fire `[460.5, 326.5, ..., 'fire']`.
- **Crypt layers.** 3 pixels of `crypt_shadow.png` and 5 of `crypt_glow.png` that sat on the removed lantern and
  the old gap are cleared. Nothing else in them changed.
- **Previews** are redrawn (the units in `preview_wide.png` also follow today's facing).

How it was done: the 3D scene was fixed (`tools/fx/fix_gate.py`), only that corner was re-rendered, and the new
pixels were spliced in with the stage's own palettes (`tools/fx/splice_region.py`). A fresh render has its own
sampling noise, so only the changed geometry and the coherent change in light were taken from it.

| File | What it is | How to draw it |
|---|---|---|
| `bg_frost.png`, `bg_frost_e.png` | Backdrop and its emissive map, 1040x480. | As today. |
| `moon.json` | Moon centre `x, y` (pixels) and radius `r`. The disc is drawn into the backdrop. | Draw a smooth additive glow there, colour `glow`, slow breathing. Not pixel art. |
| `bg_frost.lights.json` | 25 lights: `[x (world), y, r, '#rrggbb', strength 0..1, 'fire' or 'lamp']`. 6 are fires (torches, braziers). One lantern that sits behind the crypt was left out. | Animated glow overlays: fire flickers, lamp breathes. |
| `crypt/crypt.png`, `crypt_e.png` | Crypt sprite 286x300 and its emissive map. | At world x -140, top 170 (foot 470). |
| `crypt/portal.png`, `portal_e.png`, `portal.json` | Door portal strip, 12 frames of 2x43 px at 10 fps. | Under the crypt, at crypt x + 197, crypt top + 197. |
| `crypt_shadow.png`, `crypt_glow.png`, `layers.json` | The crypt's moon shadow and jade light on the ground, full frame. | After the backdrop, before the crypt. Shadow: normal alpha. Glow: screen or add. Offset them by the same amount if the crypt moves. |
| `crypt_front_lit/` | The same crypt with its earlier front light (more pop, but lit from the wrong side for this moon). Same size and place. | Alternative only. |
| `preview_wide.png`, `preview_start_view.png` | The whole stage at 1x, and the opening view (270 wide, camera on the necromancer) at 2x. | Reference. |

## What changed for the game

- The crypt sprite is now **286x300 at world x -140** (was 210x300 at x -64). In the wide stage the crypt's back
  tower is on screen, and the old box cut it off. The right edge (x 146), the door (x 57) and the foot (470) are
  unchanged, so hit points and unit positions stay the same.
- The crypt is lit by the stage moon (key light from the moon's direction, a soft fill from the camera side, its own
  jade lights), so its shading and its shadow agree with the backdrop.

## How the moon and the light agree

The moon's pixel sets both where the disc is drawn and the direction of the 3D moonlight:
`d = ((x - 520) / 577.8, 1, (140 - y) / 577.8)`, normalised. This moon is at (420, 22), 11.4 degrees up, behind the
scene and a little left, so the stage is backlit and every shadow falls toward the camera and slightly right.

## Rebuild

    venv/bin/python scenes/frostgrave.py -- --wide --light night_moon --moon 420,22 --scale 4 --samples 128 --passes --out out/fgw/fgw_s4.exr --save blend/frostgrave_wide.blend
    venv/bin/python pixel/run.py out/fgw/fgw_s4.exr 4 out/fgw/conv final
    NI3D_OLDART=<old art folder> venv/bin/python tools/drawn_backdrop.py out/fgw/conv final out/fgw/drawn
    venv/bin/python tools/export_lights.py -- blend/frostgrave_wide.blend out/fgw/bg_frost.lights.json
    # v2 scene fixes: fix the scene, re-render the gate corner, splice it in
    venv/bin/python tools/fx/fix_gate.py -- blend/frostgrave_wide.blend blend/frostgrave_wide_v2.blend out/fgw2/fix_s4.exr 620,260,832,412 4 128
    venv/bin/python tools/fx/splice_region.py out/fgw out/fx out/fgw2/fix_s4.exr 620,260,832,412 out/fgw2
    venv/bin/python tools/export_lights.py -- blend/frostgrave_wide_v2.blend out/fgw2/bg_frost.lights.json   # then drop the crypt-hidden lantern as before
    NI3D_EXTRA_L=150 venv/bin/python scenes/crypt.py -- --scale 4 --samples 160 --x -13.02 --y 3.5 --cam level44 --yaw 90 --size 1.3 --box=-140,170,286,300 --moon 160,22.1 --front 2.6 --passes --out out/cis5/v2n_crypt_s4.exr
    venv/bin/python pixel/sprite.py out/cis5/v2n_crypt_s4.exr 4 out/cis5/v2n/crypt '{"exposure": 2.0}' 25
    venv/bin/python tools/portal.py out/cis5/v2n/crypt_hole.png out/cis5/v2n/crypt_hole.json out/cis5/v2n/portal 12 10
    venv/bin/python tools/crypt_option5.py -- bgwide blend/frostgrave_wide.blend out/fgw/fgw_crypt2_s4.exr 4 128 0 40,200,700,280
    venv/bin/python tools/crypt_shadow_layer.py out/fgw/conv/D.npz out/fgw/D_crypt2.npz out/fgw/drawn/final.png out/fgw/shadow2 120,170,286,300 40,200,700,280
    venv/bin/python tools/stage_preview.py out/fgw/drawn/final.png out/fgw/drawn/moon.json out/cis5/v2n out/fgw/shadow2 out/fgw/preview 260
