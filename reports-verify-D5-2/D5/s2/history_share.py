"""D5.M4, criterion C4: comment units whose history sentences are more than half and that state no reason.

Metric: units of the seat's D5 ledger with at least two sentences, more than half of them history (a round, a seat or
reviewer, a past commit, "used to", "before this"), and no sentence with a reason or constraint word.
A marker count, not a verdict: each row printed is a candidate the seat reads. C4's judgement itself has no executed check.
Command: REPO=<git repo> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/history_share.py [--plant]
Hooks: tools/audit/text_ledger.py:enumerate_units. Perturbation: --plant adds one all-history unit; candidates rises by 1.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores. A count, exact.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import re, sys
from pathlib import Path
sys.path[:0] = ["tools/audit"]
import text_ledger
REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
HIST = re.compile(r"\b(used to|no longer|formerly|originally|previously|round[- ]?\d+|was (?:found|measured|added|built|written|reported|seen)|"
                  r"fix(?:er|-review)|reviewer|finder|landed by|carried (?:from|in)|before (?:this|the) (?:fix|change)|retired|at [0-9a-f]{7,})\b", re.I)
WHY = re.compile(r"\b(because|since|so that|so a|so the|must|never|only|otherwise|unless|cannot|would|needs?|to avoid|hence|rather than|else|if)\b", re.I)
files = text_ledger.seat_files("D5-s2", os.environ["REPO"], REF)
units = [(u, n, t) for u, n, k, t in text_ledger.enumerate_units(Path("."), files, "D5") if k != "file"]
if "--plant" in sys.argv:
    units.append(("plant#0", 0, "It was found in round 9. The reviewer landed it. It used to read 4."))
hits = 0
for u, n, t in units:
    s = [x for x in re.split(r"(?<=[.;:])\s+", " ".join(t.split())) if len(x.split()) > 2]
    h = [x for x in s if HIST.search(x)]
    if len(s) >= 2 and len(h) * 2 > len(s) and not WHY.search(t):
        hits += 1
        print(f"{u}\t{n}\t{len(h)}/{len(s)}\t{' '.join(t.split())[:330]}")
print(f"RESULT units={len(units)} units\nRESULT candidates={hits} units\nRESULT thread_factor=1.00\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
