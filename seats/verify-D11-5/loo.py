#!/usr/bin/env python3
"""Leave-one-day-out of the finder's 17 and 16, and non-exempt merges after the last one. Run: python3 loo.py <workdir> (needs rec.log, unr.log)"""
import json, re, sys, collections, glob
W = sys.argv[1]; P = {int(f.split("/")[-1][:-5]): json.load(open(f))["pr"] for f in glob.glob(W + "/prs/*.json")}
for name, rx in (("rec", r"UNPROVEN #(\d+)"), ("unr", r"NO-VERDICT #(\d+)")):
    u = [int(x) for x in re.findall(rx, open(f"{W}/{name}.log").read())]; d = collections.Counter(P[n]["merged_at"][:10] for n in u)
    last = max(P[n]["merged_at"] for n in u)
    print(name, dict(sorted(d.items())), f"RESULT {name}_loo_min={len(u) - max(d.values())} count; last={last}; window merges after it={sum(p['merged_at'] > last for p in P.values())}")
