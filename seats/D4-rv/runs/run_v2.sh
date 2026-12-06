#!/bin/bash
export PW=/opt/node-tools/node_modules/playwright PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers
O=$HOME/rv-D4/seat/runs
until grep -q ALLDONE $O/v1.log; do sleep 20; done
for t in main base; do for p in none tip slot; do
  (cd $HOME/rv-$t && HPO_PLANDATA=$(cat $O/plan_$t.path) PYTHONPATH=tests/hastub node $HOME/rv-D4/seat/v2_geom.mjs PERTURB=$p > $O/v2_${t}_$p.out 2>&1; echo "DONE v2_${t}_$p rc=$?")
done; done
echo ALLDONE
