# Frostgrave live layers: rim key light, fire light, particles and the Glimpse

Everything in this folder is drawn over the existing Frostgrave backdrop (`frostgrave-wide/bg_frost.png`, 1040x480).
Nothing in the backdrop or the production art is changed.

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

This covers 14 lights: 2 braziers, 4 torches, 1 hidden fire in the gate passage, and 7 lanterns and lamp posts.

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

**`startle`: 17 frames.** A click on a clickable peek frame jumps to startle frame 0.
1. He jolts, with his eyes wide.
2. The chamberstick flies out of his hand.
3. The door slams, and snow shakes off the lintel.
4. The chamberstick tumbles into the snow with a puff.
5. Its flame sputters out in a wisp of smoke.

The last frame holds: the door is shut and the chamberstick lies in the snow.

**`keepsake`.** This is the unlit chamberstick lying in the snow (`glimpse_keepsake.png` at x 434, y 307). Show it until it's collected.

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

Rebuild everything with these commands:

    venv/bin/python tools/fx/dump_lights.py -- blend/frostgrave_wide.blend out/fx/lights_all.json
    venv/bin/python tools/fx/fire_patches.py out/fx/fire          # about 5 minutes on 4 cores
    venv/bin/python tools/fx/particles.py out/fx/particles
    venv/bin/python tools/fx/glimpse.py out/fx/glimpse
    venv/bin/python tools/fx/preview_all.py out/fx out/fx/wide.mp4 0,0,1040,480 2 12 'peek@1.0,startle@7.0+14'
