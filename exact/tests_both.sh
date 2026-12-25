# tests_both.sh <patched tree> <unpatched tree> <out>: the scripts naming the removed items, both arms, and the score
P=$1; U=$2; O=$3; mkdir -p "$O"
export PYTHONPATH=tests/hastub
( cd "$P" && python3 tools/audit/archscore/score.py --diff HEAD > "$O/score.txt" 2>&1 )
for s in guard_pins features_model; do
  ( cd "$P" && timeout 1500 python3 tests/$s.py > "$O/$s.out" 2>&1; echo "rc=$?" >> "$O/$s.out" ) &
  ( cd "$U" && timeout 1500 python3 tests/$s.py > "$O/$s.base" 2>&1; echo "rc=$?" >> "$O/$s.base" ) &
  wait
done
