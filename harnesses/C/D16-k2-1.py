# D16-k2-1 independent (V2, group C). Run from the worktree root:
#   PYTHONPATH=tests/hastub python3 $S/indep/C/D16-k2-1.py [--perturb none|nofeedback|authority] [--grid]
# Metric (one line): over plan steps 4..11 of [idle,idle] + 10 x partial, the mean |measured space kW -
#   power_schedule[k]| and the mean measured kW, with partial = (F+P)/2 = 2.85 kW; F=1.2, P=4.5; my PI pump
#   (vc_pump.PIPump) controlling on the inlet (return) temperature; also `min` and `full` levels.
# Perturbation "authority": FEEDBACK_DOWN_K=3.0 and FEEDBACK_RATE_K_PER_MIN=1.0 (the loop given authority).
import argparse
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vc_pump as V  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--perturb", default="none", choices=("none", "nofeedback", "authority"))
ap.add_argument("--grid", action="store_true")
ap.add_argument("--cv", default="return")
a = ap.parse_args()
if a.perturb == "authority":
    V.pump_arbiter.FEEDBACK_DOWN_K = 3.0
    V.pump_arbiter.FEEDBACK_RATE_K_PER_MIN = 1.0
fb = a.perturb != "nofeedback"
LVL = (V.F_KW + V.P_KW) / 2
SPACE = [0.0, 0.0] + [LVL] * 10


def one(**kw):
    plan, pump = V.simulate(SPACE, [0.0] * len(SPACE), feedback=fb, **kw)
    ks = range(4, len(SPACE))
    means = [V.step_mean(pump, k) for k in ks]
    booked = [plan.power_schedule[k] for k in ks]   # oracle: plain indexing
    mae = sum(abs(m - b) for m, b in zip(means, booked)) / len(means)
    return sum(means) / len(means), mae, pump.starts, [round(V.step_mean(pump, k), 2) for k in range(len(SPACE))], pump


if not a.grid:
    mean, mae, starts, per, pump = one(cv=a.cv)
    print("# per-step kW", per)
    print("# sp range per step", [(min(r['sp'] for r in pump.log if k*15 <= r['m'] < k*15+15),
                                   max(r['sp'] for r in pump.log if k*15 <= r['m'] < k*15+15)) for k in range(len(SPACE))])
    print(f"RESULT k21_booked_kw={LVL}")
    print(f"RESULT k21_mean_kw_steps_4_11={mean:.3f}")
    print(f"RESULT k21_mae_kw={mae:.3f}")
    print(f"RESULT k21_starts={starts} plan_runs={V.plan_runs(SPACE)}")
    for name, lvl in (("min", V.F_KW), ("full", V.P_KW)):
        sp = [0.0, 0.0] + [lvl] * 10
        plan, pump = V.simulate(sp, [0.0] * len(sp), feedback=fb, cv=a.cv)
        m = sum(V.step_mean(pump, k) for k in range(4, len(sp))) / (len(sp) - 4)
        print(f"RESULT k21_{name}_booked={plan.power_schedule[5]} mean_kw={m:.3f} starts={pump.starts}")
else:
    rows = []
    for kp, ti, hs in itertools.product((0.2, 0.5, 1.0), (5.0, 15.0), (0.5, 1.0, 2.0)):
        mean, mae, starts, _per, _p = one(cv=a.cv, kp=kp, ti=ti, h_stop=hs)
        rows.append((kp, ti, hs, mean, mae, starts))
        print(f"# cv={a.cv} kp={kp} ti={ti} h_stop={hs}: mean={mean:.3f} mae={mae:.3f} starts={starts}")
    out = sum(r[4] > 0.25 for r in rows)
    print(f"RESULT k21_grid_cells_mae_gt_0.25={out} of {len(rows)}")
    print(f"RESULT k21_grid_mean_kw_range={min(r[3] for r in rows):.3f}..{max(r[3] for r in rows):.3f}")
    print(f"RESULT k21_grid_over_booked={sum(r[3] > LVL + 0.25 for r in rows)} of {len(rows)}")
    print(f"RESULT k21_grid_starts_gt1={sum(r[5] > 1 for r in rows)} of {len(rows)}")
