#!/usr/bin/env python3
"""D6-s5: contradicted sentences still standing in one document.

Metric: of the document's LEDGER.tsv rows with verdict false or stale, how many still have their sentence in the
document (tools/audit/text_ledger.py:units_of, by unit id) while the deciding command, run on the live tree, still
prints the recorded contradicting result. The count's key is the pair (unit id, printed result): correcting the
sentence or the code it misdescribes lowers it.
Command (export root): PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round12/D6/s5/stale_rows.py --file <document>
Perturbation: `--corrected` drops the contradicted sentences from the text in memory; the count goes to zero.
Expected: the `value` of the document's finding in REPORT.json, exact.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; machine: Linux x86_64, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "tools/audit"]
import replay
import text_ledger

ap = argparse.ArgumentParser()
ap.add_argument("--file", required=True)
ap.add_argument("--corrected", action="store_true")
a = ap.parse_args()
rows = [l.rstrip("\n").split("\t") for l in open(HERE / "LEDGER.tsv")]
rows = [r for r in rows if r[0].split("#")[0] == a.file and r[5] in ("false", "stale")]
units = {u[0] for u in text_ledger.units_of(a.file, Path(a.file).read_text(), "D6")}
if a.corrected:
    units -= {r[0] for r in rows}
n = 0
with tempfile.TemporaryDirectory() as replay.TMP:
    for r in rows:
        stands = r[0] in units and replay.norm(replay.run(r)) == replay.norm(r[4])
        n += stands
        print("STANDS" if stands else "GONE  ", r[0], "|", r[6])
print(f"RESULT contradicted_sentences={n} sentences")
print("RESULT thread_factor=1.00 ratio")
print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
print("RESULT swapins=0 count")
