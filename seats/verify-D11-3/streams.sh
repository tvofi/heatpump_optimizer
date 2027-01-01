#!/bin/bash
# The seat's remaining runs as independent streams: bash streams.sh {a|b|c|d}. a and b run side by side; c and d are the finder's long sweeps.
V=$HOME/verify-D11-3; W=$HOME/work; D=dev/audit/rounds/round13/D11; export PYTHONPATH=tests/hastub W D
q(){ n=$1 t=$2; shift 2; s=$(date +%s); ( cd $HOME/audit-r13-D11-s$t && env "$@" ) >$W/q_$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s load1=$(cut -d' ' -f1 /proc/loadavg)"; }
case $1 in
a) q v2policy 6 JOBS=3 python3 $V/v2_policy.py
   q unionentry 6 QUICK=1 EXCLUDE=budget_gate-exit,figure_lint-exit,role_pack-exit bash $D/s6/union_controls.sh entry & q unionrule 6 QUICK=1 bash $D/s6/union_controls.sh rule & wait;;
b) q v2union 7 JOBS=3 python3 $V/v2_workflows.py union; q copydrift 7 python3 $D/s7/copy_drift.py --jobs 2; q v2push 7 JOBS=2 ONLY=push.sh python3 $V/v2_refusals.py
   q jobsempty 7 bash -c 'for j in arch-score.yml:arch-score hassfest.yml:hassfest tests.yml:browser tests.yml:briefs tests.yml:typing validate.yml:validate-hacs; do python3 $D/s7/jobs_empty.py --uses --out $W/je_${j#*:}.tsv --only $j --jobs 1 & [ $(jobs -r | wc -l) -lt 3 ] || wait -n; done; wait; cat $W/je_*.tsv';;
c) q prepr 7 python3 $D/s7/prepr_sections.py --out $W/prepr_sites.tsv --jobs 3;;
d) for t in tools/ci/ruleset_cutover.py tools/ci/prelude.py tools/pr/push.sh tools/pr/approve_held_runs.sh tools/pr/figure_block.py tools/ci/ha_typing_bump.py tools/pr/app_comment.sh tools/pr/app_approve.sh; do q "mut_$(basename $t)" 7 python3 $D/s7/mutate.py --out $W/mut.tsv --only $t --jobs 3; done; echo QUICKDONE; q mut_rest 7 python3 $D/s7/mutate.py --out $W/mut.tsv --jobs 3;;
esac
echo ALLDONE
