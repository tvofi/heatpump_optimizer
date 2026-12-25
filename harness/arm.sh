#!/bin/bash
# arm.sh <tree> <name> <lanes...>: run test lanes of one tree, a log and time per lane
cd "$1"; n=$2; shift 2; export PYTHONPATH=tests/hastub HPO_PLANDATA= PYTHONDONTWRITEBYTECODE=1
for l in "$@"; do case $l in
 plan) c="python3 tests/plan_view.py";; card) c="node tests/card.mjs $HPO_PLANDATA";; flow) c="python3 tests/config_flow_steps.py";;
*.py) c="python3 tests/$l";; ent) c="python3 tests/entities.py";; surf) c="python3 tests/features_surface.py";; vec) c="python3 tools/audit/archscore/vector.py .";; struct) c="python3 tests/structure.py";; browser) c="node tests/card_browser.mjs $HPO_PLANDATA";; esac
 s=$(date +%s); $c > $HOME/run/$n.$l.log 2>&1; echo "$n $l rc=$? $(( $(date +%s)-s ))s fails=$(grep -cE '^ *(FAIL|not ok|✗)' $HOME/run/$n.$l.log)" >> $HOME/run/arms.log
done
