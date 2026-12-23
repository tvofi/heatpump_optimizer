#!/usr/bin/env python3
"""D13.M1: what each review round after a `merge` verdict re-read, and what the
shipped re-review counter says about the same rounds.

Metric: over consecutive verdict pairs whose earlier one is `merge` and whose heads
differ, the pairs whose branch patch is unchanged. Three readings, printed apart:
  shipped  flow_metrics.py:pr_patch called as `measure` calls it, tree = origin/main
           today: a merged head is main's ancestor, so its diff is empty;
  true     the same pr_patch with tree = first parent of the pull request's merge;
  carry    review_carry.py:classify(reviewed, new, that parent) == CARRY.
Key: the patch id pr_patch returns, never the verdict text.
Run from the export root (git objects of every verdict head in <repo>):
  python3 dev/audit/rounds/round12/D13/s1/rereview.py <repo> [--perturb]
--perturb runs the shipped reading with the tree swapped for the merge's first
parent, which is the honest repair: `shipped` must fall to `true`.
Null control: `empty` counts heads whose shipped patch id is the empty string.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; counts only. About 30 s on 4 cores.
"""
import json, os, re, sys, collections
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, "tools/audit/seat")
import flow_metrics as fm
import review_carry as rc

REPO = Path(sys.argv[1])
W = json.loads((HERE / "window.json").read_text())
MAIN = W["baseline"]
V = re.compile(r"^Fix review:\s*(merge|blocked)\s+([0-9a-f]{40})(?:\s+([a-z][a-z0-9-]*)\s*:)?")
pairs = []
for n, p in W["prs"].items():
    v = sorted(((l["at"], V.match(l["line"])) for l in p["lines"] if l["line"] and V.match(l["line"])), key=lambda x: x[0])
    for (_, a), (_, b) in zip(v, v[1:]):
        if a[1] == "merge" and a[2] != b[2]:
            pairs.append((n, a[2], b[2], b[1], b[3], p["merge_commit_sha"] + "^1"))


def one(x):
    n, a, b, word, cls, parent = x
    if not (fm.has(REPO, a) and fm.has(REPO, b)):
        return x, None
    tree = parent if "--perturb" in sys.argv else MAIN
    sa, sb = fm.pr_patch(REPO, tree, a), fm.pr_patch(REPO, tree, b)
    ta, tb = fm.pr_patch(REPO, parent, a), fm.pr_patch(REPO, parent, b)
    try:
        c = rc.classify(str(REPO), a, b, parent)
        c = c[0] if isinstance(c, tuple) else c
    except Exception as e:  # printed, never folded into an answer
        c = "ERR " + type(e).__name__
    return x, (sa == sb, sa == "", ta == tb, c)


with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex:
    out = list(ex.map(one, pairs))
ok = [(x, r) for x, r in out if r]
R = lambda k, v, u="count": print(f"RESULT {k}={v} {u}")
R("pairs_after_merge", len(pairs)); R("unresolved_objects", len(out) - len(ok))
R("shipped_unchanged", sum(r[0] for _, r in ok)); R("shipped_empty_patch", sum(r[1] for _, r in ok))
R("true_unchanged", sum(r[2] for _, r in ok))
print("  carry answers", dict(collections.Counter(str(r[3]) for _, r in ok)))
for w in ("merge", "blocked"):
    g = [(x, r) for x, r in ok if x[3] == w]
    R(f"next_{w}", len(g)); R(f"next_{w}_true_unchanged", sum(r[2] for _, r in g))
    R(f"next_{w}_carry", sum(r[3] == "CARRY" for _, r in g))
    print("  classes of unchanged", dict(collections.Counter(x[4] for x, r in g if r[2])))
    print("  classes of changed", dict(collections.Counter(x[4] for x, r in g if not r[2])))

# The shipped counter end to end: `measure` over the whole window, its verdict
# reader handed the comment verdicts, its roster half (not this step's) stubbed.
owner = {h: x[5] for x in pairs for h in x[1:3]}
real, memo = fm.pr_patch, {(MAIN if "--perturb" not in sys.argv else x[5], h): None for x in pairs for h in x[1:3]}
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex:
    memo = dict(zip(memo, ex.map(lambda k: real(REPO, *k), memo)))
fm.pr_patch = lambda repo, tree, h: memo[(owner[h] if "--perturb" in sys.argv else tree, h)]
verdicts = sorted((dict(pr=int(n), kind=m[1], head=m[2], t=fm.rs.when(l["at"])) for n, p in W["prs"].items()
                   for l in p["lines"] if l["line"] and (m := V.match(l["line"]))), key=lambda v: v["t"])
fm.rs.load = lambda repo, remote: (verdicts, None)
fm.roster_events = lambda *a: (0, 0)
fm.absorbs = lambda *a: 0
r = fm.measure(REPO, "origin", MAIN, "x:y", "R", "record/", fm.rs.when("2026-11-15T05:22:47Z"), fm.rs.when("2026-12-22T07:34:23Z"))
R("measure_merges", r["merges"]); R("measure_first_pass", f"{r['first_pass']}/{r['judged']}", "")
R("measure_rereview", r["rereview"]); R("measure_unresolved", r["unresolved"])
R("load1", round(os.getloadavg()[0], 2)); R("thread_factor", 1.0, "(counts only)")
