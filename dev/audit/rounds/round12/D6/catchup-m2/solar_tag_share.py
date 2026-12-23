#!/usr/bin/env python3
"""How far the ``solar_surplus`` reason tag overstates the energy the PV surplus covers.

RUN (export root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/solar_tag_share.py
Metric: tagged = sum of kWh of space steps the plan tags ``solar_surplus``; covered = sum of min(draw, surplus) kWh
over the same steps (an upper bound: hot water on the same step competes for the surplus and is not subtracted).
Cells are golden scenarios solved with golden.pv_surplus_for's surplus. Null control: the same cells without PV.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
from pathlib import Path

ROOT = Path(__file__).resolve()
while not (ROOT / "custom_components/heatpump_optimizer/manifest.json").is_file():
    ROOT = ROOT.parent
os.chdir(ROOT)
sys.path[:0] = [str(ROOT / p) for p in ("tests", "tests/hastub", "custom_components")]
import golden
from profiles import DT

CELLS = ["shoulder", "shoulder_two_zone", "summer_dhw_only", "cool_rainy_summer", "winter_single_no_dhw", "flat_prices"]


def cell(name, pv):
    golden.PV_SCENARIOS.clear()
    if pv:
        golden.PV_SCENARIOS.add(name)
    p = golden.capture(name, dict(golden.SCENARIOS[name]))
    surplus = p["pv_surplus"] or [0.0] * len(p["power_schedule"])
    tagged = covered = 0.0
    for reason, draw, s in zip(p["space_reasons"], p["power_schedule"], surplus):
        if reason == "solar_surplus":
            tagged += draw * DT
            covered += min(draw, max(s, 0.0)) * DT
    return tagged, covered


rows = {n: cell(n, True) for n in CELLS}
for n, (t, c) in rows.items():
    print(f"RESULT cell={n} tagged_kwh={t:.3f} covered_kwh={c:.3f} overstated_kwh={t - c:.3f}")
tot = lambda names: (sum(rows[n][0] for n in names), sum(rows[n][1] for n in names))
t, c = tot(CELLS)
print(f"RESULT cells={len(CELLS)} cells_with_tags={sum(1 for v in rows.values() if v[0] > 0)}")
print(f"RESULT total tagged_kwh={t:.3f} covered_kwh={c:.3f} tagged_over_covered={t / c if c else float('nan'):.3f} uncovered_share={(t - c) / t if t else 0.0:.3f}")
loo = [(n, (lambda a, b: (a - b) / a if a else 0.0)(*tot([m for m in CELLS if m != n]))) for n in CELLS]
lo, hi = min(loo, key=lambda x: x[1]), max(loo, key=lambda x: x[1])
print(f"RESULT leave_one_out uncovered_share_min={lo[1]:.3f} (without {lo[0]}) uncovered_share_max={hi[1]:.3f} (without {hi[0]})")
# Sensitivity: the same cells with a smaller surplus (a quarter of the golden profile, about a 2 kWp array).
_full = golden.pv_surplus_for
golden.pv_surplus_for = lambda n, solar: 0.25 * _full(n, solar)
small = [cell(n, True) for n in CELLS if rows[n][0] > 0]
golden.pv_surplus_for = _full
st, sc = sum(a for a, _ in small), sum(b for _, b in small)
print(f"RESULT quarter_surplus tagged_kwh={st:.3f} covered_kwh={sc:.3f} uncovered_share={(st - sc) / st if st else 0.0:.3f}")
null = sum(cell(n, False)[0] for n in CELLS)
print(f"RESULT null_control_no_pv tagged_kwh={null:.3f}")
