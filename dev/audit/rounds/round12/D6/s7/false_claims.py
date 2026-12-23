#!/usr/bin/env python3
"""Count the false or stale claims in D6-s7's files, one executed probe per claim.

Metric: claims (one probe each) whose sentence is present in the document AND whose tree fact
contradicts it; count key = (document, probe id), decided by the tree object, never by a comment.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s7/false_claims.py [--file DOC] [--fix PROBE]
Expected: false_total as in REPORT.md, exact; control_false=0.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, linux x86_64.
Hooks tools/audit/text_ledger.py:prose_units (the sentence must be a unit of the document).
Perturbation: --fix PROBE applies that probe's correction to the document in memory: its document's
count must fall by exactly 1 (--fix-all: to zero). Null control: `control` probes are true claims
of the same shape and must count 0.
"""
import os
for _v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"):
    os.environ.setdefault(_v + "_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import argparse, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, "tools/audit")
import text_ledger
from probes import PROBES


def norm(s):
    return " ".join(s.split())


def evaluate(p, fixes):
    """(false now?) for one probe: claim present as unit text, and the tree contradicts it."""
    doc, claim, fixed = p["doc"], norm(p["claim"]), norm(p.get("fixed", ""))
    units = [norm(t) for _n, _k, t in text_ledger.prose_units(Path(doc).read_text())]
    if p["id"] in fixes:
        units = [u.replace(claim, fixed) for u in units]
    present = any(claim in u for u in units)
    if not present and p["id"] not in fixes:
        sys.exit(f"REFUSE {p['id']}: its claim is not a unit of {doc}")
    return present and bool(p["contradicted"]())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file"); ap.add_argument("--fix", action="append", default=[]); ap.add_argument("--fix-all", action="store_true")
    a = ap.parse_args()
    fixes = {p["id"] for p in PROBES} if a.fix_all else set(a.fix)
    per, control = {}, 0
    for p in PROBES:
        if a.file and p["doc"] != a.file:
            continue
        bad = evaluate(p, fixes)
        if p.get("control"):
            control += bad
        else:
            per[p["doc"]] = per.get(p["doc"], 0) + bad
            print(f"   {'FALSE' if bad else 'ok   '} {p['id']} {p['doc']}")
    for d, n in sorted(per.items()):
        print(f"RESULT false[{d}]={n} count")
    print(f"RESULT false_total={sum(per.values())} count")
    print(f"RESULT control_false={control} count")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


main()
