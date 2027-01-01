cd $HOME/audit-r13-baseline; D=$HOME/rerun-D5-4
for k in 1 2 3 4 5 6; do
  python3 tools/audit/judge_batch.py --input $HOME/work/in_c1.json --shard $k/6 --label rerun-D5-4 --out-json $D/rows.c1.shard$k.json --out-md $D/rows.c1.shard$k.md
  echo "SHARD $k done"; bash $HOME/seat.sh save $D
done
touch $HOME/work/d52.done
