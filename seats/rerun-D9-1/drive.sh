. $HOME/.boxcomms.env
for k in 1 2 3; do
  T=$HOME/d9tree-s1; [ $k = 3 ] && T=$HOME/d9tree-s2
  ( cd $T && python3 tools/audit/judge_batch.py --input $HOME/rerun-D9-1/IN-$k.json --label rerun-D9-1 --timeout 7200 --out-json $HOME/rerun-D9-1/rows$k.json --out-md $HOME/rerun-D9-1/rows$k.md )
  echo "SHARD-$k-DONE rc=$?"
  bash $HOME/seat.sh save $HOME/rerun-D9-1
done
echo DRIVE-DONE
