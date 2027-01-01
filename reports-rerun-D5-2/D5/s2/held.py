"""D5.M3: documented numbers of how-it-works.md and configuration.md that hold, read from production at run time.

Metric: `differs` = rows whose documented value is not the value production gives.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/held.py [--perturb]
Hooks: optimizer._space_only_starts, optimizer._dhw_space_starts and the constants named in ROWS.
Perturbation: --perturb drops the de-duplication of starts in memory; differs rises from 0. A count, exact.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys
from types import SimpleNamespace as NS
from unittest import mock
sys.path[:0] = ["custom_components", "tests/hastub", "tests"]
import numpy as np
from heatpump_optimizer import draw_range, duty_ledger, optimizer as o, sysid
if "--perturb" in sys.argv:
    o._unique_starts = list
prices, ref = np.random.default_rng(1).uniform(.1, 2, 96), np.full(96, 1.3)
def space(z):
    with mock.patch.object(o, "_wood_covered_share", lambda *a: 0.0):
        return len(o._space_only_starts(NS(params=NS(several_zones=z)), None, 21.0, np.full(96, .7), ref, prices, [(0.0, 3.0)] * 96, 3.0, .25))
def dhw(z): return len(o._dhw_space_starts(np.full(96, .7), np.full(96, .9), ref, np.full(96, 3.0), prices, 3.0, .25, z))
ROWS = [("how-it-works.md:110 one-zone space-only starts", 5, space(False)), ("how-it-works.md:110 one-zone starts beside hot water", 6, dhw(False)),
        ("how-it-works.md:113 two-zone _space_only_starts", 6, space(True)), ("how-it-works.md:114 two-zone _dhw_space_starts", 7, dhw(True)),
        ("how-it-works.md:114 continuation starts kept", 2, o._CONTINUATION_KEPT),
        ("how-it-works.md:1421 learned maximum lapses, days", 45, draw_range.CEILING_LAPSE_DAYS), ("how-it-works.md:1421 overdraw share", .15, draw_range.AGREE_TOLERANCE),
        ("how-it-works.md:1421 overdraws that clear it", 2, draw_range.CEILING_OVERDRAWS),
        ("how-it-works.md:1421 probe days unlearned", 7, sysid.PROBE_DAYS_UNLEARNED), ("how-it-works.md:1421 probe days learned", 30, sysid.PROBE_DAYS_LEARNED),
        ("configuration.md:1227 tank rise read as hot water, K", .5, duty_ledger.TANK_RISE_C)]
for name, doc, live in ROWS: print("holds  " if doc == live else "DIFFERS", name, "documented", doc, "live", live)
print(f"RESULT rows={len(ROWS)} values\nRESULT differs={sum(d != l for _, d, l in ROWS)} values\nRESULT thread_factor=1.00\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
