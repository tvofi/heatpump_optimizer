#!/bin/bash
# V1 runs for RV-D4: finder harnesses at main and baseline, with perturbations.
set -u
export PW=/opt/node-tools/node_modules/playwright PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers
OUTD=$HOME/rv-D4/seat/runs
for t in main base; do
  T=$HOME/rv-$t; P=$(mktemp -d)/plan.json
  (cd $T && HPO_PLANDATA=$P PYTHONPATH=tests/hastub python3 tests/plan_view.py >/dev/null 2>$OUTD/plan_$t.err); echo $P > $OUTD/plan_$t.path
done
H=dev/audit/rounds/round11/D4/s1
# baseline lacks the harness? copy main's dir if missing
[ -f $HOME/rv-base/$H/m1_tooltip.mjs ] || { mkdir -p $HOME/rv-base/$H; cp $HOME/rv-main/$H/*.mjs $HOME/rv-main/$H/*.py $HOME/rv-base/$H/; echo COPIED > $OUTD/base_copied; }
run(){ local t=$1 name=$2; shift 2; (cd $HOME/rv-$t && env HPO_PLANDATA=$(cat $OUTD/plan_$t.path) TMPDIR=$(mktemp -d) PYTHONPATH=tests/hastub "$@" > $OUTD/$name.out 2>&1; echo "DONE $name rc=$?") ; }
run main tip_main node $H/m1_tooltip.mjs
run main tip_main_perturb env PERTURB=1 node $H/m1_tooltip.mjs
run base tip_base node $H/m1_tooltip.mjs
run base tip_base_perturb env PERTURB=1 node $H/m1_tooltip.mjs
run main slots_main env THEMES=light MOTION=reduce node $H/m1_slots.mjs
run main slots_main_perturb env THEMES=light MOTION=reduce PERTURB=1 node $H/m1_slots.mjs
echo ALLDONE
