#!/bin/bash
# After race.py's four shards end: dhwmove.py on the 600 winter hot-water cells, then its 150 flat nulls.
P=$HOME/venv-ci/bin/python3; H=dev/audit/rounds/round13/D0/s2
while pgrep -f "race.py --set all" > /dev/null; do sleep 5; done
for i in 0 1 2 3; do (
  nice -n 5 $P $H/dhwmove.py --shard $i/4 --out $H/results/dhw_$i.jsonl > $H/results/dhw_$i.log 2>&1
  nice -n 5 $P $H/dhwmove.py --price flat --shard $i/4 --out $H/results/dhwflat_$i.jsonl > $H/results/dhwflat_$i.log 2>&1 ) & done; wait
echo done > $H/results/chain.done
