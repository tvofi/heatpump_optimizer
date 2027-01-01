#!/usr/bin/env python3
"""The universes of D11.M2 (criteria) and D11.M3 (pull requests, policy files, rulings, friction keys, and the units staleness.py --list prints), one item a line.
Run: python3 dev/audit/rounds/round13/D11/s2/enumerate.py M2|M3      Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
M3's pull requests are window_prs.tsv, written from fetch_prs.py's answer for 2026-12-21T15:14:23Z..2026-12-31T19:15:35Z."""
import os, subprocess, sys

H = os.path.dirname(os.path.abspath(__file__))
if sys.argv[1] == "M2":
    for l in open(H + "/criteria.tsv"):
        print(" ".join(l.split("\t")[:2]))
else:
    for l in open(H + "/window_prs.tsv"):
        print("pr", l.split("\t")[0])
    sh = ("{ git ls-files | node tools/policy/policy_lint.mjs --corpus-filter; git ls-files dev/governance/decisions "
          "dev/programme/RULINGS.md dev/programme/HANDOVER.md; } | sort -u")
    for f in subprocess.run(["bash", "-c", sh], capture_output=True, text=True, check=True).stdout.split():
        print("policy", f)
    for n, l in enumerate(open("dev/programme/RULINGS.md"), 1):
        if l.startswith("## Superseded"):
            break
        if l.startswith("- "):
            print("ruling line", n)
    for k in ("ci-red", "class-open", "harness", "head-moved (rework)", "other (untaught) (family)"):
        print("friction", k)
    print(subprocess.run([sys.executable, H + "/staleness.py", "--repo", ".", "--list"], capture_output=True, text=True, check=True).stdout, end="")
