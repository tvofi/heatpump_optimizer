#!/usr/bin/env python3
"""churn.py EVIDENCE OUT.json: the 'number of changes alone' control. For each function, how many first-parent commits of main
touched it (lines before or after) up to each round's opening and the PIN, and how many in the 60 days before.
Only counts before the opening are kept, by commit, with no label: nothing says which change belongs to which defect row.
Run from a full clone. About a minute on four cores."""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
EV, OUT = sys.argv[1:3]
sys.path.insert(0, f"{EV}/scripts")
from touch import git, spans, owner, HUNK, PKG
OPEN = {"9": "fdcc9a08f8d0143693576de8bd2a27924c49f358", "10": "9cb735dfc6d8249f031b8b9439487faf71f91c33",
        "11": "13cbe48de4236b7979c754640cc5b1a099ef7475", "12": "8178ae9f363ace2c6a66a59ee2322d0c08012cb7",
        "pin": "d38f3c78617cb8970231010a68a910e42bffddb5"}

def one(c):
    hit, f, so, sn = set(), None, (), ()
    for l in git("diff", "-U0", "--no-renames", "--full-index", f"{c}^1", c, "--", PKG).stdout.split("\n"):
        if l.startswith("diff --git"):
            f, so, sn = l.split(" b/", 1)[1], (), ()
        elif l.startswith("index ") and f.endswith(".py"):
            a, b = l.split()[1].split("..")
            so, sn = (spans(a) if set(a) != {"0"} else ()), (spans(b) if set(b) != {"0"} else ())
        elif f and f.endswith((".py", ".js")) and (h := HUNK.match(l)):
            o, on, n, nn = int(h[1]), int(h[2] or 1), int(h[3]), int(h[4] or 1)
            rel = f[len(PKG):]
            hit.add(rel)
            if f.endswith(".py"):
                hit |= {f"{rel}::{owner(so, x)}" for x in range(o, o + on)}
                hit |= {f"{rel}::{owner(sn, x)}" for x in range(n, n + nn)}
    return c, sorted(hit)

if __name__ == "__main__":
    at = lambda c: int(git("log", "-1", "--format=%ct", c).stdout)
    cs = git("log", "--first-parent", "--reverse", "--format=%H %ct", OPEN["pin"], "--", PKG).stdout.split("\n")[1:-1]
    when = dict(c.split() for c in cs)
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        hits = dict(ex.map(one, when, chunksize=16))
    out = {}
    for r, o in OPEN.items():
        line = set(git("rev-list", "--first-parent", o).stdout.split())
        t0, tot = at(o), {}
        for c, fs in hits.items():
            if c in line:
                for f in fs:
                    v = tot.setdefault(f, [0, 0]); v[0] += 1; v[1] += t0 - int(when[c]) < 60 * 86400
        out[r] = tot
        print(r, len(tot), "names;", sum(c in line for c in hits), "commits")
    json.dump(out, open(OUT, "w"), sort_keys=True, separators=(",", ":"))
