#!/bin/bash
# behaviour.sh BASE_TREE GAMED_TREE OUTDIR: the same test scripts on both trees, two at a time; one line each: exit code and count of failing lines
export PYTHONPATH=tests/hastub; mkdir -p "$3"; B=$(realpath "$1"); G=$(realpath "$2"); O=$(realpath "$3")
one() { t=$1; w=$2; n=$3; o=$4/$n.$(basename $t).txt; cd "$w"; case $t in *.mjs) c="node";; *) c="python3";; esac
  timeout ${LIMIT:-420} $c tests/$t > "$o" 2>&1; r=$?; echo "$t $n exit $r fail-lines $(grep -ciE '^ *(FAIL|✗|not ok)' "$o") ok-lines $(grep -ciE '^ *(ok|✓|PASS)' "$o")"; }
export -f one
for t in ${TESTS:-features_model.py features_dhw.py features_inputs.py features_actuation.py features_plan.py features_surface.py manual_plan.py block_duty.py edge.py validate.py card.mjs plan_view.py structure.py arch_score_head.py}; do
  echo "$t $B base $O"; echo "$t $G gamed $O"; done | xargs -P 2 -L 1 bash -c 'one "$0" "$1" "$2" "$3"'
