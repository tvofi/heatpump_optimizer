#!/usr/bin/env python3
"""Dump a seat's units with FULL text (the `units` command cuts text at 200 characters) and a true line.

Run:  python3 dev/audit/rounds/round13/D5/s10/dump.py --seat D5-s10 --repo <git repo> --ref <sha> --dim D5 --out OUT.jsonl
Drives tools/audit/text_ledger.py:units_of and seat_files. `line` is the tool's; `at` is the line where the
unit's own text starts in the file (the tool's JS line numbers are wrong, known open D5-s8-07).
"""
import argparse, json, re, sys
sys.path.insert(0, "tools/audit")
import text_ledger as T
ap = argparse.ArgumentParser()
for x in ("seat", "repo", "ref", "dim", "out"): ap.add_argument("--" + x, required=True)
a = ap.parse_args()
n = 0; drift = 0
with open(a.out, "w") as o:
    for p in T.seat_files(a.seat, a.repo, a.ref):
        src = open(p, encoding="utf-8").read(); pos = {}
        flat = []; lines = []
        for i, l in enumerate(src.split("\n"), 1):
            for w in l.split(): flat.append(w); lines.append(i)
        joined = " ".join(flat); starts = []; c = 0
        for w in flat: starts.append(c); c += len(w) + 1
        import bisect
        for u in T.units_of(p, src, a.dim):
            uid, line, kind, text = u[:4]
            t = " ".join(text.split()); at = line
            if t and kind != "file":
                j = joined.find(t, pos.get(t, 0))
                if j >= 0:
                    pos[t] = j + 1; at = lines[max(0, bisect.bisect_right(starts, j) - 1)]
            drift += at != line; n += 1
            o.write(json.dumps({"id": uid, "file": p, "line": line, "at": at, "kind": kind, "text": text}) + "\n")
print(f"RESULT units={n}"); print(f"RESULT line_differs={drift}")
