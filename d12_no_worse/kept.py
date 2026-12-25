"""kept.py OUT KEPT ROWS PART/OF REDO.json: puts main's kept plans of this part's rows where main's solves would be, after its first plan of each row,
solved again here, gave the same figures (1e-4; another box's last digits differ). A plan that does not come back ends the run. A row whose plan is the
same but whose heat was kept from another walk (the older walk search), or that is not kept, is listed in REDO.json and solved in full.
kept.py list KEPT: the rows kept with all four plans. The directory's main.sha names the commit; run.sh refuses another.
"""
import glob
import gzip
import json
import os
import sys


def plans(kept):
    have = {}
    for p in glob.glob(kept + "/plans*.jsonl.gz"):
        for d in map(json.loads, gzip.open(p, "rt")):
            have.setdefault((d["set"], d["row"]), {})[d["variant"]] = d
    return {k: v for k, v in have.items() if set(v) == {0, 1, 2, 3}}


if sys.argv[1] == "list":
    print(json.dumps([list(k) for k in plans(sys.argv[2])]))
    sys.exit()
out, kept, rows = sys.argv[1:4]
part, of = map(int, sys.argv[4].split("/"))
want = {(r[0], r[1]): r for r in json.load(open(rows))[part::of]}
have = {k: v for k, v in plans(kept).items() if k in want}
new = {}
for p in glob.glob(out + "/main.*.jsonl"):
    for d in map(json.loads, open(p)):
        new.setdefault((d["set"], d["row"]), {})[d["variant"]] = d


def far(a, b):
    if isinstance(a, list) and isinstance(b, list):
        return len(a) != len(b) or any(far(x, y) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) > max(1e-4, 1e-6 * abs(a))
    return a != b


off = {k: [f for f in v if f in new.get(k, {}).get(0, {}) and f != "cpu" and far(new[k][0][f], v[f])] for k, v in ((k, x[0]) for k, x in have.items())}
heat = sorted(k for k, f in off.items() if f == ["heat"])
off = {k: f for k, f in off.items() if f and f != ["heat"]}
lost = [k for k in want if k not in new] + [k for k in want if k not in have and len(new.get(k, {})) != 4]
print("MAIN'S KEPT SIDE: rows", len(want), "| kept with four plans", len(have), "| first plan solved again and not the same", len(off), "| heat kept from another walk, solved in full", len(heat), "| not kept, solved in full", len(want) - len(have))
for k, f in sorted(off.items())[:20]:
    print("  ", " ".join(k)[:80], f)
if off or lost:
    print("STOPPED: main's kept plans cannot stand for main here", lost[:5])
    sys.exit(1)
json.dump([want[k] for k in heat], open(sys.argv[5], "w"))
for p in glob.glob(out + "/main.*.jsonl"):
    os.remove(p)
with open(out + "/main.kept.jsonl", "w") as f:
    for k in want:
        if k not in heat:
            for d in (have.get(k) or new[k]).values():
                d.setdefault("floor", new[k][0]["floor"])  # plans kept before the minimum per step was written: the row's own, from the solve here
                print(json.dumps(d), file=f)
