#!/usr/bin/env python3
"""A10 C5: comment units of tests/features.py from line 80391 to the end (the
D5 units text_ledger.py enumerates) holding a sentence over 40 words, split by
text_ledger's own sentence splitter. Null control: tests/features.py's units
before line 80391 are not this seat's; the null arm is the same count with the
limit at 400 words, and comment markers and noqa tags are dropped before splitting (no sentence that long), which must read 0."""
import argparse, sys
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); ap.add_argument("--from-line", type=int, default=80391)
a = ap.parse_args()
root = Path(a.root)
sys.path.insert(0, str(root / "tools/audit"))
import re
import text_ledger as tl

def prose(t):
    t = re.sub(r"#\s*noqa:?[^#]*", " ", t)
    t = re.sub(r"(^|\s)#+:?(?=\s|$)", " ", t)
    return t
units = [u for u in tl.units_of("tests/features.py", (root / "tests/features.py").read_text(), "D5") if u[1] >= a.from_line]
def over(limit):
    hit = []
    for uid, line, kind, t in units:
        L = [len(s.split()) for s in tl.sentences(prose(t))]
        if L and max(L) > limit:
            hit.append((line, max(L)))
    return hit
h = over(40)
for line, n in h[:200]:
    print(f"  L{line}: longest sentence {n} words")
print(f"RESULT units={len(units)}")
print(f"RESULT units_with_sentence_over_40_words={len(h)}")
print(f"RESULT null_over_400_words={len(over(400))}")
