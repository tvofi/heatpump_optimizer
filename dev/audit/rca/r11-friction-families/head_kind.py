"""head_kind.py <repo> <per-pr.tsv>...: for each blocked verdict, what made the head it blocked:
main (a merge whose second parent is on origin/main), handoff (another merge), bot (`ci: ` subject or
bot author), own (any other commit), unread. Tallied per verdict word, with `merge` verdict heads as
the control population."""
import subprocess
import sys
from collections import Counter, defaultdict

repo = sys.argv[1]
RED = {"ci-red", "introduced-red", "tests-red", "test-red", "red-check", "red-head", "required-red",
       "ci-red-inherited", "code-red", "inherited-red", "self-test-red", "ci-unread"}


def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)


def kind(h):
    r = git("log", "-1", "--format=%an%x09%s%x09%P", h)
    if r.returncode:
        return "unread"
    an, s, ps = r.stdout.strip().split("\t")
    ps = ps.split()
    if len(ps) > 1:
        return "handoff" if git("merge-base", "--is-ancestor", ps[1], "origin/main").returncode else "main"
    if s.startswith("ci: ") or "bot" in an.lower():
        return "bot"
    return "own"


tab = defaultdict(Counter)
for f in sys.argv[2:]:
    for line in open(f):
        p = (line.rstrip("\n").split("\t") + [""] * 5)[:5]  # a stripped trailing empty column
        if len(p) < 5 or not p[3]:
            continue
        for at, w, h in (v.split("|") for v in p[3].split(" ; ")):
            group = "RED-family" if w in RED else ("merge(control)" if w == "merge" else w)
            if group in ("RED-family", "merge(control)", "class-open", "mutation-vacuous"):
                tab[group][kind(h)] += 1
for g, c in tab.items():
    n = sum(c.values())
    print(g, n, dict(c), {k: f"{v / n:.0%}" for k, v in c.items()})
