D=$HOME/rerun-D5-1
cd $HOME/audit-r13-baseline
for i in 0 1 2 3 4 5; do
  python3 tools/audit/judge_batch.py --input $D/shard$i.json --label rerun-D5-1 --out-json $D/rows$i.json --out-md $D/rows$i.md > $HOME/work/shard$i.out 2>&1
  echo shard $i rc=$?
  bash $HOME/seat.sh save $D
done
echo ALL-DONE
