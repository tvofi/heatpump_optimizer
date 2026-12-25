#!/usr/bin/env python3
"""provenance.py <repo> <new sha> <census.tsv> <out dir>: blame each census row's line; write census+commit and each commit's message once."""
import collections, pathlib, re, subprocess, sys
repo, sha, tsv, out = sys.argv[1:]; out = pathlib.Path(out)
g = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout
rows = [l.split("\t") for l in pathlib.Path(tsv).read_text().splitlines()[1:]]
blame = {}
for m in {r[1] for r in rows}:
    blame[m] = [l.split(" ", 1)[0].lstrip("^") for l in g("blame", "-s", "--abbrev=11", sha, "--", f"custom_components/heatpump_optimizer/{m}.py").splitlines()]
with open(out / "census_commits.tsv", "w") as f:
    use = collections.defaultdict(list)
    for r in rows:
        c = blame[r[1]][int(r[2]) - 1]; use[c].append(r); print(*r, c, sep="\t", file=f)
with open(out / "commits.txt", "w") as f:
    for c, rs in sorted(use.items(), key=lambda x: -len(x[1])):
        print(f"##### {c} rows={len(rs)}\n{g('log', '-1', '--format=%s%n%b', c)[:5000]}", file=f)
print(len(use), "commits")
