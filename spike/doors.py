#!/usr/bin/env python3
"""doors.py <rows.json> <out.json>: the `gate` check runs at each merged head, and which had ended green before the merge. One API call per head."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = "repos/tvofi/heatpump_optimizer"
def gh(p): return json.loads(subprocess.run(["gh", "api", p], capture_output=True, text=True, check=True).stdout)
def one(d):
    pr = gh(f"{R}/pulls/{d['pr']}")
    c = gh(f"{R}/commits/{d['head']}/check-runs?check_name=gate&filter=all&per_page=100")["check_runs"]
    runs = sorted((x["completed_at"] or "", x["status"], x["conclusion"] or "") for x in c)
    return dict(pr=d["pr"], head=d["head"], merged_at=pr["merged_at"], gate=runs,
                green_before=[r[0] for r in runs if r[2] == "success" and r[0] <= pr["merged_at"]])
with ThreadPoolExecutor(4) as ex: out = list(ex.map(one, json.load(open(sys.argv[1]))))
json.dump(out, open(sys.argv[2], "w"), indent=1)
for o in out: print("#%d merged %s, gate green before: %s; all: %s" % (o["pr"], o["merged_at"], o["green_before"] or "no", " ".join(f"{r[2] or r[1]}@{r[0][5:16]}" for r in o["gate"])))
