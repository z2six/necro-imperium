# bg_frost_2 (the lake tower): approved, ready to promote

Approved in review 20261203-0618-frostgrave-tower-pixel (2026-12-05). Not promoted yet: the owner wants all assets made
before any are put in the game (2026-12-05). When promotion starts, copy these into game/public/assets/.
Still to make: live layers in fx/frost_2/ (fire_patches with art-pipeline/stages/bg_frost_2/spec.json was started; the
beacon flame size [9, 18] is untested by eye; particles with pfires.json, snow, glints).
Recipe: scenes/frost_tower.py -- --wide --light night_moon --moon 620,60 --scale 4 --samples 128 --passes;
pixel/run.py <exr> 4 conv final (no overrides); NI3D_FAR_Y=900 drawn_backdrop.py; export_lights.py.
