#!/bin/sh
# D7-s3-71..81 from a copy of the tree without the ._* metadata files (harnesses unchanged)
cd "$HOME/work/d7/tree" || exit 1
python3 -c 'import json,os; H=os.environ["HOME"]; L=json.load(open(H+"/rerun-D7-3/INPUT.json")); json.dump(L[11:], open(H+"/work/d7/twin.json","w"))'
python3 tools/audit/judge_batch.py --input "$HOME/work/d7/twin.json" --label rerun-D7-3 --out-json "$HOME/work/d7/rows-twin.json" --out-md "$HOME/work/d7/rows-twin.md"
