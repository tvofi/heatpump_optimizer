#!/usr/bin/env python3
"""Each pull-request bullet of RELEASE_NOTES.md beside what its merge changed.

Metric: bullets whose named pull request has no merge in the version's own tag range, and, per bullet, the files and title of that merge.
Key: git's merge commits and trees between two release tags, never the notes.
Run: python3 dev/audit/rounds/round13/D6/s1/release_bullets.py REPO PRS.tsv OUT.tsv   (PRS: unit index, line, version, PR, sentence)
A perturbation: a PR number raised by 100000 in PRS gives one more unmatched bullet.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import re, subprocess, sys
repo, prs, out = sys.argv[1:4]
BASE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"


def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout


tags = [t for t in git("tag", "--sort=v:refname", "--merged", BASE).split() if re.fullmatch(r"v\d+\.\d+\.\d+", t)]
merge, where = {}, {}
for prev, tag in zip([None, *tags], tags):
    rng = tag if prev is None else f"{prev}..{tag}"
    for line in git("log", "--first-parent", "--format=%H%x09%P%x09%s%x09%b%x1e", rng).split("\x1e"):
        p = line.strip("\n").split("\t", 3)
        if len(p) < 3:
            continue
        m = re.search(r"#(\d+)\)?\s*$", p[2]) or re.match(r"Merge pull request #(\d+)", p[2])
        if m:
            title = (p[3].strip().splitlines() or [""])[0] if p[2].startswith("Merge pull") and len(p) > 3 else p[2]
            merge[m.group(1)], where[m.group(1)] = (p[0], title), tag
bad = n = 0
with open(out, "w") as f:
    for row in open(prs):
        idx, line, ver, pr, text = row.rstrip("\n").split("\t", 4)
        n += 1
        if pr not in merge:
            bad += 1
            f.write(f"{idx}\t{line}\t{ver}\t{pr}\tNOMERGE\t\t\n")
            continue
        sha, title = merge[pr]
        files = git("diff", "--name-only", f"{sha}^1", sha).split("\n")
        prod = [x.replace("custom_components/heatpump_optimizer/", "") for x in files if x.startswith("custom_components/")]
        other = [x for x in files if x and not x.startswith("custom_components/")]
        f.write(f"{idx}\t{line}\t{ver}\t{pr}\t{where[pr]}\t{title}\t{len(prod)}:{','.join(prod)[:160]} | {len(other)}:{','.join(other)[:110]}\n")
print(f"RESULT bullets={n} unmatched={bad} versions={len(tags)}")
