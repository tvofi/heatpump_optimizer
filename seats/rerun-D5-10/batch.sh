for n in 1 2 3 4 5 6; do
  python3 tools/audit/judge_batch.py --input "$HOME/rerun-D5-10/INPUT.json" --label rerun-D5-10 --shard $n/6 --out-json "$HOME/rerun-D5-10/rows-$n.json" --out-md "$HOME/rerun-D5-10/rows-$n.md"
  bash "$HOME/seat.sh" save "$HOME/rerun-D5-10"
done
