#!/usr/bin/env python3
"""C1: governance_cost.py's docstring names 'every job in .github/workflows/governance.yml'
as a dash-delimited list; count the symmetric difference between that list and the jobs
the workflow file defines at ROOT. usage: gov_doc.py ROOT"""
import ast, re, sys
root = sys.argv[1]
src = open(f"{root}/tools/audit/round4/D11/governance_cost.py").read()
doc = " ".join(ast.get_docstring(ast.parse(src)).split())
m = re.search(r"every job in \.github/workflows/governance\.yml -- (.*?) --", doc)
listed = {x.strip() for x in m.group(1).split(",")} if m else set()
jobs, on = set(), False
for line in open(f"{root}/.github/workflows/governance.yml"):
    if re.match(r"^jobs:\s*$", line):
        on = True; continue
    if on and re.match(r"^\S", line):
        on = False
    k = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line) if on else None
    if k:
        jobs.add(k.group(1))
d = sorted(listed ^ jobs)
print(f"listed={sorted(listed)} defined={sorted(jobs)} mismatch={d}")
print(f"RESULT gov_doc_mismatch={len(d)}")
