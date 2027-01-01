#!/bin/bash
# V1 of D11-s6-01/-02: drive.py split by tool into independent shards, four at a time; then every shard with NEUTER=0. Run: bash v1_drive.sh
export PYTHONPATH=tests/hastub; export O=$HOME/work/drive; mkdir -p $O; cd $HOME/audit-r13-D11-s6
go(){ s=$(date +%s); NEUTER=$1 python3 dev/audit/rounds/round13/D11/s6/drive.py $2 >$O/$2.$1.log 2>&1; echo "$2 NEUTER=$1 rc=$? $(( $(date +%s)-s ))s load1=$(cut -d' ' -f1 /proc/loadavg)"; }
export -f go
for c in policy- brief_lint agreement replan fragments field_coverage rules_sync figure_lint budget_gate role_pack friction; do echo "1 $c"; done | xargs -P4 -L1 bash -c 'go "$0" "$1"'
for c in policy- brief_lint agreement replan fragments field_coverage rules_sync figure_lint budget_gate role_pack friction; do echo "0 $c"; done | xargs -P4 -L1 bash -c 'go "$0" "$1"'
echo ALLDONE
