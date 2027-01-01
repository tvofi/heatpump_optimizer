#!/usr/bin/env python3
"""D11-s2-02: is an unverdicted merge a rebased copy of a verdicted head? Metric: share of the verdicted head's changed lines (+/- text, by file,
against its merge base with main) also present in the merged pull request's diff. Run: python3 rebased.py <workdir> <clone>"""
import json, subprocess, sys, collections
W, G = sys.argv[1:3]
def git(*a): return subprocess.run(["git", "-C", G, *a], capture_output=True, text=True, errors="replace")
def lines(a, b):
    c, f = collections.Counter(), ""
    for l in git("diff", "--no-renames", "-U0", a, b).stdout.splitlines():
        if l.startswith("+++ ") or l.startswith("--- "): f = l[6:] if l[4:6] in ("a/", "b/") else f
        elif l[:1] in "+-" and len(l.strip()) > 3: c[f, l] += 1
    return c
for n, heads in {4973: ["390da1ca9183a6c5db13dda9c4fc7b7735fc7f17"], 4971: ["8d5cf276192e1cd5f33f6e20123b0363ed91727f", "05f751bbf42a536aced67f2193b6bb03af4b8e53"]}.items():
    pr = json.load(open(f"{W}/prs/{n}.json"))["pr"]; M = pr["merge_commit_sha"]
    P = lines(M + "^1", M); print(f"#{n} merged changed lines={sum(P.values())}")
    for h in heads:
        e = git("fetch", "-q", "--no-tags", "origin", h).stderr
        b = git("merge-base", h, M + "^1").stdout.strip()
        if not b: print("   ", h[:10], "no base", e[:100]); continue
        V = lines(b, h); k = sum((V & P).values())
        print(f"    {h[:10]} verdicted lines={sum(V.values())} also in merge={k}; merged lines not in the verdicted head={sum((P - V).values())}")
