#!/usr/bin/env python3
"""Prints the tally and the survivors of results_*.jsonl written by site_mutants.py / data_mutants.py.
RUN python3 dev/audit/rounds/round13/D11/s6/summary.py [tool-substring]"""
import collections, glob, json, os, sys
d = os.path.dirname(os.path.abspath(__file__)); want = sys.argv[1] if len(sys.argv) > 1 else ""
seen = {}
for p in sorted(glob.glob(d + "/results_*.jsonl")):
    for l in open(p):
        r = json.loads(l); seen[(r.get("tool") or r["file"], str(r.get("key")))] = r
c = collections.defaultdict(collections.Counter)
for (t, _), r in seen.items():
    if want in t: c[t if "tool" in r else "data"][("NULL-" if r.get("kind") == "NULL" else "") + r["verdict"]] += 1
for t, n in sorted(c.items()): print(t, dict(n))
for (t, _), r in sorted(seen.items(), key=lambda x: (x[0][0], x[1].get("line", 0))):
    if want in t and (r["verdict"] in ("SURVIVED", "UNREAD") and r.get("kind") != "NULL" or r.get("kind") == "NULL" and r["verdict"] == "KILLED"):
        print(r["verdict"], t, r.get("line", ""), r.get("kind", ""), r.get("fn", ""), "|", " ".join(r.get("text", "").split())[:110])
