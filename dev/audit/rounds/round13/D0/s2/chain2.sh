#!/bin/bash
# D0.M6 after chain.sh: one re-plan masking on every gap cell, then the closed loops, one job per line, four at a time.
export PYTHONPATH=tests/hastub; P=$HOME/venv-ci/bin/python3; H=dev/audit/rounds/round13/D0/s2; R=$H/results
while [ ! -f $R/chain.done ]; do sleep 10; done
$P $H/analyse.py --top 0 --gap-cells $R/gap_cells.txt > /dev/null
C=winter_cold/two-zone/dhw
{
  grep -v '^coord/' $R/gap_cells.txt | sed "s|^|--mode mask --out $R/m6_mask.jsonl --cells |"
  for c in $(cat $R/loop_hop_cells.txt); do echo "--mode loop --arm hop --replan 8 --out $R/m6_loop.jsonl --cells $c"; done
  for c in winter_moderate/$C/wood/24h winter_narrow/$C/valve-storage/24h winter_extreme/$C/flow-setpoint-behind-valve/24h winter_narrow/$C/manual-valve-buffer/24h flat/$C/valve-storage/24h; do
    echo "--mode loop --arm hop --replan 8 --days 2 --out $R/m6_loop.jsonl --cells $c"
    echo "--mode loop --arm hop --replan 8 --plant-error 1.25 --out $R/m6_loop.jsonl --cells $c"
    echo "--mode loop --arm hop --replan 2 --out $R/m6_loop.jsonl --cells $c"
  done
} > $R/m6_jobs.txt
xargs -P 4 -L 1 nice -n 5 $P $H/mpc.py < $R/m6_jobs.txt > $R/m6_jobs.log 2>&1
echo done > $R/chain2.done
