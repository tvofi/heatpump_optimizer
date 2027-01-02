#!/bin/bash
# finders.sh <tree> <outdir>: the nine finders' harnesses in parallel
T=$1; O=$2; mkdir -p $O; cd $T; export PYTHONPATH=tests/hastub
R=dev/audit/rounds/round13
n=0
for p in D1/s1/h1_mode_in_step D1/s1/h2_solve_in_setup D1/s1-twin/m4_post_solve_mode_and_unload D1/s1-twin/m4_room_history_race D1/s1-twin/m1_leaks_and_races D1/s2-twin/h_m2_races D1/s3-twin/m5_shutdown_pool D7/s2-twin/m4_implied_order D14/s2-twin/registry_leak_solve_gate; do
 ( timeout 170 python3 $R/$p.py > $O/$(basename $p).txt 2>&1; echo "rc=$?" >> $O/$(basename $p).txt ) &
 n=$((n+1)); [ $((n%4)) = 0 ] && wait
done; wait
grep -hE '^RESULT|^rc=' $O/*.txt /dev/null; for f in $O/*.txt; do echo "== $(basename $f)"; grep -E 'RESULT|rc=' $f | head -6; done
