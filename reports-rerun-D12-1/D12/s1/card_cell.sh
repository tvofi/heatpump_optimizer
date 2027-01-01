#!/bin/bash
# D12.M1/M6 surface card: tests/card.mjs draws the card for every install topology of tests/plant_cells.py.
# Metric (one line): card_failures = checks of tests/card.mjs that fail. Counts only; tolerance 0.
# Run (repository root, python3 with the test requirements first on PATH):  bash dev/audit/rounds/round13/D12/s1/card_cell.sh [break]
# Hooks: custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js. Expected: 0 as shipped.
# Perturbation: `break` renames the layout two_tank_4way in a scratch COPY of the tree's card: card_failures must rise (or the script stops).
# Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud container, 4 vCPU.
T=$(mktemp -d); export HPO_PLANDATA=$T/plan.json PYTHONPATH=tests/hastub
R=.; if [ "$1" = break ]; then mkdir $T/tree; tar c --exclude=.git --exclude=dev . | tar x -C $T/tree; R=$T/tree; sed -i 's/two_tank_4way/two_tank_xway/g' $R/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js; fi
cd $R; python3 tests/plan_view.py > $T/pv.log 2>&1; node tests/card.mjs > $T/card.log 2>&1; rc=$?
echo "RESULT card_ok=$(grep -cE '^ *ok' $T/card.log) checks"; echo "RESULT card_failures=$(grep -cE '^ *FAIL' $T/card.log) checks"; echo "RESULT card_rc=$rc"
grep -E '^ *FAIL' $T/card.log | head -3 | cut -c1-200
