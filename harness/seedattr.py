"""D0-s1 seed attribution: which single structured seed, added to production's own candidates, closes a cell's gap.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D0/s1/seedattr.py CELL [CELL ...]
Metric: per shipped multi-start call, rel_i = (f_prod - f_i)/|f_prod|, f_i the call objective at the x
  _multi_start_minimize returns with production's candidates + structured seed i (race.structured_seeds order:
  ranked0.1 .. ranked1.5 at fractions of the production plan's energy, then flat0 .. flat1.0 of headroom).
Instrumented symbol: heatpump_optimizer.optimizer:_multi_start_minimize (captured and re-called).
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import race
from race import om, ORIG_MS
NAMES = [f"ranked{f}" for f in (0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 1.25, 1.5)] + [f"flat{f}" for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
for cell in sys.argv[1:]:
    cap, opt, res = race.capture_cell(cell)
    shipped = np.asarray(res.power_schedule, float)
    for ci, call in enumerate(cap.calls):
        lo, hi = (np.array(b, float) for b in zip(*call["bounds"]))
        if not np.allclose(np.clip(call["x"], lo, hi), shipped[:len(lo)], atol=1e-6):
            continue
        h = call["obj_ctx"]["h"]; dt = float(h.dt)
        prices = np.asarray(h.prices, float)[:len(lo)]
        fp = race.fval(call, call["x"]); fpf = race.feas(call, call["x"], opt)
        e = max(float(np.sum(call["x"]) * dt), 1e-3)
        seeds = race.structured_seeds(prices, lo, hi, e, dt)
        out = []
        for nm, s in zip(NAMES, seeds):
            r = ORIG_MS(call["objective"], [c.copy() for c in call["candidates"]] + [s], call["bounds"], args=call["args"],
                        maxiter=call["maxiter"], batch_objective=call["batch"], move_starts=call["move"])
            fe = race.feas(call, r.x, opt)
            out.append((nm, (fp - race.fval(call, r.x)) / abs(fp) * 100, race.no_worse(fe, fpf)))
        print(f"RESULT {cell} call{ci} f_prod={fp:.4f} ncand={len(call['candidates'])} " +
              " ".join(f"{n}={v:+.3f}{'' if ok else '!'}" for n, v, ok in out))
