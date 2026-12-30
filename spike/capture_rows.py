#!/usr/bin/env python3
"""capture_rows.py <repo> <out.json>: what origin holds today about who wrote and who reviewed each merge of the replay list.
Reads git only. Needs refs/tmp/{v,p}<pr> = verdict/<pr>, pull/<pr>/head."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
REPO, OUT = sys.argv[1:3]
PRS = [5013, 5022, 5024, 5026, 4994, 4967, 4962, 4958, 5017, 5019, 5016, 5021, 5023, 5027]
def g(*a, ok=False):
    p = subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True)
    if p.returncode and not ok: raise SystemExit(f"git {a}: {p.stderr}")
    return p.stdout.strip() if not p.returncode else None
def clean_merge(c):
    ps = g("show", "-s", "--format=%P", c).split()
    if len(ps) != 2: return False
    t = g("merge-tree", "--write-tree", *ps, ok=True)
    return bool(t) and t.split("\n")[0] == g("rev-parse", c + "^{tree}")
main = g("rev-parse", "origin/main"); merges = {}
for l in g("log", "--merges", "--first-parent", "-400", "--format=%H %P", main).split("\n"):
    m, p1, p2 = l.split()[:3]; merges[p2] = (m, p1)
def one(n):
    head = g("rev-parse", f"refs/tmp/p{n}"); m, p1 = merges[head]
    own = [c for c in g("rev-list", head, "^" + p1).split("\n") if c and not clean_merge(c)]
    rows = [dict(zip(("commit", "at", "author", "committer", "subject"), g("show", "-s", "--format=%H%x09%cI%x09%an%x09%cn%x09%s", c).split("\t"))) for c in own]
    trace = sorted({x.strip()[:160] for c in own for x in g("show", "-s", "--format=%B", c).split("\n") if re.search(r"session|conv=|seat=|Co-Authored|review by", x, re.I)})
    v = [dict(commit=c, at=g("show", "-s", "--format=%cI", c), author=g("show", "-s", "--format=%an", c), text=g("show", "-s", "--format=%B", c),
              files=(g("ls-tree", "-r", "--name-only", c) or "").split("\n")[:8]) for c in g("rev-list", "--max-count=4", f"refs/tmp/v{n}").split("\n")]
    return dict(pr=n, head=head, merge=m, base=p1, all_commits=len(g("rev-list", head, "^" + p1).split("\n")), own=rows, trace=trace, verdicts=v)
with ThreadPoolExecutor(6) as ex: d = list(ex.map(one, PRS))
json.dump(d, open(OUT, "w"), indent=1)
