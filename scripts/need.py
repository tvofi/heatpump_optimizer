#!/usr/bin/env python3
"""need.py RAW OUT.txt: the trees to measure, `<package tree> <commit>`, by date: every tree before a fix, every tree before or
after a production merge of rounds 10 to 12 on main's first-parent line, the rounds' openings and the PIN."""
import json, subprocess, sys
RAW, OUT = sys.argv[1:3]
PIN = "d38f3c78617cb8970231010a68a910e42bffddb5"
git = lambda *a, i=None: subprocess.run(["git", *a], input=i, capture_output=True, text=True).stdout.split("\n")[:-1]
line = set(git("rev-list", "--first-parent", f"v7.0.0..{PIN}"))
need = {PIN: 1} | {c: 1 for v in ("v7.0.0", "v10.0.0", "v11.0.0") for c in git("rev-parse", f"{v}^{{commit}}")}
for l in open(f"{RAW}/touch.jsonl"):
    t = json.loads(l)
    if t["merge"] in line and (t.get("touched") or t.get("new")):
        need |= {t["base"]: 1, t["merge"]: 1}
for l in open(f"{RAW}/table.jsonl"):
    need[json.loads(l)["before"]] = 1
trees = git("cat-file", "--batch-check=%(objectname)", i="".join(f"{c}:custom_components/heatpump_optimizer\n" for c in need))
date = {c: int(git("log", "-1", "--format=%ct", c)[0]) for c in need}
first = {}
for c, t in sorted(zip(need, trees), key=lambda p: date[p[0]]):
    first.setdefault(t, c)
open(OUT, "w").write("".join(f"{t} {c}\n" for t, c in first.items()))
print(len(first), "trees for", len(need), "commits")
