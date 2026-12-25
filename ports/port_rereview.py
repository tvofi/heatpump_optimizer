#!/usr/bin/env python3
"""Port of the finder's rereview.py `measure` arm for a tree with D13-s1-01 fixed: the production
flow_metrics.measure over the same window and verdicts, pr_patch itself driven (memoised on its own
arguments, whatever base `measure` hands it). Run at either end:
  cd <tree> && python3 port_rereview.py <repo> [--tip]
--tip (head only) hands pr_patch the tree's tip again, the old base: rereview must leave the true count."""
import functools, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, "tools/audit/seat")
import flow_metrics as fm
REPO = Path(sys.argv[1]); W = json.loads((Path(__file__).parent / "window.json").read_text()); MAIN = W["baseline"]
V = re.compile(r"^Fix review:\s*(merge|blocked)\s+([0-9a-f]{40})(?:\s+([a-z][a-z0-9-]*)\s*:)?")
verdicts = sorted((dict(pr=int(n), kind=m[1], head=m[2], t=fm.rs.when(l["at"])) for n, p in W["prs"].items()
                   for l in p["lines"] if l["line"] and (m := V.match(l["line"]))), key=lambda v: v["t"])
real, asked = fm.pr_patch, []
@functools.lru_cache(None)
def patch(repo, base, head):
    return real(repo, MAIN if "--tip" in sys.argv else base, head)
fm.pr_patch = patch
fm.rs.load = lambda repo, remote: (verdicts, None)
fm.roster_events = lambda *a: (0, 0)
fm.absorbs = lambda *a: 0
r = fm.measure(REPO, "origin", MAIN, "x:y", "R", "record/", fm.rs.when("2026-11-15T05:22:47Z"), fm.rs.when("2026-12-22T07:34:23Z"))
for k in ("merges", "first_pass", "judged", "rereview", "unresolved"): print(f"RESULT measure_{k}={r[k]}")
