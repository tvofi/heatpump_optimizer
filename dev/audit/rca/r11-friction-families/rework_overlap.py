"""rework_overlap.py <repo> <rework.txt> <per-pr.tsv>...: for each rework pair whose move is `main`
only, the files the branch side and main's side of each main merge in the delta touched since their
merge base, and whether the two sets intersect (orchestrator.md section 11's file-disjointness
question). Cross-tabbed against the re-verification's verdict word."""
import subprocess
import sys
from collections import Counter

repo, rework = sys.argv[1], sys.argv[2]


def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout


want = set()
for line in open(rework):
    p = line.rstrip("\n").split("\t")
    if len(p) == 5 and p[4] == "main":
        want.add((p[0].lstrip("#"), p[1]))
tab = Counter()
for f in sys.argv[3:]:
    for line in open(f):
        p = (line.rstrip("\n").split("\t") + [""] * 5)[:5]  # a stripped trailing empty column
        if len(p) < 5 or not p[3]:
            continue
        seq = [v.split("|") for v in p[3].split(" ; ")]
        for i in range(1, len(seq)):
            if (p[0], seq[i][0][:16]) not in want or seq[i - 1][1] != "merge":
                continue
            a, b = seq[i - 1][2], seq[i][2]
            overlap = False
            for row in git("log", "--first-parent", "--format=%P", f"{a}..{b}").split("\n"):
                ps = row.split()
                if len(ps) < 2:
                    continue
                mb = git("merge-base", ps[0], ps[1]).strip()
                mine = set(git("diff", "--name-only", mb, ps[0]).split())
                theirs = set(git("diff", "--name-only", mb, ps[1]).split())
                if mine & theirs:
                    overlap = True
            word = "merge" if seq[i][1] == "merge" else "blocked"
            tab[("overlap" if overlap else "disjoint", word)] += 1
            print(f"#{p[0]}\t{seq[i][0][:16]}\t{'overlap' if overlap else 'disjoint'}\t{seq[i][1]}")
for k, n in sorted(tab.items()):
    print("TAB", k[0], k[1], n)
