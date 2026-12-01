#!/bin/bash
# Render the crypt from every camera preset and several turns, into one oversize sprite box per variant,
# then convert each to pixel art. Usage: tools/crypt_variants.sh [outdir]
set -e
cd "$(dirname "$0")/.."
OUT=${1:-out/crypt_var}; mkdir -p "$OUT"
for cam in low level44 pitched iso30 high; do
  for yaw in 0 20 40 65; do
    n="${cam}_y${yaw}"
    ./venv/bin/python scenes/crypt.py -- --scale 4 --samples 128 --fit --size 0.7 --x -13 --y 1.3 --cam $cam --yaw $yaw \
      --height 176 --box=-124,250,220,220 --passes --out "$OUT/$n.exr" 2>&1 | grep -E "fitted|bbox|^render|Error" | sed "s/^/$n: /"
    ./venv/bin/python pixel/sprite.py "$OUT/$n.exr" 4 "$OUT/$n" '{"exposure": 2.0}' 25 2>&1 | tail -1 | sed "s/^/$n: /"
  done
done
