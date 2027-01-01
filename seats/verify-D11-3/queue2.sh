#!/bin/bash
# Second queue, after queue.sh. Light and decisive runs first; the finder's long sweeps last.
V=$HOME/verify-D11-3; W=$HOME/work; D=dev/audit/rounds/round13/D11; export PYTHONPATH=tests/hastub
q(){ n=$1 t=$2; shift 2; s=$(date +%s); ( cd $HOME/audit-r13-D11-s$t && env "$@" ) >$W/q_$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s load1=$(cut -d' ' -f1 /proc/loadavg)"; }
until grep -q QUEUEDONE $W/queue.log; do sleep 3; done
q jobsempty 7 bash -c "rm -f $W/je.tsv; for j in arch-score.yml:arch-score hassfest.yml:hassfest tests.yml:browser tests.yml:briefs tests.yml:typing validate.yml:validate-hacs; do python3 $D/s7/jobs_empty.py --uses --out $W/je_\${j#*:}.tsv --only \$j --jobs 1 & [ \$(jobs -r | wc -l) -lt 3 ] || wait -n; done; wait; cat $W/je_*.tsv"
q v2push 7 ONLY=push.sh python3 $V/v2_refusals.py
q unionentry 6 QUICK=1 EXCLUDE=budget_gate-exit,figure_lint-exit,role_pack-exit bash $D/s6/union_controls.sh entry
q unionrule 6 QUICK=1 bash $D/s6/union_controls.sh rule
q prepr 7 python3 $D/s7/prepr_sections.py --out $W/prepr_sites.tsv --jobs 4
for t in tools/ci/ruleset_cutover.py tools/ci/prelude.py tools/pr/push.sh tools/pr/approve_held_runs.sh tools/pr/figure_block.py tools/ci/ha_typing_bump.py tools/pr/app_comment.sh tools/pr/app_approve.sh; do q "mut_$(basename $t)" 7 python3 $D/s7/mutate.py --out $W/mut.tsv --only $t --jobs 4; done
echo QUICKDONE
q mut_rest 7 python3 $D/s7/mutate.py --out $W/mut.tsv --jobs 4
echo QUEUEDONE2
