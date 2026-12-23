#!/usr/bin/env python3
"""Real line (newline count) of each finding's quoted statement against the line the finding states. usage: h_lines.py ROOT bad.json"""
import json, re, sys
from pathlib import Path
root = Path(sys.argv[1]); out = []
def flat(t):
    s, m = [], []
    for n, l in enumerate(t.split("\n"), 1):
        x = re.sub(r"^\s*(#:?|//|/\*+|\*)\s?", "", l)
        for w in x.split(): s.append(w); m.append(n)
    return s, m
for r in json.load(open(sys.argv[2])):
    uid, line, q = r[0], int(r[1]), r[3]
    f = uid.split("#")[0].split(":")[0]
    s, m = flat((root / f).read_text())
    joined = " ".join(s); pos = [p.start() for p in re.finditer(re.escape(" ".join(q.split())), joined)]
    lines = [m[joined[:p].count(" ")] for p in pos]
    out.append((f, line, lines, q))
json.dump(out, sys.stdout)
