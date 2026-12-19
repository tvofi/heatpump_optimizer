# D16-k2-2 independent (V2, group C). Run from the worktree root:
#   PYTHONPATH=tests/hastub python3 $S/indep/C/D16-k2-2.py [--perturb none|nofeedback|stopfix]
# Metric (one line): over a 12-cell grid of my PI pump controlling on SUPPLY temperature (Kp x Ti x stop
#   hysteresis), space compressor starts over [idle,idle]+10 x partial against plan_runs(power_schedule)=1
#   (plain indexing); plus the sign of held.stop_gap_k after the run.
# Perturbation "stopfix" (in memory): after a loop-caused stop, bound later loop targets from below by the
#   target that stopped the run + FEEDBACK_STOP_MARGIN_K (absolute degC), instead of inlet - gap + margin.
import argparse
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vc_pump as V  # noqa: E402

pa = V.pump_arbiter
ap = argparse.ArgumentParser()
ap.add_argument("--perturb", default="none", choices=("none", "nofeedback", "stopfix"))
a = ap.parse_args()
if a.perturb == "stopfix":
    STOP = {}
    _ns, _fb = pa._note_stop, pa._feedback_bounds

    def note_stop(held, rec, inlet, base):
        if rec.sent_c is not None and rec.sent_c < base:
            STOP[id(held)] = max(STOP.get(id(held), -1e9), rec.sent_c)
        _ns(held, rec, inlet, base)

    def bounds(held, rec, inp, inlet):
        lo, hi = _fb(held, rec, inp, inlet)
        if id(held) in STOP:
            lo = max(lo, min(STOP[id(held)] + pa.FEEDBACK_STOP_MARGIN_K, hi))
        return lo, hi
    pa._note_stop, pa._feedback_bounds = note_stop, bounds

LVL = (V.F_KW + V.P_KW) / 2
SPACE = [0.0, 0.0] + [LVL] * 10
rows = []
for kp, ti, hs in itertools.product((0.2, 0.5, 1.0), (5.0, 15.0), (0.5, 2.0)):
    plan, pump = V.simulate(SPACE, [0.0] * len(SPACE), cv="supply", kp=kp, ti=ti, h_stop=hs,
                            feedback=a.perturb != "nofeedback")
    runs = V.plan_runs(plan.power_schedule)    # oracle: plain indexing of the plan
    mean = sum(V.step_mean(pump, k) for k in range(4, len(SPACE))) / (len(SPACE) - 4)
    gap = pump.held.stop_gap_k
    rows.append((pump.starts, runs, gap, mean))
    print(f"# kp={kp} ti={ti} h_stop={hs}: starts={pump.starts} plan_runs={runs} stop_gap_k={gap} mean_kw_4_11={mean:.3f}")
print(f"RESULT k22_cells_starts_gt_plan={sum(r[0] > r[1] for r in rows)} of {len(rows)}")
print(f"RESULT k22_starts_max={max(r[0] for r in rows)} total={sum(r[0] for r in rows)}")
gaps = [r[2] for r in rows if r[2] is not None]
print(f"RESULT k22_stop_gap_negative={sum(g < 0 for g in gaps)} of {len(gaps)} recorded")
print(f"RESULT k22_cells_starts_gt_2={sum(r[0] > 2 for r in rows)} of {len(rows)}")
print(f"RESULT k22_mean_kw_range={min(r[3] for r in rows):.3f}..{max(r[3] for r in rows):.3f} booked={LVL}")
