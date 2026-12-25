"""kept.py OUT KEPT ROWS PART/OF: puts main's kept plans of this part's rows where main's solves would be, after its first plan of each row,
solved again here, gave the same figures (1e-4; another box's last digits differ). A row that is not kept, or does not come back, ends the run."""
import glob
import gzip
import json
import os
import sys

if sys.argv[1] == "list":  # the rows that are kept with all four plans
    n = {}
    for p in glob.glob(sys.argv[2] + "/plans*.jsonl.gz"):
        for d in map(json.loads, gzip.open(p, "rt")):
            n[(d["set"], d["row"])] = n.get((d["set"], d["row"]), 0) + 1
    print(json.dumps([list(k) for k, v in n.items() if v == 4]))
    sys.exit()
out, kept, rows = sys.argv[1:4]
part, of = map(int, sys.argv[4].split("/"))
want = {(r[0], r[1]) for r in json.load(open(rows))[part::of]}
have = {}
for p in glob.glob(kept + "/plans*.jsonl.gz"):
    for d in map(json.loads, gzip.open(p, "rt")):
        if (d["set"], d["row"]) in want:
            have.setdefault((d["set"], d["row"]), {})[d["variant"]] = d
have = {k: v for k, v in have.items() if len(v) == 4}
new = {}
for p in glob.glob(out + "/main.*.jsonl"):
    for d in map(json.loads, open(p)):
        new.setdefault((d["set"], d["row"]), {})[d["variant"]] = d
again = {k: v[0] for k, v in new.items()}


def far(a, b):
    if isinstance(a, list) and isinstance(b, list):
        return len(a) != len(b) or any(far(x, y) for x, y in zip(a, b))
    if isinstance(a, float) and isinstance(b, (int, float)):
        return abs(a - b) > max(1e-4, 1e-6 * abs(a))
    return a != b


full = sorted(k for k in want if k not in have)  # not kept: solved here, all four
short = [k for k in full if len(new.get(k, {})) != 4]
off = {" ".join(k): [f for f in d if f != "cpu" and far(d[f], have[k][0].get(f))] for k, d in again.items() if k in have and 0 in have[k]}
off = {k: v for k, v in off.items() if v}
print("MAIN'S KEPT SIDE: rows", len(want), "| kept with four plans", len(want) - len(full), "| not kept, solved here", len(full) - len(short), "| solved again", len(again), "| not the same", len(off))
for k, v in sorted(off.items())[:20]:
    print("  ", k[:80], v)
if short or off or set(again) != want:
    print("STOPPED: main's kept plans cannot stand for main here", short[:5])
    sys.exit(1)
for p in glob.glob(out + "/main.*.jsonl"):
    os.remove(p)
with open(out + "/main.0.jsonl", "w") as f:
    for k in sorted(want):
        for v in range(4):
            print(json.dumps((have.get(k) or new[k])[v]), file=f)
