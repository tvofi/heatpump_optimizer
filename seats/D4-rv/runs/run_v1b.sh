#!/bin/bash
export PW=/opt/node-tools/node_modules/playwright PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers
O=$HOME/rv-D4/seat/runs; H=dev/audit/rounds/round11/D4/s1
cd $HOME/rv-base
HPO_PLANDATA=$(cat $O/plan_base.path) TMPDIR=$(mktemp -d) PYTHONPATH=tests/hastub THEMES=light MOTION=reduce node $H/m1_slots.mjs > $O/slots_base.out 2>&1; echo "DONE slots_base rc=$?"
HPO_PLANDATA=$(cat $O/plan_base.path) TMPDIR=$(mktemp -d) PYTHONPATH=tests/hastub THEMES=light MOTION=reduce PERTURB=1 node $H/m1_slots.mjs > $O/slots_base_perturb.out 2>&1; echo "DONE slots_base_perturb rc=$?"
echo ALLDONE
