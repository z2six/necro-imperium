# Frostgrave live layers: rim key light, fire light, particles and the Glimpse

Everything in this folder is drawn over the Frostgrave backdrop (`frostgrave-wide/bg_frost.png`, 1040x480).
Nothing in the production art is changed.

## v2 (this version): what changed since 0.16.1

- **Use it with `frostgrave-wide` v2.** The backdrop changed at the gate (lantern post removed, double door in the
  gatehouse arch), and the fire patches are cut from the new backdrop.
- **Fire: 12 patches, was 14.** `gate_passage` (the fire inside the passage, now shut) and `lantern_gate` (the
  lantern post in front of the left gate torch, now gone) are removed. Delete their four PNGs
  (`gate_passage_col.png`, `gate_passage_em.png`, `lantern_gate_col.png`, `lantern_gate_em.png`). `torch_gate_l`,
  `torch_gate_r` and `brazier_gate` were redone over the new gate; the others come out the same.
- **Particles.** `bg_frost_glints.png` is redone, because the snow in front of the gate changed. The emitters are
  the same.
- **Glimpse: new startle** (20 frames, 2 s), described in section 4. The peek is unchanged.

**Coordinates.** All x and y values are backdrop pixels of the 1040x480 image, unless a field says "world". To get world x, subtract 260 (`lights.json` uses world x).

To see it all playing together, open `preview/frostgrave_live_wide.mp4` (whole stage at 2x). Close-ups:
- `frostgrave_live_gate_x3.mp4`: the terrace and the gate.
- `frostgrave_glimpse_x8.mp4`: the inn door, with the peek and then a click.

## 1. `bg_frost.key.json`: the rim key light

This is an array with one key light for this stage, the moon:

`{"type":"dir","x":420,"y":22.1,"dx":-0.648,"dy":-0.762,"back":0.97,"color":"#bccff5","strength":0.8,"rim":1}`

- `dir` means one direction for the whole stage.
- `dx`, `dy` is the unit vector on screen (y down) from a sprite toward the light.
- `back` is how far behind the subject the light is: 1 is straight behind, 0 is from the camera side.
- The colour is the 3D moonlight's colour.
- `point` keys (for later stages) give the direction per sprite, toward x, y.

## 2. `fire/`: flickering light pools and animated flames

This covers 12 lights: 2 braziers, 4 torches, and 6 lanterns and lamp posts.

**How the frames are made.** Each light's own share of the warm light was taken from the 3D render, so the shadows are the real ones. In frame f the light burns at `levels[f]` times its baked power, and the stage is restyled from its render passes using the stage's own palettes. So a pool on the walls and snow grows and shrinks band by band, in the backdrop's colours, and does not just get brighter or darker.

**Flames.** The baked flame pixels are replaced by a hand-animated pixel flame: tongues rise, cool and break off, with an ember now and then. The pool's level follows the flame's size. The lanterns' glass breathes with their level.

**Files and fields.** `bg_frost.fire.json` lists each patch:
- `x`, `y`, `w`, `h`: placement and size.
- `frames`, `fps`: 12 frames at 10 fps for fires, 8 frames at 8 fps for lamps.
- `col`, `em`: the two strips. Each holds the frames side by side, as RGBA.
- `levels`: the light's power per frame.
- `light`: the light's `lights.json` position, in world x.

**How to draw them.**
- Draw the `col` strip frame over the backdrop, and the `em` strip frame over the emissive map, both with normal alpha.
- Draw them right after the backdrop, before the crypt's shadow and glow layers.
- Transparent pixels never change, so neighbouring patches can overlap.
- Start each patch at a random frame. A random hold of 0 to 2 frames now and then keeps neighbours from pulsing in sync.
- The live glow you already draw per light can stay, but scale it by `levels[f]`. It can also be smaller now, because the pool is in the pixels.

## 3. `particles/`: embers, smoke, snowfall and snow glints

`bg_frost.particles.json` has 12 emitters, in the format agreed with Main Dev:

| Emitter | What it is | Rate | Life | Feeds bloom |
|---|---|---|---|---|
| Embers (one per fire) | Single pixels rising from each flame tip, cooling from yellow to red | Up to 4/s | Up to 1.8 s | Yes |
| Brazier smoke | Dark puffs that grow from 1 to 3 px | 2.5/s | 2.5 to 3.6 s | No |
| Inn chimney smoke | Moonlit grey-blue, drifting right | 1.8/s | 4 to 6 s | No |
| `snow_far` | Behind the units | 40/s | Until off screen | No |
| `snow_near` | In front of the units; some flakes are 2x2 | 12/s | Until off screen | No |
| `snow_glints` | Single-pixel twinkles on moonlit snow, spawning on the white pixels of `bg_frost_glints.png`; one in five peaks as a small plus | 7/s | 0.35 to 0.7 s | Yes |

**How to draw them.**
- Draw every particle at whole pixels, with no smoothing.
- A colour ramp is a list of steps `[t, colour, alpha]`, not a gradient.
- `sway` is `[amplitude px, Hz]`.
- `sort_y` is the row a particle sorts at against units: 0 is behind everything, 480 is in front.

## 4. `glimpse/`: the innkeeper at the inn door (visuals only)

The inn door is at x 418 to 429, y 275 to 300 (`door` in the JSON). The doorway is 12 x 26 px, so the innkeeper is drawn at the backdrop's own density. The room behind the door is dark, so his candle lights his face from below.

**`peek`: 38 frames at 10 fps, about 3.8 s.**
1. The latch clicks and the door opens a crack, then wider.
2. The candle comes first, then his head in a nightcap.
3. He looks left, ahead, right, left again and ahead.
4. He goes back in and the door closes.

Frames in `clickable` are the ones where he can be clicked. `hit_box` is `[x, y, w, h]`.

**`startle`: 20 frames at 10 fps, 2 s.** A click on a clickable peek frame jumps to startle frame 0.
1. Frames 0 to 4: he jolts, wide-eyed, and a small "!" appears above his head. The chamberstick slips out of his
   hand and drops straight down (about half a second, as a real fall of that height takes).
2. Frame 5: it lands on the doorstep, lies on its side and kicks up a little snow.
3. Frames 5 to 9: he stares down at it, frozen, his empty hand still up, while its flame sputters out. The "!"
   stays for these frames too, so the shock lasts about a second in all.
4. Frames 10 to 13: he looks up, backs in, and the door shuts. The slam shakes a little snow off the lintel.
5. Frames 14 to 19: the door stays shut and the chamberstick lies on the step.

The last frame holds: the door is shut and the chamberstick lies in the snow.

**`keepsake`.** This is the unlit chamberstick lying in the snow (`glimpse_keepsake.png` at x 423, y 301). Show it until it's collected.

**When to play it.** Play the peek now and then, for example every 40 to 90 seconds. The click and zoom logic is for later.

## Source

The `source/` folder holds the scripts (they run from the 3D pipeline's repository root):
- `tools/fx/pools.py`: each light's share of the warm light.
- `tools/fx/stylise_fx.py`: the converter with a palette lock, patched in memory. `pixel/stylise2.py` is not changed.
- `tools/fx/fire_patches.py`: the fire and lamp patches.
- `tools/fx/particles.py`: the emitters and the glint mask.
- `tools/fx/glimpse.py`: the Glimpse sprites, drawn as pixel maps in code.
- `tools/fx/preview_all.py`: the preview renderer, with a small particle simulator that follows the JSON.
- `tools/fx/dump_lights.py`: the scene's lights.
- `tools/fx/fix_gate.py`: the v2 scene fixes (lantern post, wall-core slab, double door) and the region re-render.
- `tools/fx/splice_region.py`: splices the re-rendered region into the backdrop with the stage's own palettes.

Rebuild everything with these commands (v2: the FX run on the spliced backdrop in out/fgw2):

    venv/bin/python tools/fx/fix_gate.py -- blend/frostgrave_wide.blend blend/frostgrave_wide_v2.blend out/fgw2/fix_s4.exr 620,260,832,412 4 128
    venv/bin/python tools/fx/splice_region.py out/fgw out/fx out/fgw2/fix_s4.exr 620,260,832,412 out/fgw2
    venv/bin/python tools/fx/dump_lights.py -- blend/frostgrave_wide_v2.blend out/fgw2/lights_all.json
    export NI3D_FG=out/fgw2 NI3D_FXDATA=out/fgw2
    venv/bin/python tools/fx/fire_patches.py out/fx2/fire          # about 5 minutes on 4 cores
    venv/bin/python tools/fx/particles.py out/fx2/particles
    venv/bin/python tools/fx/glimpse.py out/fx2/glimpse
    venv/bin/python tools/fx/preview_all.py out/fx2 out/fx2/wide.mp4 0,0,1040,480 2 12 'peek@1.0,startle@7.0+14'
