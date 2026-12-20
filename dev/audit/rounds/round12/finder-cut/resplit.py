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
json.dump(s, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
