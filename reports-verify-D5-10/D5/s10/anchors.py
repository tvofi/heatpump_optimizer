#!/usr/bin/env python3
"""Re-test the code anchors of every unit rowed true: each anchor is a code line of the live tree that shows the statement.

Metric: units rowed true whose every recorded anchor is still a non-comment line of the file it names.
Run:    python3 dev/audit/rounds/round13/D5/s10/anchors.py [UNIT_ID]      (readings.tsv: unit id, anchors as JSON)
Hooks:  the files the anchors name. Perturbation: change an anchored line and its unit leaves the count.
"""
import json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__)); src = {}; n = ok = 0
for l in open(os.path.join(here, "readings.tsv"), encoding="utf-8"):
    uid, an = l.rstrip("\n").split("\t")
    if len(sys.argv) > 1 and uid != sys.argv[1]: continue
    n += 1; good = True
    for p, x in json.loads(an):
        if p not in src: src[p] = [q for q in open(p, encoding="utf-8").read().split("\n") if not re.match(r"\s*(#|//|\*|/\*)", q)]
        good &= any(x in q for q in src[p])
    ok += good
    if not good: print("  lost", uid)
print(f"RESULT true_units={n} units"); print(f"RESULT anchored_units={ok} units")
