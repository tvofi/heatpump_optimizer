#!/usr/bin/env python3
"""Port of the finder's d13_govcost.py for a tree with #4517 fixed: the production
governance_cost.main over the same window and merges (window.json of d13_collect.py), every
other reading through the instrument's own `gh` reads, cached in $D13_CACHE/d11.
  cd <head tree> && D13_CACHE=<cache> python3 port_govcost.py [--drop=JOB]
--drop takes JOB out of GOV in memory: head_governance_share must fall."""
import json, os, pathlib, sys
CACHE = pathlib.Path(os.environ["D13_CACHE"])
os.environ["D11_WINDOW_START"], os.environ["D11_WINDOW_END"] = "2026-12-12T14:15:42Z", "2026-12-19T14:15:42Z"
os.environ["D11_CACHE"] = str(CACHE / "d11")
sys.path.insert(0, "tools/audit/round4/D11")
import governance_cost as G
rows = json.load(open(CACHE / "window.json"))
G.L.merged_prs = lambda since=None: {r["pr"]: {"number": r["pr"], "mergedAt": r["merged_at"], "headRefOid": r["head"],
    "baseRefName": "main", "mergeCommit": {"oid": r["merge"]}} for r in rows}
G.GOV -= {a.split("=")[1] for a in sys.argv[1:] if a.startswith("--drop=")}
G.main()
