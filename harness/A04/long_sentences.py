#!/usr/bin/env python3
"""A04 / D5 C5: comment sentences over 40 words, per file, on text_ledger's own D5 units.

Run from the tree root: python3 <this> --root . --file custom_components/heatpump_optimizer/<f>.py
Key of the count: a sentence of a D5 unit (tools/audit/text_ledger.py units_of, dim D5), comment
markers (``#``, ``#:``) stripped and split by text_ledger's sentence splitter, with more than 40
whitespace-separated words. Lines starting a reST/markdown list item or table row are split
apart first so a list or table is not read as one sentence.
Null control: the same count with the threshold at 400 words (reads 0: no unit is one run-on).
"""
import argparse, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
ap.add_argument("--file", required=True)
ap.add_argument("--limit", type=int, default=40)
a = ap.parse_args()
sys.path.insert(0, os.path.join(a.root, "tools", "audit"))
import text_ledger as tl  # noqa: E402

text = open(os.path.join(a.root, a.file), encoding="utf-8").read()
LIST = re.compile(r"^\s*(?:[-*+]\s|\d+[.)]\s|=+\s|\|)")


def sentences(unit: str) -> list[str]:
    out, block = [], []
    for raw in unit.splitlines():
        line = re.sub(r"^\s*#+:?\s?", "", raw)
        if not line.strip() or LIST.match(line):
            out += tl.sentences(" ".join(block)); block = []
            if line.strip():
                out += tl.sentences(line)
            continue
        block.append(line)
    return out + tl.sentences(" ".join(block))


units = tl.units_of(a.file, text, "D5")
long_ = [(u[1], len(s.split())) for u in units for s in sentences(u[3]) if len(s.split()) > a.limit]
null = [1 for u in units for s in sentences(u[3]) if len(s.split()) > 400]
for line, n in long_:
    print(f"# line {line}: {n} words")
print(f"RESULT units={len(units)}")
print(f"RESULT long_sentences={len(long_)}")
print(f"RESULT null_over_400={len(null)}")
