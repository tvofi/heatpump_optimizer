#!/usr/bin/env python3
"""D5 C5 harness (A09): comment units of tests/features.py lines 52604-80390 holding a sentence over 40 words.

Run from the repo root:  python3 <this> --root . [--lo 52604 --hi 80390]
Units are text_ledger.py's D5 units (comment blocks and docstrings) whose first line is in [lo, hi].
A ruled header line (ending in --- or ===) is its own sentence. A sentence is split on . ! ? ; followed by whitespace and a capital/backtick/digit/quote, and on ':'
followed by a capital; '#' markers and noqa tags are stripped. Count key: the unit's own text.
Prints RESULT long_units=<n>, RESULT units=<n>, RESULT max_words=<n>.
"""
import argparse, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default=".")
ap.add_argument("--lo", type=int, default=52604); ap.add_argument("--hi", type=int, default=80390)
a = ap.parse_args()
sys.path.insert(0, os.path.join(a.root, "tools", "audit"))
import text_ledger as tl
text = open(os.path.join(a.root, "tests", "features.py")).read()
units = [u for u in tl.units_of("tests/features.py", text, "D5") if a.lo <= u[1] <= a.hi]
long_n, mx = 0, 0
for uid, line, kind, t in units:
    if kind == "comment":
        t = re.sub(r"^\s*#:?\s?", "", t, flags=re.M)
    t = re.sub(r"noqa:?\s*[A-Z]+\d*", "", t)
    # a ruled header line ("-- x ----", "=====") is its own sentence, never joined to the next
    t = re.sub(r"^(.*(?:-{3,}|={3,})\s*)$", lambda m: m.group(1) + " \x00", t, flags=re.M)
    t = " ".join(t.split())
    sents = [x for chunk in t.split("\x00")
             for x in re.split(r"(?<=[.!?;])\s+(?=[A-Z(`\"'\d-])|(?<=:)\s+(?=[A-Z])", chunk)]
    w = max((len(s.split()) for s in sents), default=0)
    mx = max(mx, w)
    long_n += w > 40
print(f"RESULT units={len(units)}")
print(f"RESULT long_units={long_n}")
print(f"RESULT max_words={mx}")
