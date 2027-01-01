"""D0.M4's two plant properties, read from race.py's shipped plans (round 13, D0-s2). No solver.

METRIC fsp_above_min: of a flow-setpoint-behind-valve cell's space steps drawing over 0.05 kW, the share planned above the
  1.0 kW minimum + 0.05; compared with the same cell at the flat price. fsp_top_step_shift: mean price of its space energy
  against the horizon's mean price (1 = no shift). mvb_l1: kWh between the manual-valve-buffer and the plain space plans.
COMMAND: python3 dev/audit/rounds/round13/D0/s2/plant_props.py      (export root, PYTHONPATH=tests/hastub)
"""
import datetime, os, sys  # noqa: E401
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "tests"]
import analyse  # noqa: E402
from profiles import prices  # noqa: E402

R = analyse.rows()
plan = lambda c: np.array(R[c]["arms"]["prod"]["s"])  # noqa: E731


def share(x):
    on = x > 0.05
    return float((x[on] > 1.05).mean()) if on.any() else float("nan")


def paid(c):
    x = plan(c); p = np.tile(prices(c.split("/")[0], datetime.datetime(2026, 1, 15)), 2)[: x.size]
    return float((x * p).sum() / x.sum() / p.mean()) if x.sum() > 0.5 else float("nan")


F = [c for c in R if c.startswith("winter") and "/flow-setpoint-behind-valve/" in c]
v = np.array([(share(plan(c)), share(plan(analyse.flat_of(c))), paid(c)) for c in F]); h = np.isfinite(v).all(axis=1)
print(f"RESULT fsp_cells={len(F)} cells\nRESULT fsp_cells_heating={int(h.sum())} cells")
print(f"RESULT fsp_never_above_min={int((v[h, 0] == 0).sum())} cells\nRESULT fsp_above_min_share={v[h, 0].mean():.3f} ratio flat={v[h, 1].mean():.3f}")
print(f"RESULT fsp_paid_over_mean_price={v[h, 2].mean():.3f} ratio")
M = [c for c in R if c.startswith("winter") and "/manual-valve-buffer/" in c]
d = np.array([np.abs(plan(c) - plan(c.replace("manual-valve-buffer", "plain"))).sum() * 0.25 for c in M]); k = np.array([plan(c).sum() * 0.25 > 0.5 for c in M])
print(f"RESULT mvb_cells={len(M)} cells\nRESULT mvb_heating={int(k.sum())} cells\nRESULT mvb_heating_same_as_plain={int((d[k] < 1e-3).sum())} cells")
print(f"RESULT mvb_l1_median={np.median(d[k]):.2f} kWh")
for c, x in zip(np.array(M)[k][d[k] < 1e-3][:12], range(12)):
    print("  same:", c)
