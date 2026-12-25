"""guarded_table.py all.jsonl: every life of guarded.sh, house by house."""
import json
import os
import sys

WANT = int(os.environ["WANT"])
R = [json.loads(x) for x in open(sys.argv[1])]
for r in sorted(R, key=lambda r: (r["row"], r["due_in"], r["cycle"], r["side"])):
    print({k: v for k, v in r.items() if k != "store"})
bad = sum("error" in r for r in R)
print(f"{len(R)} lives of {WANT}, {bad} failed:", "COMPLETE" if len(R) == WANT and not bad else "NOT WHOLE")
