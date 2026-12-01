# render + convert one unit in one art direction: unit6_run.sh <unit> <direction> [S] [samples] [opts-json]
cd /home/claude/ni3d
u=$1; d=$2; S=${3:-4}; n=${4:-64}; opts=$5
if [ -z "$opts" ]; then
  case $u in warrior|hulk|wraith|necromancer) opts='{"ink":"dark"}';; *) opts='{"ink":"pale"}';; esac
fi
mkdir -p out/units6
venv/bin/python scenes/units6.py -- $u $d out/units6/${u}_${d}.exr $S $n 2>&1 | grep -i "error\|Traceback" -A 6
venv/bin/python pixel/unitstyles.py out/units6/${u}_${d}.exr $S out/units6/${u}_${d} $d "$opts"
