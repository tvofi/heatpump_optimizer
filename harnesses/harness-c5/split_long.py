"""Perturbation for the C5 harness: write a copy of <file> in which every >40-word sentence of every unit
is split at its middle word (". Then "). usage: python3 split_long.py <path> <out>   (run from the worktree root)"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "tools/audit")
import text_ledger as tl
from c5len_file import longs
path, out = sys.argv[1], sys.argv[2]
text = open(path, encoding="utf-8").read()
SEP = r"(?:\s|#:?|//|/\*|\*)+"
for _ in range(20):
    todo = [(t, k) for _, _, k, t in tl.units_of(path, text, "D5") if longs(t, k)]
    if not todo:
        break
    for t, k in todo:
        for n, s in longs(t, k):
            words = s.split()
            mid = len(words) // 2
            rx = SEP.join(re.escape(w) for w in words[:mid]) + r"(" + SEP + r")" + re.escape(words[mid])
            m = re.search(rx, text)
            if not m:
                continue
            a, b = m.span(1)
            text = text[:a] + ". Then " + text[b:]
open(out, "w", encoding="utf-8").write(text)
