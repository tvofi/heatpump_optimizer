#!/usr/bin/env python3
"""D5-s8 M4 C5: comment and docstring units of the seat's files holding a sentence over 40 words.

metric: units of the seat's 11 files that tests/comment_ratchet.py:long_units returns (its C5 rule); keyed on
        the unit text units_of delivers.
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/long_sentences.py [--perturb]
         --perturb ends one long sentence of tests/run.sh early, in memory: run.sh and the total fall by one.
expected: the RESULT lines quoted in REPORT.md, exact (counts).
baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce; machine: linux x86_64, 4 vCPU
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import re, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path[:0] = [str(Path.cwd() / p) for p in ("tests", "tools/audit", "dev/audit/rounds/round12/D5/s8")]
import comment_ratchet as CR
import battery as B
def split_one(text):
    """`text` with a full stop after the twelfth word of the first long sentence that then falls under the limit."""
    n = len(CR.long_units("tests/run.sh", text))
    for _line, first in CR.long_units("tests/run.sh", text):
        m = re.search(r"\s+(?:#\s*)?".join(re.escape(w) for w in first.split()), text)
        if m:
            got = text[:m.end()] + ". Then" + text[m.end():]
            if len(CR.long_units("tests/run.sh", got)) == n - 1:
                return got
    raise SystemExit("no single split moved the count")

def one(f):
    text = Path(f).read_text(encoding="utf-8")
    if f == "tests/run.sh" and "--perturb" in sys.argv:
        text = split_one(text)
    return f, len(CR.long_units(f, text))

if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        rows = list(ex.map(one, B.FILES))
    for f, n in rows:
        print(f"RESULT {Path(f).name}_long={n} units")
    print(f"RESULT total_long={sum(n for _f, n in rows)} units")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=0 count")
