# render + convert one unit in one style: unit_run.sh <unit> <chibi|cel|tall> [S] [samples] [exposure]
cd /home/claude/ni3d
u=$1; st=$2; S=${3:-4}; n=${4:-64}; ex=${5:-1.0}
body=$st; conv=shaded; [ "$st" = cel ] && body=chibi && conv=cel
mkdir -p out/units
venv/bin/python scenes/units.py -- $u $body out/units/${u}_${st}.exr $S $n 2>&1 | grep -i "error\|Traceback" -A 3
venv/bin/python pixel/unitsprite.py out/units/${u}_${st}.exr $S out/units/${u}_${st} $conv $ex
