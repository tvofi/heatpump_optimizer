#!/bin/sh
# s10-01 and s10-02: the two perturbations run_probes.py carries, on the same private copy
cd "$HOME/work/d6/tree" || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub
for p in switch_alone_modulates cop_sensor_needs_heat; do
  python3 dev/audit/rounds/round13/D6/s10/run_probes.py --perturb $p > "$HOME/work/d6/$p.out" 2>"$HOME/work/d6/$p.err"
done
cd "$HOME/work/d6" || exit 1
for f in probes switch_alone_modulates cop_sensor_needs_heat; do
  a=$(awk -F'\t' '$5=="CONTRADICTS" && $2 ~ /fi\.json/{print $3}' $f.out | sort -u | wc -l)
  b=$(awk -F'\t' '$5=="CONTRADICTS" && $2 ~ /architecture\.md/{print $3}' $f.out | sort -u | wc -l)
  echo "$f fi_distinct=$a arch_distinct=$b"
done
