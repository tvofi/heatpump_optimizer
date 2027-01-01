#!/bin/sh
cd "$HOME/audit-r13-baseline" || exit 1
python3 tools/audit/judge_batch.py --input "$HOME/work/d6/all.json" --label rerun-D6-4 --out-json "$HOME/work/d6/rows.json" --out-md "$HOME/work/d6/rows.md"
echo BATCH-DONE
