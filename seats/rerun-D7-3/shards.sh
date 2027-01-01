#!/bin/sh
cd "$HOME/audit-r13-baseline" || exit 1
for i in 1 2 3; do
  python3 tools/audit/judge_batch.py --input "$HOME/work/d7/shard$i.json" --label rerun-D7-3 --out-json "$HOME/work/d7/rows$i.json" --out-md "$HOME/work/d7/rows$i.md"
  cp "$HOME/work/d7/rows$i.md" "$HOME/rerun-D7-3/rows$i.md"
  bash "$HOME/seat.sh" save "$HOME/rerun-D7-3"
done
echo SHARDS-DONE
