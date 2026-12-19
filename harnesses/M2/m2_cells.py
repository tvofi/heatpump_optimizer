"""D7 step M2 cell census: which of the seat's 128 cells touch the sysid fit, its plant or its adoption.

Metric (one line): per cell, the count of lines naming a fit/plant/adoption symbol (FIT_SYMBOLS below);
a cell with 0 has no M2 involvement (the non-finding), a cell with >0 is read by hand.
Command (from repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M2/m2_cells.py
Enumerator: python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D7-s2  (column 3)
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: universe=128, touching=10 (exact).
Machine: linux container, python3.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import re
import subprocess
import sys
import time

FIT_SYMBOLS = re.compile(
    r"SystemIdentification|identify_slab|\bidentify\(|adoption_decision|_adopt_system_identification|"
    r"heat_loss_kw_per_c|SysIdResult|HousePlant|SLAB_PAIR_PRIOR_LOG_SD|_simulate_slab_path|"
    r"slab_ua_adoption_halfwidth|presets\.derive|_STRUCTURE_MASS|def simulate_step"
)

t0p, t0t = time.process_time(), time.thread_time()
out = subprocess.run([sys.executable, "tools/audit/check_scopes.py", "--repo", ".", "--ref", "HEAD",
                      "--seat", "D7-s2"], capture_output=True, text=True, check=True).stdout
cells = [ln.split("\t")[2] for ln in out.splitlines() if ln.count("\t") >= 2]
touching = 0
for c in cells:
    n = sum(1 for ln in open(c, encoding="utf-8") if FIT_SYMBOLS.search(ln))
    touching += n > 0
    print(f"CELL {n} {c}")
print(f"RESULT universe={len(cells)} cells")
print(f"RESULT examined={len(cells)} cells")
print(f"RESULT touching={touching} cells")
pc, tc = time.process_time() - t0p, time.thread_time() - t0t
print(f"RESULT thread_factor={pc / tc if tc > 0 else float('nan'):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin')), 'nan'))
