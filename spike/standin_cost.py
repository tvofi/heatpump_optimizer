#!/usr/bin/env python3
"""standin_cost.py <doors.json> [--capture]: what waiting for GitHub's own gate would have cost the 14 merges of the replay list.
--capture adds the first run's creation time per head (one API call each). 97 and 308 minutes: median and 90th percentile of run creation to green gate, 21 green heads (wait.out)."""
import datetime as dt, json, statistics as st, subprocess, sys
p = sys.argv[1]; D = json.load(open(p))
if "--capture" in sys.argv:
    for d in D:
        r = json.loads(subprocess.run(["gh", "api", f"repos/tvofi/heatpump_optimizer/actions/runs?head_sha={d['head']}&per_page=100"], capture_output=True, text=True, check=True).stdout)["workflow_runs"]
        d["first_run"] = min(x["created_at"] for x in r if x["path"].endswith("/ci.yml"))
    json.dump(D, open(p, "w"), indent=1)
T = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
D.sort(key=lambda d: d["merged_at"]); tot = {}
print("pr     first run    merged       waited  more at 97  more at 308 (minutes)")
for d in D:
    w = (T(d["merged_at"]) - T(d["first_run"])).total_seconds() / 60; a, b = max(0, 97 - w), max(0, 308 - w)
    tot.setdefault(d["merged_at"][8:10], []).append((w, a, b))
    print(f"#{d['pr']}  {d['first_run'][5:16]}  {d['merged_at'][5:16]}  {w:6.0f}  {a:10.0f}  {b:11.0f}")
for day, v in tot.items():
    print(f"{day} December: {len(v)} merges, waited {st.median(x[0] for x in v):.0f} by median; more per merge {st.median(x[1] for x in v):.0f} (median head), {st.median(x[2] for x in v):.0f} (slow head); one after another {sum(x[1] for x in v)/60:.0f} h and {sum(x[2] for x in v)/60:.0f} h")
