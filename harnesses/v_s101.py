#!/usr/bin/env python3
"""Verifier harness, D13-s1-01. Population: consecutive `Fix review:` pairs on one merged PR (s1/window.json,
v10.0.0..baseline) whose earlier verdict is `merge`, heads differing. Own metric, no production code:
  shipped  tree(merge-base(h, main))..tree(h), main = the baseline tip
  true     the branch's own change relative to merge^1, by `git diff merge-base..h` hashed with line numbers dropped
Also run --asof: main as it stood at the LATER verdict's time, the number the counter would print if run live.
Usage: python3 v_s101.py <repo> <window.json>"""
import sys, json, re, subprocess, hashlib, collections
from concurrent.futures import ThreadPoolExecutor
repo, win = sys.argv[1:3]
W = json.load(open(win)); BASE = W["baseline"]
V = re.compile(r"^Fix review:\s*(merge|blocked)\s+([0-9a-f]{40})")
def git(*a):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, errors="replace")
    return r.stdout if r.returncode == 0 else None
fp = [l.split() for l in git("log", "--first-parent", "--format=%H %ct", BASE).splitlines()]
import datetime
def at(iso):
    t = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()
    return next(s for s, c in fp if int(c) <= t)
def sig(tree, h):
    mb = git("merge-base", tree, h)
    if mb is None: return None
    d = git("diff", "-U3", mb.strip(), h) or ""
    d = "\n".join(l for l in d.splitlines() if not l.startswith(("index ", "@@")))
    return hashlib.sha1(d.encode()).hexdigest() if d else "EMPTY"
pairs, same = [], 0
for n, p in W["prs"].items():
    v = sorted((l["at"], *V.match(l["line"]).groups()) for l in p["lines"] if l["line"] and V.match(l["line"]))
    for a, b in zip(v, v[1:]):
        if a[1] == "merge":
            if a[2] == b[2]: same += 1
            else: pairs.append((n, a[2], b[2], p["merge_commit_sha"], b[0]))
def one(x):
    n, a, b, m, t = x
    if not all(git("cat-file", "-t", h) for h in (a, b)): return None
    now = at(t)
    return [(sig(k, a) == sig(k, b)) for k in (BASE, m + "^1", now)] + [sig(BASE, a) == "EMPTY" and sig(BASE, b) == "EMPTY"]
with ThreadPoolExecutor(3) as ex: out = list(ex.map(one, pairs))
ok = [o for o in out if o]
print("pairs_diff_head", len(pairs), "same_head", same, "unresolved", len(out) - len(ok))
print("shipped_equal", sum(o[0] for o in ok), "both_empty", sum(o[3] for o in ok), "true_equal", sum(o[1] for o in ok), "asof_equal", sum(o[2] for o in ok))
print("TOTAL shipped", same + sum(o[0] for o in ok), "true", same + sum(o[1] for o in ok), "asof", same + sum(o[2] for o in ok))
