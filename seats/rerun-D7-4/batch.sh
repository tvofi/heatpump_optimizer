for n in 1 2; do
  python3 tools/audit/judge_batch.py --input "$HOME/rerun-D7-4/INPUT.json" --label rerun-D7-4 --shard $n/2 --timeout 7200 --out-json "$HOME/rerun-D7-4/rows-$n.json" --out-md "$HOME/rerun-D7-4/rows-$n.md"
done
