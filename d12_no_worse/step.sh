#!/bin/bash
# bash d12_no_worse/step.sh [PYTHON]: thirteen days, four draws, per commit and per form
set -u
J=$(cd "$(dirname "$0")" && pwd); PY=${1:-python3}; W=$(mktemp -d); O=$J/out-step; mkdir -p "$O"; N=$(nproc); export PYTHONDONTWRITEBYTECODE=1
grep -m1 'model name' /proc/cpuinfo
while read -r label sha form; do
  [ -d "$W/$label" ] || { mkdir -p "$W/$label"; git archive "$sha" custom_components tests | tar x -C "$W/$label" || exit 1; }
  for k in $(seq 0 $((N - 1))); do "$PY" -W ignore "$J/step.py" "$W/$label" "$label" "$form" "$O/$label.$form.$k.jsonl" "$J/thirteen.json" "$k/$N" > "$W/$label.$form.$k.txt" 2>&1 & done; wait
  echo "$label $form $(cat "$O/$label.$form".*.jsonl | wc -l) of 52 lines, $SECONDS s"; grep -h "Error" "$W/$label.$form".*.txt | sort | uniq -c | head -3
  "$PY" "$J/stepsum.py" "$O" > "$J/table.txt"
done <<L
v11.2.0 ab7f45c2ad693af71ac60614e56cfc76a5e91581 none
ca2af75a ca2af75a9dacc7068d1746f81383be35eba31db9 none
b1b5665b b1b5665b39f96cc8fcdfcf3981c3bea065384117 none
7a2f25e0 7a2f25e064c3fe0072b68c395ce730db2a742bc8 none
a8e8a5af a8e8a5affec7e1242a9c6b999de79f34e189c3b4 none
613130a3 613130a37190c6b97f474c9add3749bed02345ab none
613130a3 613130a37190c6b97f474c9add3749bed02345ab own
613130a3 613130a37190c6b97f474c9add3749bed02345ab full
613130a3 613130a37190c6b97f474c9add3749bed02345ab served
613130a3 613130a37190c6b97f474c9add3749bed02345ab own+served
L
cat "$J/table.txt"
