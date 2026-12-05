# bg_frost_2 (the lake tower): approved, ready to promote

Approved in review 20261203-0618-frostgrave-tower-pixel (2026-12-05). Not promoted yet: the owner wants all assets made
before any are put in the game (2026-12-05). When promotion starts, copy these into game/public/assets/.
Still to make: live layers in fx/frost_2/ (fire_patches with art-pipeline/stages/bg_frost_2/spec.json was started; the
beacon flame size [9, 18] is untested by eye; particles with pfires.json, snow, glints).
Recipe: scenes/frost_tower.py -- --wide --light night_moon --moon 620,60 --scale 4 --samples 128 --passes;
pixel/run.py <exr> 4 conv final (no overrides); NI3D_FAR_Y=900 drawn_backdrop.py; export_lights.py.

Live layers made 2026-12-05 (Art thread, Pipeline 2.11) in fx/: fire/ (beacon, door torch, door glow patches; bg_frost_2.fire.json)
and particles/ (embers, smoke, snow, glints; bg_frost_2.particles.json). Re-rendering on Blender 5.2 and the GPU differs
from the approved PNG in about 6% of pixels, so the patches were cut with the approved PNG as drawn/final.png. Only pixels
where the re-render matches it animate, so nothing seams. In review 20261205-1505-stages-pixel-and-live.
