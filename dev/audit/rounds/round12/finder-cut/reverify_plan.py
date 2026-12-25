#!/usr/bin/env python3
"""Round-12 intake re-verification list: each r12-intake finding issue -> its own harness -> the seat that re-runs it.

Usage: python3 -I reverify_plan.py INTAKE.json <prework branch list file> > REVERIFY.tsv

Ruling 2(a), tvofi 2026-12-19: every intake issue is re-verified by its own harness at the R12 baseline, then
closed with the number or planned as a fix. The re-verifier is the issue's own dimension: one seat per at most
BATCH issues of that dimension, named R12V-<dim>-<k>. A class roll-up carries no harness of its own: it closes
when its last member closes, and is listed once with its members. An issue with a prework/r12/<n> branch is
marked: its PREWORK.md already holds a before/after reading at a later sha, which the re-verifier reads as a lead
and never as the R12 reading.
"""
import csv, json, math, sys
from collections import defaultdict

BATCH = 30
intake = json.load(open(sys.argv[1]))
prework = {l.strip().rsplit("/", 1)[-1] for l in open(sys.argv[2]) if l.strip()}
by = defaultdict(list)
for r in intake["findings"]:
    by[r["dimension"]].append(r)
w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
w.writerow(["issue", "dimension", "severity", "finding_ids", "reverify_seat", "prework", "harness_source", "harness"])
order = lambda d: int(d[1:]) if d[1:].isdigit() else 99
seats = {}
for dim in sorted(by, key=order):
    rows = sorted(by[dim], key=lambda r: r["issue"])
    k = math.ceil(len(rows) / BATCH)
    per = math.ceil(len(rows) / k)
    for i, r in enumerate(rows):
        seat = f"R12V-{dim}-{i // per + 1}"
        seats[seat] = seats.get(seat, 0) + 1
        w.writerow([r["issue"], dim, r["severity"], ",".join(r["finding_ids"]), seat,
                    f"prework/r12/{r['issue']}" if str(r["issue"]) in prework else "",
                    " ".join(r["harness_source"]),
                    " ;; ".join(c.replace("\n", " ; ") for c in r["harness"])])
for ro in sorted(intake["rollups"], key=lambda r: r["issue"]):
    w.writerow([ro["issue"], "class-rollup", "", ro["class"], "closes with its members", "", "",
                "members: " + ",".join(f"#{m}" for m in ro["members"])])
print(" ".join(f"{s}={n}" for s, n in seats.items()), file=sys.stderr)
print(f"seats={len(seats)} findings={len(intake['findings'])} rollups={len(intake['rollups'])}", file=sys.stderr)
