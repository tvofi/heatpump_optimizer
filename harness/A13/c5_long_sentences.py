#!/usr/bin/env python3
"""A13 harness: D5 criterion C5 (no sentence over 40 words) over one file's comment units.

Run from the repo root:  python3 <this> --root . --file .claude/workflows/web-fix-wave.js
Enumerates the file's D5 units with tools/audit/text_ledger.py (units_of, the seat's own
enumerator), strips comment leaders, splits sentences at . ! ? followed by a capital, a
backtick or a parenthesis, and counts words. Key: the comment text as the enumerator yields it.
RESULT long_units = units holding a sentence over 40 words; RESULT long_sentences = such sentences.
"""
import argparse, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); ap.add_argument("--file", required=True)
a = ap.parse_args(); root = os.path.abspath(a.root)
sys.path.insert(0, os.path.join(root, "tools/audit"))
import text_ledger as tl
units = tl.units_of(a.file, open(os.path.join(root, a.file), encoding="utf-8").read(), "D5")
lu = ls = 0
for uid, line, kind, text in units:
    t = " ".join(re.sub(r"^\s*(#+|//+|\*)\s?", "", text, flags=re.M).split())
    long_ = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`(])", t) if len(s.split()) > 40]
    if long_:
        lu += 1; ls += len(long_)
        print(f"L{line}: {len(long_)} sentence(s), longest {max(len(s.split()) for s in long_)} words: {long_[0][:90]}...")
print(f"RESULT long_units={lu}")
print(f"RESULT long_sentences={ls}")
print(f"RESULT units={len(units)}")
