"""tally.py OUTDIR ROWS.json PART/OF: one verdict for every row of a box, and a line that sums to the rows it was given.

Where the two trees' variants overlap on the first day the DAY AFTER decides, for the head and against it alike: main's yardstick gives the
word, the head's is printed beside it, each with its own spread. The same holds where the first day calls a row dearer only through the price
of its end heat. A row equal on its first day has no day after unless the box ran with NEXT=all.
Reads compare.py's figures.jsonl and compare.txt. Exits 1, naming the rows, where a row of ROWS.json's part has no verdict or two.
"""
import collections
import json
import re
import sys

import numpy as np

out, rows_in, part = sys.argv[1:4]
k, of = map(int, part.split("/"))
given = [f"{r[0]} {r[1]}" for j, r in enumerate(json.load(open(rows_in))) if j % of == k]
text = open(out + "/compare.txt").read()
paid = collections.defaultdict(list)  # the day after, by either tree
for name, word, gap, spread in re.findall(r"^  (.*?): (WORSE|equal|better): ([+-][\d.]+) over the plan and the day after \(noise ([\d.]+)\)", text, re.M):
    paid[name].append((word, f"{gap} (spread {spread})"))
verdict, shown = collections.defaultdict(list), {}
for title in ("INCOMPLETE", "REFUSED: THE PLAN'S WALK IS NOT THE PUBLISHED ONE", "NOT PLAYED", "ONLY THE HEAD FAILS", "ONLY MAIN FAILS", "BOTH FAIL"):
    block = re.search(rf"^{title}: \d+\n((?:   .*\n)*)", text, re.M)
    for line in (block.group(1).splitlines() if block else ()):
        verdict[next((g for g in given if line.strip().startswith(g)), line.strip())].append("failed: " + title.lower())
for r in map(json.loads, open(out + "/figures.jsonl")):
    g = lambda s, key: [v[key] for v in r[s]]
    a, b, ha, hb = g("main", "number"), g("head", "number"), g("main_by_head", "number"), g("head_by_head", "number")
    tol = max(0.02, 0.001 * abs(float(np.median(g("main", "bill")))))
    lack = min(g("main", "water")) - max(g("head", "water"))
    warmer = float(np.median(g("head", "hot")) - np.median(g("main", "hot")))
    if any(min(g("head", x)) > max(g("main", x)) + 0.05 for x in ("water", "cold", "over")):
        v = "WORSE: hot water shorter, room colder or store over its limit"
    elif min(b) > max(a) + tol:
        short = lack > max(0.5, max(g("main", "water")) - min(g("main", "water")))
        after = [x[0] for x in paid.get(r["row"], [])]
        v = ("passes: main short of hot water, extra warmth under a tenth of the gain" if short and warmer <= 0.1 * lack else
             "WORSE: extra warmth over a tenth of the hot water gained" if short else
             "equal or better: the day after pays for the end heat" if len(after) == 2 and "WORSE" not in after else "WORSE: on the number")
    elif np.median(b) > np.median(a) + tol:
        after = paid.get(r["row"], [("not played", "")])[0][0]
        v = {"WORSE": "WORSE: the first day overlaps, the day after is dearer", "better": "better: the first day overlaps, the day after is cheaper",
             "equal": "equal: the first day overlaps, and so does the day after"}.get(after, "NO DAY AFTER: the first day overlaps")
        shown[r["row"]] = v
    elif max(b) < min(a) - tol:
        v = "better"
    else:
        v = "equal"
    if v in ("better", "equal") and min(hb) > max(ha) + tol:
        v += ", but worse on the head's own yardstick"
    verdict[r["row"]].append(v)
wrong = [f"{g}: {verdict.get(g, 'NO VERDICT')}" for g in given if len(verdict.get(g, ())) != 1] + [f"{g}: not a row of this part" for g in verdict if g not in given]
count = collections.Counter(v[0] for v in verdict.values())
print("EVERY ROW, ONE VERDICT:")
for v, n in count.most_common():
    names = [g for g in given if verdict.get(g, [""])[0] == v]
    print(f"  {n:4d}  {v}" + ("" if v in ("equal", "better") or v.startswith(("passes", "equal or")) else ": " + ", ".join(" ".join(x.split()[:3 if x.startswith(('table', 'matrix')) else 2]) for x in names)))
if shown:
    print("  DECIDED BY THE DAY AFTER (over both days, head less main; by main's yardstick | by the head's):")
for g, v in shown.items():
    print(f"    {g[:90]}: {v.split(':')[0]}: " + " | ".join(f"{w} {x}" for w, x in paid.get(g, [("not played", "")])))
print(f"  SUM {sum(count.values())} of {len(given)} rows given" + ("" if not wrong else "  -- DOES NOT ADD UP:"))
print(*("   " + w for w in wrong), sep="\n", end="\n" if wrong else "")
sys.exit(1 if wrong else 0)
