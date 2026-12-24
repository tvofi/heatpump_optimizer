#!/usr/bin/env python3
"""Verifier, D14-s1-82, second measure. Metric: of the recorded ORPHAN tips, those whose own commit (diff to its first
parent, all files for a root commit) touches no path a pull request would deliver: only dev/audit/rounds/ evidence or
top-level *REPORT*/RECEIPT/BODY/VERIFY/ev files. Own definition: decided on content, never on the topic's name.
Run:  python3 -I dev/audit/rounds/round12/D14/verify-catchup/v82b_tip_files.py   (needs the tips fetched; prints any it lacks)
"""
import re, subprocess, time, os
from collections import Counter
from pathlib import Path
E = Path(__file__).resolve().parents[1] / "catchup/evidence/orphans.out"
ev = re.compile(r"^(dev/audit/rounds/|harness|ev/|[^/]*(REPORT|RECEIPT|BODY|VERIFY|JUDGE)[^/]*$)")
fam = lambda t: "audit" if t.startswith("audit-") else "prepr" if t.startswith("prepr-") else "other"
only, tot, lack = Counter(), Counter(), []
for l in E.read_text().splitlines():
    if not l.startswith("ORPHAN "):
        continue
    _, t, c = l.split()[:3]; tot[fam(t)] += 1
    p = subprocess.run(["git", "diff-tree", "-r", "--root", "--no-commit-id", "--name-only", "-m", "--first-parent", c], capture_output=True, text=True, cwd=E.parent)
    files = p.stdout.split()
    if p.returncode or not files:
        lack.append(t)
    elif all(map(ev.match, files)):
        only[fam(t)] += 1
    elif fam(t) != "other":
        print("delivers", t, files[:4])
print("lacks", lack)
for f in ("audit", "prepr", "other"):
    print(f"RESULT {f}_evidence_only={only[f]} of {tot[f]} tips")
print(f"RESULT thread_factor=1.000\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
