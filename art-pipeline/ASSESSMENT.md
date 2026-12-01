# Assessment: 3D to pixel art pipeline, first stage (Frostgrave Pass)

Written by the agent that built it, after inspecting every output at native size, at game size (in-game
emulation) and at 2x and 4x nearest-neighbour zoom. It tries not to oversell anything.

## Verdict

The pipeline works end to end. It builds a real 3D stage from code only, renders it with every pass the
converter needs, and turns that into a 520x480 backdrop plus an emissive map in the game's existing format. No
paid service, external API or generative image model is used.

Against the current hand-made `bg_frost`, the new backdrop is clearly ahead in the things the brief asked for:
lighting (warm light pools and a moonlit cool key), atmosphere (a hazed valley and mountains, a misty layer between
the village and the peaks), depth (five or six readable planes instead of two), and believable architecture (coursed
masonry, roofs with snow that follows the slope, solid stairs, a gatehouse with a real arch).

At 1x and 2x it reads as pixel art. At 4x zoom, about two thirds of the picture still holds up as deliberate pixel
work, and a few areas give away that it is a processed render (see "What is still weak"). Measured against the
Octopath Traveler benchmark: the light, the layering and the diorama feel are in the same family, especially with
the pitched camera. It does not reach the hand-placed clarity of a top pixel artist's environment. The remaining gap
is in the large flat areas and the far forest, not in the buildings.

## What worked

1. **Code-built 3D at real complexity.** The stage has 88 objects, about 565,000 unique polygons, and 59,000 instanced
   pines (about 190 million triangles at render time). It rebuilds from Python in about 2 seconds. The kit (masonry
   with real openings, five roof types with procedural snow, pines, rocks, light props) is reusable for other stages.
2. **ID-aware downsampling** is the single most important technique. It renders at 4x and gives each output pixel to
   the object and material that own most of its samples. Edges come out crisp and single-coloured, with no
   anti-aliasing smear, and thin things like fence bars, crosses and lamp posts survive as clean 1 px lines.
   Plain box or point downsampling looks like a blurry or jaggy photo by comparison (sheet 03).
3. **Separating light from colour.** Dividing the beauty pass by albedo gives pure lighting, which can be quantised
   in exposure stops. The banded light pools around doors, the brazier and the gate torches are the most painterly
   part of the picture.
4. **Per-material palettes plus one shared atmospheric palette** for the hazed far field. Snow never borrows a stone
   colour, the warm windows stay saturated, and the distant valley becomes one calm misty layer instead of noise.
5. **Atmosphere from the passes.** Height fog and aerial perspective come from the position and depth passes, so
   they follow the real terrain: mist sits in the valley, not on the village.
6. **Cheap variations.** Dawn, snowstorm, a different camera and a double-density version each needed only a
   lighting or camera switch plus converter settings. Each renders in 2 to 3 minutes.
7. **The game contract held.** The lane lands on rows 366 to 460 (checked by projecting the 3D lane into the
   image), the crypt side is clear, and the emissive map comes straight from the emission pass.

## What failed or was dropped

* **Low camera.** A ground-level camera exposed how the stage is built for one view: tiny mountains and an empty
  sky. It was dropped.
* **Eevee in-shader cel shading.** The idea was to quantise light inside the renderer and skip the converter. The
  first attempt turned every warm light green, because the hue interpolation crossed green, and crushed dark stone
  to black (sheet 05c). The fixed version is a fair alternative look: crisp, high-contrast and graphic. It has no
  atmosphere or palette control, the far forest is a dense speckle, and edges are jaggier because there is no
  ID-aware downsampling. On this machine (no GPU, software OpenGL) it took 5.5 minutes, longer than Cycles. On a
  GPU it would run in near real time, which makes it worth keeping as a fast preview or animation path, not as the
  main look.
* **Global palettes and plain Bayer dither** (converter v1). Materials bled into each other and the sky turned into
  scanline stripes. They were replaced by per-material palettes and checker-only transitions.
* **First roof snow.** Noise-driven coverage left dents and dirty-looking bare patches. Coverage was raised to
  0.8 to 0.95, which is cleaner but plainer.

## What is still weak (visible at 4x)

* **Large snow fields** (the lane and the foreground drift): the light banding turns smooth gradients into contour
  rings. Dithering the band edges made it noisier, so this trade-off is unresolved. It is mostly hidden under the
  units in game.
* **Mid-distance forest:** thousands of pines at 1 to 3 px each become speckle. The shared fog palette and the
  far-field mode filter calm it down, but a pixel artist would paint tree-line silhouettes there instead.
* **Masonry reads a little too regular** (an even grid of stones) on the retaining wall.
* **The stair** reads as a light zigzag stripe rather than as steps.
* **Two-dimensional additions:** the moon disc, its halo rings and the stars are drawn by the converter, not
  rendered. That is deliberate (it gives a cleaner result), but it means the pipeline is a hybrid.
* **Every stage needs hand-tuning** of exposure, fog colours, sky grade and foreground darkening by eye.

## Limitations

* **No GPU here.** Everything ran on 4 CPU cores. The final 2080x1920 render at 128 samples took 8.5 minutes, a
  3x direction test took about 2 minutes, a 2x preview about 30 seconds, and a conversion about 30 seconds (6
  seconds when restyling from cache). A mid-range GPU should cut renders by roughly 5 to 15 times.
* **Static image.** Flames and lamps do not animate; the game's emissive bloom carries the flicker. Falling snow
  should be a particle layer in game (the snowfall image is only a preview).
* **Editing is by code.** The `.blend` files open in Blender for a person, but the source of truth is the Python
  scene file.
* **Tooling pin:** the `bpy` wheel needs Python 3.13 exactly.

## Scalability

* **Cost per stage is time, not money.** A new stage that reuses the kit needs a composition script (the frost
  stage is about 450 lines), 10 to 20 minutes of rendering and conversion on CPU, and a tuning pass. A new biome,
  such as desert, swamp or interiors, needs new kit pieces and materials first.
* **Consistency comes for free** when every stage uses the same camera rig, unit scale and converter preset, which
  is the main advantage over hand-painting each stage.
* **Resolution scales.** The double-density test (1040x960) came out of the same scene with no new art, which suits
  the dedicated PC version.
* **Not built yet but straightforward:** parallax layers. The depth and position passes already allow splitting one
  render into sky, far, mid and near layers.

## Game integration

`final/bg_frost3d.png` and `final/bg_frost3d_e.png` follow the necro 0.15 backdrop contract (520x480 plus the
emissive map, lane on rows 366 to 460). The in-game emulation, which uses the real unit atlas and an approximation
of the post shader, shows units staying readable against the lane. Because it is an emulation, the real check is
loading the backdrop as an extra stage in a development build on a phone, with the old art untouched.

## Recommendation

Adopt this as the environment pipeline for stage backdrops, with the night `final` preset as the house style, and
keep hand-made art for units and UI. Next steps, in order:

1. Load `bg_frost3d` as an alternative stage in a development build and judge it on a real phone.
2. Fix the two weak areas in the converter: painted gradients on large snow fields, and silhouette cards or a
   painted tree line for the mid-distance forest.
3. Add parallax layer export (sky, far, mid, near) from the same render.
4. Build the second stage with the kit to measure the real per-stage effort.
5. If a GPU machine is available, move rendering there to make iteration several times faster.
