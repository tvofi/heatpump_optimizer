cd $HOME/audit-r13-baseline; D=$HOME/rerun-D6-3
for k in 1 2; do
  python3 tools/audit/judge_batch.py --input $D/INPUT.json --shard $k/2 --label rerun-D6-3 --out-json $D/rows.shard$k.json --out-md $D/rows.shard$k.md
  echo "SHARD $k done"; bash $HOME/seat.sh save $D
done
touch $HOME/work/d6.done
