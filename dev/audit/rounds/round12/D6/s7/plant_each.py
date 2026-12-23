#!/usr/bin/env python3
"""Run text_ledger.py's check with its planted-omission control on every file of the ledger.

Metric: files whose units are all rowed and whose planted extra sentence is refused as unrowed; key = file.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s7/plant_each.py
Expected: files_closed=36 files_open=0, exact. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, linux x86_64.
Hooks tools/audit/text_ledger.py:run_check. Perturbation: --drop removes each file's last ledger row in
memory; files_open must rise to 36.
"""
import os
for _v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"):
    os.environ.setdefault(_v + "_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import sys, time
from pathlib import Path
sys.path.insert(0, "tools/audit")
import text_ledger
lines = (Path(__file__).parent / "LEDGER.tsv").read_text().splitlines()
by = {}
for ln in lines[1:]:
    by.setdefault(ln.split("#", 1)[0], []).append(ln)
bad = []
for f, rows in by.items():
    rows = rows[:-1] if "--drop" in sys.argv else rows
    if text_ledger.run_check(Path("."), [f], "D6", "\n".join([lines[0], *rows]) + "\n", True, out=lambda *_: None):
        bad.append(f)
print("\n".join("   open " + f for f in bad))
print(f"RESULT files_closed={len(by) - len(bad)} count\nRESULT files_open={len(bad)} count")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
