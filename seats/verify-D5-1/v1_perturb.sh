#!/bin/bash
# V1: runs every finding's perturbation of the finder's harnesses, 4 at a time.
# Run: REPO=<git checkout> bash v1_perturb.sh <copy of the baseline tree> <log dir>. Expected: the named count falls to 0 (truth) or drops (concise, reader_paths) or rises (mech).
cd "$1" || exit 2; export L=$2 PYTHONPATH=tests/hastub D=dev/audit/rounds/round13/D5/s1
{ for i in $(seq -w 2 51); do echo "truth --perturb-finding $i"; done
  for f in README.md docs/configuration.md docs/how-it-works.md docs/dashboard-card.md; do echo "reader_paths --perturb $f"; done
  echo "mech --perturb"
  for f in custom_components/heatpump_optimizer/optimizer.py tests/env_drift.py tests/features_surface.py tests/arch_score_head.py tests/features_plan.py tools/plan/replan.py; do echo "concise --perturb $f"; done
} | xargs -P4 -I{} bash -c 'set -- {}; h=$1; shift; n=$(echo "$h $*" | tr " /" "__"); python3 $D/$h.py "$@" > $L/p_$n.txt 2>&1; echo "rc $?" >> $L/p_$n.txt'
echo ALLDONE
