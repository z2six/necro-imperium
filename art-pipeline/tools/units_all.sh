cd /home/claude/ni3d
for u in warrior hulk wraith paladin sister recruit necromancer necromancer_moon; do for st in chibi cel tall; do
bash tools/unit_run.sh $u $st 4 ${1:-64} > /dev/null 2>&1 || echo "FAIL $u $st"; done; done; echo ALLDONE
