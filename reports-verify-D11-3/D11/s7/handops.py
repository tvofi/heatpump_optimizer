#!/usr/bin/env python3
"""D11.M5 enumerator: operations the cells hand to a person or keep as repeated text, one per line.

  hand  <file>:<line>      a comment, message or document line telling a reader to do something by hand
  copy  <n>x <lines>L <first site> ...   a run of >= 6 identical non-blank, non-comment lines held in >= 2 workflow steps
command:  python3 dev/audit/rounds/round13/D11/s7/handops.py [--hand|--copy]
expected: REPORT.md, exact; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: any (pure parse)
"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mechanisms as M
HAND = re.compile(r"\bby hand\b|\bmanual(ly)?\b|\bre-?run (it|the|this) (yourself|by|after)\b|\ba (seat|person|human) (must|has to|runs|does|re-?runs|writes|adds|edits)\b|"
                  r"\bremember to\b|\b(must|should) be (updated|bumped|re-recorded|edited|copied|kept in step)\b|\bkeep (in step|in sync|these|the two)\b|\bre-record\b", re.I)
A = sys.argv[1:]
if "--copy" not in A:
    for p in sorted(p for g in (".github/**/*", ".github/*", "tools/pr/*", "tools/ci/*") for p in glob.glob(g, recursive=True)):
        if os.path.isfile(p) and p.endswith((".yml", ".md", ".sh", ".py", "CODEOWNERS")):
            for i, l in enumerate(open(p, encoding="utf-8"), 1):
                if HAND.search(l): print(f"hand\t{p}:{i}\t{l.strip()[:170]}")
if "--hand" not in A:
    W, seen = {}, {}
    for wf, job, b in M.jobs():
        for i, s in enumerate(b.get("steps") or []):
            L = [x.strip() for x in str(s.get("run") or "").splitlines()]
            L = [x for x in L if x and not x.startswith("#")]
            for k in range(len(L) - 5): W.setdefault("\n".join(L[k:k+6]), []).append((f"{wf}:{job}:{i}", k))
    groups = {}
    for w, at in W.items():
        sites = tuple(sorted({a for a, _ in at}))
        if len(sites) > 1: groups[sites] = groups.get(sites, 0) + 1
    for sites, n in sorted(groups.items(), key=lambda x: -len(x[0]) * x[1]):
        print(f"copy\t{len(sites)}x {n + 5}L\t{' '.join(sites[:4])}{' ...' if len(sites) > 4 else ''}")
