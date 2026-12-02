# art-pipeline: how Necro Imperium's new art is made

This folder is the art pipeline's source: Python and Blender (`bpy`) scripts that build the stages as 3D scenes and
convert them to pixel art, draw the units and enemies as pixel art in code, and make the live stage layers (fire
light, particles, Glimpses). No generative image AI, paid service or external API is used.

- It is kept apart from the game: nothing in `game/` imports it, and it never writes into `game/` by itself.
  Finished assets reach the game only after review (Review Desk, `C:\Programming\DevManagement\Process\ASSET_REVIEW.md`),
  when the art pipeline commits the approved files under `game/public/assets/`. Art direction, process, naming, layout and review rules: the MADD, `C:\Programming\NecroImperium\docs\MASTER_ART_DIRECTION_DOCUMENT.md` on the owner's PC (its only copy).
- Not committed (rebuilt by the scripts): `venv/`, `out/` (renders and EXRs), `blend/` (the saved Blender scenes).
  Run commands from this folder, as the sections below describe.
- Delivered packages (backdrops, live layers, unit sheets, previews) also go to the owner's PC under
  `C:\Programming\NecroImperium\art-pipeline-3d\`.

---

## The 3D stage pipeline (first written for Frostgrave Pass)

This folder builds game backdrops as real 3D scenes in Blender, entirely from Python code, and converts the
multi-pass renders into pixel art that fits the game's backdrop contract. No generative image AI, paid service or
external API is used anywhere. Everything runs headless on Linux with CPU rendering.

The first scene is **Frostgrave Pass**, a 3D reinterpretation of the production stage `bg_frost` (the watch
terrace). It is experimental and lives apart from the production art in `necro-alpha`; nothing here overwrites
production files.

This README is written so that another AI agent (or a person) can reproduce, change and extend the work.

**Delivered folder layout:** `final/` holds the finished backdrop and variants, `comparisons/` the comparison
sheets, `ASSESSMENT.md` the honest evaluation, and `source/` the code (the repository root for every command
below). Rendered EXRs are not included because they are 250 to 460 MB each; `run_all.sh` recreates them.

---

## 1. Setup (about 5 minutes)

Requirements: Linux x86-64, **Python 3.13** (the `bpy` 5.3 wheel needs exactly 3.13), about 4 GB RAM free, 2 GB disk.

```bash
python3.13 -m venv venv
./venv/bin/pip install -r requirements.txt        # bpy 5.3.0, numpy, scipy, pillow, OpenEXR
# Only for the Eevee experiment (scenes/eevee_toon.py) on a machine with no GPU:
sudo apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri mesa-vulkan-drivers libxi6 libxrender1 libxkbcommon0 libsm6
```

`bpy` from PyPI is the official Blender build packaged as a Python module, so no Blender installer is needed and
no GUI is ever opened. If the machine has an NVIDIA or AMD GPU, set Cycles to GPU in `lib/stage.py`
(`render_settings`): renders were made on 4 CPU cores and get roughly 5 to 15 times faster on a GPU.

Smoke test: `./venv/bin/python tests/smoke.py CYCLES` and `./venv/bin/python tests/smoke.py BLENDER_EEVEE` each render
a test head into `tests/`, and the Cycles run prints the render devices it found.

## 2. Reproduce the final backdrop

Run every command from this folder (the repository root).

```bash
# 1) build the scene and render all passes at 4x the native size (2080x1920), 128 samples: about 9 min on 4 CPU cores
./venv/bin/python scenes/frostgrave.py -- --scale 4 --samples 128 --passes \
      --out out/fg_final_s4.exr --save blend/frostgrave_night.blend

# 2) convert to 520x480 pixel art (+ x4 nearest-neighbour enlargement + emissive map): about 30 s
./venv/bin/python pixel/run.py out/fg_final_s4.exr 4 out/final final
#    -> out/final/final.png (the backdrop), final_e.png (emissive map for the game's bloom), final_x4.png

# 3) emulate the in-game presentation (portrait phone view with units and the post shader)
./venv/bin/python -c "from tools.ingame import view; view('out/final/final.png','out/final/final_e.png','out/final/ingame_portrait.png','portrait')"
```

`run_all.sh` runs every render and conversion used for the deliverables (final night, dawn, snowstorm, pitched
camera, double density, Eevee cel test) and then `make_sheets.py` assembles the comparison sheets. A full run takes
roughly 40 minutes on 4 CPU cores.

### Scene options (`scenes/frostgrave.py -- ...`)

| flag | values | meaning |
|---|---|---|
| `--light` | `night` (default), `dawn`, `blizzard` | lighting rig and sky, see `LIGHTS` in the scene |
| `--cam` | `level44` (default), `pitched`, `low` | camera, see `CAMERAS`; `level44` matches the game's lane rows |
| `--scale` | 2 to 4 | render size as a multiple of the native 520x480 (supersampling for the converter) |
| `--density` | 1 or 2 | native pixel density; 2 makes a 1040x960 backdrop with twice the pixel detail |
| `--samples` | 24 to 128 | Cycles samples (adaptive sampling, denoised by Cycles' default denoiser) |
| `--passes` | | write a multilayer EXR with every pass the converter needs |
| `--save` | path | save the generated scene as an editable `.blend` |

Without `--passes` the script writes a plain PNG preview, which is the quickest way to check a scene change
(`--scale 1 --samples 16` takes about 20 seconds).

The printed projection table (`lane front -> 520x480 px (...)`) checks the game contract: the lane must cover rows
366 to 460, the crypt stands near x 84, enemies spawn near x 500.

### Converter options (`pixel/run.py <exr> <S> <outdir> <presets> '<json overrides>' [tag]`)

`S` must equal the `--scale` used for the render. Presets live in `pixel/stylise2.py` (`PRESETS`); every key in
`CFG` can be overridden with the JSON argument, for example

```bash
./venv/bin/python pixel/run.py out/fg_blizzard_s3.exr 3 out/blizzard final \
   '{"moon": false, "stars": false, "exposure": "auto", "air_k": 0.0011, "air_col": "#9aa6bb", "fog_col": "#a3aec2"}'
```

The first run on an EXR caches the downsampled passes as `D.npz` in the output folder, so restyling takes seconds.

## 3. How it works

### 3a. Scene construction (`lib/`, `scenes/`)

Everything is procedural Python. No asset is downloaded or hand-modelled.

* `lib/arch.py` is the architecture kit. Coursed masonry walls are made of individual bevelled stones with a mortar
  core, openings (arched or lintelled windows and doors with jambs, voussoirs, sills, shutters, mullions and recessed
  glass), quoins and cap stones. Round masonry is used for towers. There are timber-frame walls, shingle and slate
  roofs (gable, hip, half-hip, cone, pyramid) with procedural snow sheets that follow the roof planes and end in an
  eave roll with icicles, stairs, and battlements.
* `lib/nature.py` builds pines (whorls of drooping, ragged, snow-laden fronds), chiselled rocks, bare trees and Poisson
  scattering.
* `lib/props.py` has torches, lanterns, braziers, barrels, crates, gravestones, fences, banners and carts. Every light
  prop adds its own point light.
* `lib/mats.py` holds the procedural materials. Each is a Principled BSDF with noise-driven colour variation,
  per-stone hue jitter, snow that settles on up-facing surfaces and grime near the ground. Each material is tagged
  with a **material class** (snow, stone, timber, needles and so on) that the converter uses for palettes.
* `lib/stage.py` handles the render setup (Cycles CPU, OIDN denoise, light groups `moon`, `sky` and `warm`), the
  passes, cameras and sky; `lib/scatter.py` handles the Geometry Nodes forest scattering.
* `scenes/frostgrave.py` assembles the stage: battle lane, retaining wall and stair, inn, cottage, tower, chapel and
  graveyard, gatehouse, bastion rock, pines, a forested valley, and distant ridged-multifractal mountains. It has
  three lighting rigs and three cameras.

### 3b. Render to pixel art (`pixel/`)

The renderer is used as a **source of information**, not of final pixels. The steps are:

1. **Multi-pass render** at S x native size: beauty, depth, position, normal, object and material index, diffuse
   colour (albedo), emission, AO and light groups (`pixel/exr.py` loads them).
2. **ID-aware downsample** (`convert.id_downsample`). Each native pixel takes the object and material that hold the
   majority of its S x S samples, with ties going to the nearest sample, and averages only those samples. Edges stay
   crisp and single-coloured (no anti-aliasing smear), thin details survive, and every pixel keeps clean pass values.
3. **Separate light from colour.** Irradiance is (beauty − emission) / albedo.
   * Light is **quantised in exposure stops** (`band_step` 0.38 EV), which gives banded, painterly light pools around
     lamps.
   * Albedo is **posterised per material** (k-means, `albedo_k`), so stones and planks keep a few flat tones.
4. **Atmosphere** from the position and depth passes: aerial perspective (distance haze) plus a valley mist that
   pools at low altitude. A sky grade darkens the zenith.
5. **Colour styling**: shadows drift towards blue-violet and lights towards warm (OKLab hue shift), and mid-tone
   vibrance is raised, because renders come out greyer than painted pixel art.
6. **Per-material palettes.** Each material class gets its own small k-means palette, sized by its screen area and
   capped at 18 colours. That keeps material identity (snow never borrows a stone colour) and forms clean clusters.
   Ordered (Bayer) dither is used only in the sky and in fog transitions. Isolated orphan pixels are cleaned up.
7. **Hand-drawn conventions** that a pixel artist would apply:
   * a selective dark outline on near depth silhouettes only (nothing beyond 300 m);
   * a one-step lighter rim along up-facing top edges (snow caps);
   * mode-filter simplification of the far field;
   * slight darkening of the bottom foreground strip;
   * a drawn pixel moon with ring halo, and stars that avoid the halo and the top band.
8. **Emissive map** (`pixel/emissive.py`): windows, flames and lamps for the game's additive bloom, in the same format
   as the production `bg_*_e.png` files.

`pixel/convert.py` holds the building blocks. `stylise2.py` is the current converter; `stylise.py` is the first
version, kept for the method comparison.

### 3c. Review tools (`tools/`)

* `ingame.py` emulates the game's own presentation of a backdrop (portrait 270x600 view with sky extension, the unit
  atlas on the lane, post shader with ambient, bloom, fog band, frost grade and vignette). It needs `ref/atlas.png`,
  `ref/atlas.json` and, for the old-versus-new comparison, `ref/bg_frost.png`, all copied from the game build (set
  `NI3D_REF` to point elsewhere).
* `sheets.py` makes labelled grids and nearest-neighbour crops.
* `snowfall.py` makes a static preview of a falling-snow particle layer. In the game this should be an animated
  particle layer, not baked into the backdrop.

## 4. Game integration

The output follows the existing backdrop contract of necro 0.15: a 520x480 PNG plus a `_e` emissive PNG of the same
size, with the lane on rows 366 to 460. To try it in the game, copy `final/bg_frost3d.png` and
`final/bg_frost3d_e.png` next to the existing stage art and point a stage at them. The old art stays untouched.
The portrait view extends the sky from the top rows as it already does.

## 5. Making a new stage (checklist for an agent)

1. Copy `scenes/frostgrave.py` to `scenes/<stage>.py`. Keep `setup_camera`, the `level44` camera and the lane
   geometry (y 0 to 11 at z 0) so the battle lane lands on rows 366 to 460. Check the printed projection table.
2. Compose with the kit (`arch`, `nature`, `props`). Give every object a unique `pass_index`, because the converter
   needs the object IDs. Give every material a class from `mats.CLASS`; add a class for a new material family.
3. Iterate with fast PNG previews (`--scale 1 --samples 16`). Look at the result at 2x and 4x nearest-neighbour, not
   only scaled down.
4. Render with `--passes` at `--scale 3` or `4` and convert with the `final` preset. Tune `exposure`, the fog values
   (`fog_col`, `air_col`, `valley_*`, `air_k`), `sky_grade` and `fg_dark` per stage.
5. Check `ingame.py` in portrait and landscape with units on the lane: the lane must stay readable behind the
   sprites, and lights must not compete with unit silhouettes.
6. Save the `.blend` (`--save`) so a person can open the scene in Blender if they ever want to.

## 6. Folder map

```
lib/        scene-building kit (architecture, nature, props, materials, render stage, scatter, utilities)
scenes/     frostgrave.py (the stage), eevee_toon.py (in-renderer cel-shading experiment)
pixel/      exr loading, conversion building blocks, the converter (stylise2), batch runner, emissive map
tools/      in-game emulation, contact sheets, snowfall preview
tests/      smoke test and kit test benches (arch, nature, close-ups)
blend/      editable .blend files of the generated scenes (night, dawn)
ref/        copies of the game's unit atlas and the old bg_frost (read only, for comparisons and the emulation)
page/       the presentation page (HTML) published as an artifact
run_all.sh  every render + conversion used for the deliverables
make_sheets.py  builds final/, comparisons/ and the page images from the outputs
package.sh  assembles the delivered folder
```
