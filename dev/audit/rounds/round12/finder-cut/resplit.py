#!/usr/bin/env python3
"""Rebalance the D5/D6 ledger seats under ledger.max_units by moving whole globs between the
existing seats (no seat added, so audit-find.js BOXES and check-wave-script stay as they are).
Usage: python3 -I resplit.py <scopes.json in> <scopes.json out>
Every move keeps the glob's steps; check_scopes.py is the proof, run on the output at the baseline."""
import json, sys

PKG = "custom_components/heatpump_optimizer/"
M4 = ["M1", "M2", "M3", "M4"]
M3 = ["M1", "M2", "M3"]
# (dimension, from seat, glob, to seat, steps)
MOVES = [
    ("D5", "s5", "tools/pr/**", "s10", M4),
    ("D5", "s8", "tests/features_*", "s2", M4),
    ("D5", "s8", "tools/audit/{archscore,round4}/**", "s2", M4),
    ("D5", "s8", "tools/release/**", "s2", M4),
    ("D6", "s1", "RELEASE_NOTES.md", "s8", M3),
    ("D6", "s1", "docs/index.html", "s9", M3),
    ("D6", "s2", "dev/governance/{dimensions,dimensions/criteria,roles}/*.md", "s7", M3),
]
# D6-s3's package *.py glob splits in two by first letter, one half to s6 and one to s11
PY_SPLIT = ("D6", "s3", PKG + "*.py", [("s6", PKG + "{_,a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p}*.py"),
                                       ("s11", PKG + "{q,r,s,t,u,v,w,x,y,z}*.py")], M3)

# D11: round 11's D11-s3 held M4+M5 alone over the 229-row inventory and reached 66 (REPORT.json
# coverage), finishing about 2.5 h into a 13 h box window while s1 and s2 finished their steps in about 2 h.
# M4+M5 are spread over all three seats by tool family; no seat is added.
D11_M45 = {"s1": ["tools/audit/**"], "s2": ["tools/{pr,ci,plan,policy,release}/**"], "s3": "rest"}


def recut_d11(s):
    seats = s["D11"]["seats"]
    for blocks in seats.values():
        for b in list(blocks):
            if b["steps"] == ["M4", "M5"]:
                blocks.remove(b)
    for seat, files in D11_M45.items():
        seats[seat].append({"files": files, "steps": ["M4", "M5"]})


def take(seat, glob):
    for b in seat:
        if b["files"] != "rest" and glob in b["files"]:
            b["files"].remove(glob)
            if not b["files"]:
                seat.remove(b)
            return list(b["steps"])
    raise SystemExit(f"glob {glob} not in seat")


def give(seat, glob, steps):
    for b in seat:
        if b["files"] != "rest" and b["steps"] == steps and "axis" not in b:
            b["files"].append(glob)
            return
    seat.append({"files": [glob], "steps": steps})


s = json.load(open(sys.argv[1]))
for dim, frm, glob, to, steps in MOVES:
    got = take(s[dim]["seats"][frm], glob)
    assert got == steps, (dim, frm, glob, got)
    give(s[dim]["seats"][to], glob, steps)
dim, frm, glob, halves, steps = PY_SPLIT
assert take(s[dim]["seats"][frm], glob) == steps
for to, g in halves:
    give(s[dim]["seats"][to], g, steps)
recut_d11(s)
json.dump(s, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
