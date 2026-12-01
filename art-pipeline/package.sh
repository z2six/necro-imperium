#!/bin/bash
# Assemble the deliverable folder from this repository: final art + comparisons (from make_sheets.py) + source.
# Usage: ./package.sh <destination folder>
set -e
cd "$(dirname "$0")"
DST=${1:?destination}
mkdir -p "$DST/source/blend" "$DST/source/tests"
cp -r deliver/final deliver/comparisons "$DST/"
cp README.md ASSESSMENT.md "$DST/"
for d in lib scenes pixel tools ref page; do cp -r "$d" "$DST/source/"; done
find "$DST/source" -name __pycache__ -type d -prune -exec rm -rf {} +
cp tests/*.py "$DST/source/tests/"
cp README.md ASSESSMENT.md requirements.txt run_all.sh make_sheets.py package.sh "$DST/source/"
cp blend/frostgrave_night.blend blend/frostgrave_dawn.blend "$DST/source/blend/"
echo "packaged into $DST"; du -sh "$DST"/*
