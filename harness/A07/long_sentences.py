#!/usr/bin/env python3
"""A07 (D5, C5): sentences over 40 words in tests/features.py comment and docstring
units (lines 1-26775), units as tools/audit/text_ledger.py enumerates them.

Run from the repo root: python3 <this> --root .
Key: each unit's text with comment markers, noqa tags and rule lines (---, ===)
removed; a heading line (one starting with --- or ending in a dash run) ends a
sentence; sentences split after . ! ? before a capital, quote, backtick or (.
A sentence counts when it has more than 40 whitespace-separated words.
RESULT long_sentences=<count>  RESULT units_with_long=<count>  RESULT units=<count>
"""
import argparse, re, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
ap.add_argument("--last-line", type=int, default=26775)
ap.add_argument("--show", type=int, default=5)
a = ap.parse_args()
root = Path(a.root)
sys.path.insert(0, str(root / "tools/audit"))
import text_ledger as tl  # noqa: E402

units = [u for u in tl.units_of("tests/features.py", (root / "tests/features.py").read_text(), "D5")
         if 0 < u[1] <= a.last_line]
longs, hit_units = [], set()
for uid, line, kind, body in units:
    parts = []
    for l in body.split("\n"):
        l = re.sub(r"^\s*#:?\s?", "", l) if kind == "comment" else l.strip()
        l = re.sub(r"noqa:?\s*[A-Z0-9,]*", "", l).strip()
        if re.fullmatch(r"[-=#\s]*", l):
            parts.append("\n")
            continue
        if l.startswith("---") or re.search(r"-{4,}\s*$", l):
            parts.append("\n" + re.sub(r"-{3,}", "", l) + "\n")
            continue
        parts.append(l)
    for chunk in " ".join(parts).split("\n"):
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(`\"'])", " ".join(chunk.split())):
            n = len(s.split())
            if n > 40:
                longs.append((line, n, s))
                hit_units.add(uid)
for line, n, s in longs[: a.show]:
    print(f"  L{line} {n} words: {s[:90]}...")
print(f"RESULT units={len(units)}")
print(f"RESULT units_with_long={len(hit_units)}")
print(f"RESULT long_sentences={len(longs)}")
