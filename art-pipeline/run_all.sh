#!/bin/bash
# Every render and conversion behind the deliverables. Run from the repository root. ~40 min on 4 CPU cores.
set -e
cd "$(dirname "$0")"
P=./venv/bin/python
mkdir -p out blend
# --- renders (multilayer EXR with all passes)
$P scenes/frostgrave.py -- --scale 4 --samples 128 --passes --out out/fg_final_s4.exr --save blend/frostgrave_night.blend
$P scenes/frostgrave.py -- --scale 3 --samples 48 --passes --light dawn --out out/fg_dawn2_s3.exr --save blend/frostgrave_dawn.blend
$P scenes/frostgrave.py -- --scale 3 --samples 48 --passes --cam pitched --out out/fg_pitched2_s3.exr
$P scenes/frostgrave.py -- --scale 3 --samples 32 --passes --light blizzard --out out/fg_blizzard_s3.exr
$P scenes/frostgrave.py -- --scale 2 --density 2 --samples 32 --passes --out out/fg_d2_s2.exr
$P scenes/eevee_toon.py -- blend/frostgrave_night.blend "$PWD/out/eevee_toon_x2.png" 2
$P -c "import numpy as np; from PIL import Image; a=np.asarray(Image.open('out/eevee_toon_x2.png').convert('RGB')); Image.fromarray(a[1::2, 1::2]).save('out/eevee_toon_native.png')"
# --- conversions
$P pixel/run.py out/fg_final_s4.exr 4 out/final final,faithful,graded,painted,pixel
$P pixel/run.py out/fg_dawn2_s3.exr 3 out/dawn2 final '{"moon": false, "stars": false, "exposure": "auto", "sky_grade": null, "fog_col": "#c7a2a0", "air_col": "#d8a890"}'
$P pixel/run.py out/fg_pitched2_s3.exr 3 out/pitched2 final '{"fg_dark": null, "valley_k": 0.0035, "valley_z": -40.0, "valley_h": 30.0}'
$P pixel/run.py out/fg_blizzard_s3.exr 3 out/blizzard final '{"moon": false, "stars": false, "exposure": "auto", "sky_grade": null, "air_k": 0.0011, "air_col": "#9aa6bb", "fog_col": "#a3aec2", "valley_k": 0.006, "valley_h": 30.0, "valley_z": -12.0}' bz_
$P pixel/run.py out/fg_d2_s2.exr 2 out/d2 final
$P make_sheets.py
