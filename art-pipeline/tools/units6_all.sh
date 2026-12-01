# render and convert all 7 units in all 6 art directions, then build the comparison sheet and stage test
cd /home/claude/ni3d
for u in warrior hulk wraith paladin sister recruit necromancer; do
  for d in toybox gothic snes 8bit hd2d ink; do bash tools/unit6_run.sh $u $d 4 ${1:-64} >/dev/null; done
done
venv/bin/python tools/unit6_sheet.py out/units6 out/units6/directions
