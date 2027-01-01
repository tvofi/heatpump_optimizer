#!/bin/bash
# V1: runs every finder harness, base and --perturb, three at a time, one thread each.
# Run: bash run_v1.sh (log per run in v1/, last line EXIT=<rc>)
cd $HOME/audit-r13-baseline || exit 2
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
O=$HOME/verify-D7-3/v1; A=dev/audit/rounds/round13/D7/s3; B=dev/audit/rounds/round13/D7/s3-twin
one(){ n=$1; shift; "$@" > $O/$n.log 2>&1; echo "EXIT=$? LOAD=$(cut -d' ' -f1 /proc/loadavg)" >> $O/$n.log; }
export -f one; export O
{
echo "card node $A/m8_card.mjs"; echo "card_p node $A/m8_card.mjs --perturb"
echo "ranges python3 $A/m8_ranges.py"
echo "rules python3 $A/m8_rules.py --no-plans"; echo "rules_p python3 $A/m8_rules.py --no-plans --perturb"
echo "defrost python3 $A/m5_defrost.py"; echo "defrost_p python3 $A/m5_defrost.py --perturb"
echo "params python3 $A/m6_params.py"; echo "params_p python3 $A/m6_params.py --perturb"
echo "orphans python3 $A/m6_orphans.py"; echo "orphans_p python3 $A/m6_orphans.py --perturb"
for h in m5_added_modules m6_dead_code m8_duplicated_shapes m9_special_cases; do echo "$h python3 $B/$h.py"; echo "${h}_p python3 $B/$h.py --perturb"; echo "${h}_list python3 $B/$h.py --list"; done
echo "dead_list python3 $A/m6_dead.py --list"
echo "ledger python3 $A/m9_ledger.py"
echo "slotb python3 $A/m5_slot_b.py features_inputs"; echo "slotb_p python3 $A/m5_slot_b.py features_actuation --perturb"
echo "sentinel python3 $A/m6_sentinel.py"; echo "sentinel_p python3 $A/m6_sentinel.py --perturb"
echo "worth python3 $A/m9_worth.py"; echo "worth_p python3 $A/m9_worth.py --perturb"
} | xargs -P3 -L1 bash -c 'one "$@"' _
echo ALLDONE
