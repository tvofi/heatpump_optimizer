#!/usr/bin/env python3
"""RELEASE_NOTES.md: is each cited pull request merged in the release it is listed under, and do stamp counts hold.

Metric: (release, #PR) bullets whose squash commit is not in prev-tag..tag, and headings whose merge count differs from git.
Hooks RELEASE_NOTES.md as tools/release/stamp.py writes it, against `git log --first-parent`.
Run: REPO=<full clone> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/release_merges.py [--rows]
Perturbation: --perturb shifts every release range by one tag; misplaced must go up.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1.
"""
import os, re, subprocess, sys
REPO = os.environ.get("REPO", ".")
git = lambda *a: subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True).stdout
lines = open("RELEASE_NOTES.md").read().splitlines()
heads = [(i, m[1]) for i, l in enumerate(lines) if (m := re.match(r"## (v\d+\.\d+\.\d+)", l))]
tags = set(git("tag").split())
shift = 1 if "--perturb" in sys.argv else 0
bullets = miss = counts = badcount = nolog = 0
for k, (i, v) in enumerate(heads):
    end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
    a, b = (heads[k + 1 + shift][1] if k + 1 + shift < len(heads) else None), (heads[k + shift][1] if k + shift < len(heads) else None)
    if not a or a not in tags or b not in tags:
        nolog += 1
        continue
    subj = git("log", "--first-parent", "--format=%s", f"{a}..{b}").splitlines()
    allsubj = git("log", "--format=%s%n%b", f"{a}..{b}")
    for j in range(i, end):
        l = lines[j]
        if m := re.match(r"\s*- #(\d+)\b", l):
            bullets += 1
            ok = f"#{m[1]}" in allsubj
            miss += not ok
            if "--rows" in sys.argv or not ok:
                t = next((s for s in subj if f"(#{m[1]})" in s or f"#{m[1]} " in s), "")
                print("ROW", v, j + 1, m[1], "merged" if ok else "ABSENT", t, sep="\t")
        if m := re.search(r"\b(\d+) (?:pull requests|merges|PRs)\b", l):
            counts += 1
            got = sum(1 for s in subj if re.search(r"\(#\d+\)|Merge pull request", s))
            if int(m[1]) != got:
                badcount += 1
                print("COUNT", v, j + 1, m[1], got, l.strip()[:160], sep="\t")
print(f"RESULT bullets={bullets} count\nRESULT misplaced={miss} count\nRESULT counts_stated={counts} count\nRESULT counts_wrong={badcount} count\nRESULT releases_without_tags={nolog} count")
