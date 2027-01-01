set -e
for k in 1 2 3; do
  python3 tools/audit/judge_batch.py --input $HOME/rerun-D5-8/INPUT.json --label rerun-D5-8 --shard $k/3 --out-json $HOME/work/d5_$k.json --out-md $HOME/work/d5_$k.md
  bash $HOME/seat.sh save $HOME/rerun-D5-8
done
echo ALLSHARDS
