#!/bin/bash
# Judge D4 runs: finder harnesses at main and baseline (harness dir copied into baseline), with perturbations.
set -u
export PW=/opt/node-tools/node_modules/playwright PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers
O=$HOME/judge/d4; H=dev/audit/rounds/round11/D4/s1
[ -f $HOME/j-base/$H/m1_tooltip.mjs ] || { mkdir -p $HOME/j-base/$H; cp $HOME/j-main/$H/*.mjs $HOME/j-main/$H/*.py $HOME/j-base/$H/; echo COPIED > $O/base_copied; }
PD=$(mktemp -d); echo $PD > $O/plandir; for t in main base; do P=$PD/plan_$t.json; (cd $HOME/j-$t && HPO_PLANDATA=$P PYTHONPATH=tests/hastub python3 tests/plan_view.py >/dev/null 2>$O/plan_$t.err); done
run(){ local t=$1 name=$2; shift 2; (cd $HOME/j-$t && env HPO_PLANDATA=$(cat $O/plandir)/plan_$t.json TMPDIR=$(mktemp -d) PYTHONPATH=tests/hastub "$@" > $O/$name.out 2>&1; echo "DONE $name rc=$?"); }
run main tip_main node $H/m1_tooltip.mjs
run base tip_base node $H/m1_tooltip.mjs
run base tip_base_perturb env PERTURB=1 node $H/m1_tooltip.mjs
run main slots_main env THEMES=light MOTION=reduce node $H/m1_slots.mjs
run main slots_main_perturb env THEMES=light MOTION=reduce PERTURB=1 node $H/m1_slots.mjs
run base slots_base env THEMES=light MOTION=reduce node $H/m1_slots.mjs
echo D4DONE
