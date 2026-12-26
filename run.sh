# usage: bash run.sh <this directory> <full checkout with ca2af75a fetched> <python>
J=$(cd "$1" && pwd); R=$(cd "$2" && pwd); PY=$3; H=ca2af75a9dacc7068d1746f81383be35eba31db9
mkdir -p "$J/out"; W=$(mktemp -d); git -C "$R" worktree add -f --detach "$W/t" $H > /dev/null 2>&1 || exit 1
cd "$W/t"; O=custom_components/heatpump_optimizer/optimizer.py; cp $O "$W/o.py"
n=$(grep -n '^_cg_moving' tests/features.py | cut -d: -f1); [ -n "$n" ] || exit 1
head -n "$n" tests/features.py > tests/_xj.py; cat "$J/tail.py" >> tests/_xj.py
for m in none never-stops-early stops-too-early stops-one-round-late forgets-the-last-flux takes-the-newest-plan later-exchanges-swing; do
  cp "$W/o.py" $O; $PY "$J/mutate.py" $O $m || { echo "not applied $m" >> "$J/out/rows.txt"; continue; }
  (MUT=$m timeout 1500 $PY -W ignore tests/_xj.py > "$W/$m.log" 2>&1; echo "rc $?" >> "$W/$m.log")
  { grep '^ROW ' "$W/$m.log" || { echo "NO ROW $m"; tail -5 "$W/$m.log"; }; } >> "$J/out/rows.txt"
done
echo end >> "$J/out/rows.txt"
