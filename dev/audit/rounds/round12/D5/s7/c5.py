#!/usr/bin/env python3
"""Comment and docstring units of tests/features.py holding a sentence over the D5 C5 limit of 40 words.

Metric: units (text_ledger.units_of, D5) with a sentence longer than --limit words. A sentence ends at . ! ? ; or :
        before white space, at a blank comment line, at a list marker, at a banner rule, and at each trailing
        comment's end (consecutive trailing comments are one ledger unit but separate remarks).
Key:    the longest sentence of the unit as the ledger delivers it; splitting the sentence removes the unit.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/c5.py [--root DIR] [--limit 40] [--split] [--tsv OUT]
        --split breaks every sentence at its commas and dashes in memory (the edit a fix makes): the count falls.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; 4-core Linux x86_64, CPython 3.14. Exact count.
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import re, time
from pathlib import Path
A = sys.argv[1:]
opt = lambda k, d: A[A.index(k) + 1] if k in A else d
sys.path.insert(0, "tools/audit")
import text_ledger  # noqa: E402
F, LIMIT = "tests/features.py", int(opt("--limit", 40))
src = (Path(opt("--root", ".")) / F).read_text(); lines = src.splitlines()

def longest(line, kind, text):
    if kind == "comment":
        out = []
        for i, raw in enumerate(text.splitlines()):
            body = re.sub(r"^\s*#+[: ]?\s?", "", raw)
            own = lines[line - 1 + i].lstrip().startswith("#")
            body = "" if re.fullmatch(r"[-=\s]*", body) else re.sub(r"[-=]{4,}", "\n\n", body)
            out.append(body if own else body + "\n\n")
        text = "\n".join(out)
    best = 0
    for para in re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+[.)]|\w\)) )", text):
        t = " ".join(para.split())
        for s in re.split(r"(?<=[.!?;:])[)\"'`]*\s+" + (r"|, | -- | — " if "--split" in A else ""), t):
            best = max(best, sum(bool(re.search(r"\w", w)) for w in s.split()))
    return best

t0, c0 = time.process_time(), time.thread_time()
rows = [(longest(l, k, t), u, l, k) for u, l, k, t in text_ledger.units_of(F, src, "D5")]
over = sorted((r for r in rows if r[0] > LIMIT), reverse=True)
if "--tsv" in A:
    Path(opt("--tsv", "")).write_text("".join("\t".join(map(str, r)) + "\n" for r in over))
print(f"RESULT units={len(rows)} count")
print(f"RESULT c5_units_over_{LIMIT}={len(over)} count")
print(f"RESULT c5_longest={over[0][0] if over else max(r[0] for r in rows)} words")
for r in over[:5]: print("   ", *r)
print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - c0, 1e-9):.3f} ratio")
print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
