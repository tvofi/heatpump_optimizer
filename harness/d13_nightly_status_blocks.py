#!/usr/bin/env python3
"""D13 r12pre slice 3 -- null control for D13-k3-5: every `tests / nightly-status`
run at the window's 116 PR heads, sorted by started_at; counts conclusion switches.
A diff-dependent check alternates freely; one that reads the last scheduled run shows
few contiguous blocks. COMMAND: D13_CACHE=<cache> python3 d13_nightly_status_blocks.py
[--perturb=shuffle] (shuffle: conclusions permuted with seed 0 -> switches rise)."""
import json, os, sys, random, pathlib
rows = json.load(open(pathlib.Path(os.environ.get("D13_CACHE", "cache")) / "window.json"))
rs = sorted((c["started_at"], c["conclusion"]) for r in rows for c in r["runs_head"]
            if c["name"] == "tests / nightly-status" and c["conclusion"] in ("success", "failure"))
seq = [c for _, c in rs]
if "--perturb=shuffle" in sys.argv:
    random.Random(0).shuffle(seq)
sw = sum(1 for a, b in zip(seq, seq[1:]) if a != b)
print(f"RESULT runs={len(seq)} failures={seq.count('failure')} switches={sw}")
blk = []
for (t, c) in zip([t for t, _ in rs], seq):
    if not blk or blk[-1][1] != c: blk.append([t, c, 1])
    else: blk[-1][2] += 1
for b in blk: print("  block", *b)
