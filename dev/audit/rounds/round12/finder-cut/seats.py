#!/usr/bin/env python3
"""Round-12 seat table: CUT.json (cut.py) x round 11's placement (SEATS.tsv).

Usage: python3 -I seats.py <CUT.json> <round-11 SEATS.tsv> > SEATS-r12.tsv

A seat cut.py leaves with no in-scope cell is not fired and is not listed. Every other seat keeps
round 11's box, placement, model and window (owner rulings: generous windows; Fable only for the most
complex architectural seats, which round 11 applied to D7-s1 and D7-s3). D1's control arm repeats
D1-s1..s3 at full scope on their round-11 rows. Round 11's overlap twin (D1-s2-twin) is not repeated.
"""
import csv, json, sys

cut = json.load(open(sys.argv[1]))
rows = {r["seat"]: r for r in csv.DictReader(open(sys.argv[2]), delimiter="\t")}
cols = ["dimension", "seat", "arm", "mode", "in_scope_files", "cells", "units", "box", "box_load", "placement",
        "model", "window_min", "r11_est_h"]
w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
w.writerow(cols)
n = 0
for dim, e in cut["dimensions"].items():
    arms = [("delta" if e["mode"] != "whole" else "whole", e["seats"])]
    if "control" in e:
        arms.append(("control", {k[:-1]: None for k in e["control"]["seats"]}))
    for arm, seats in arms:
        for s, v in seats.items():
            sid = f"{dim}-{s}"
            r = rows.get(sid) or rows.get(f"{dim}-s*") or {}
            files = "all" if v is None else len(v["files"])
            cells = "all" if v is None else v["cells"]
            units = "" if v is None else v.get("units", "")
            w.writerow([dim, sid + ("c" if arm == "control" else ""), arm, e["mode"] if arm != "control" else "whole",
                        files, cells, units, r.get("box", ""), r.get("box_load", ""), r.get("placement", ""),
                        r.get("model", ""), r.get("window_min", ""), r.get("est_h", "")])
            n += 1
print(f"seats={n}", file=sys.stderr)
