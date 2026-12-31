"""D2 M3 penalty-scaling: every currency term of the space objective scales with price_weight; the
comfort terms (comfort_weight, the stated design: module docstring "Every term but the comfort
penalties is in currency") do not. On every tests/golden.py SCENARIOS entry.

Terms enumerated (optimizer.py, HeatPumpOptimizer._solve_objectives.objective and _cost_terms_batch):
  energy (energy_cost_of, PV-piecewise) x pw; fuel (fuel_cost_of, #4001) x pw; capacity (peak_cost_smooth)
  + start (start_price x runs.start_count) + duty switch (_switch_cost_fn) as one level cost x pw;
  terminal (_terminal_cost: refill_price = _refill_price x pw, source cap x pw); comfort penalty and
  pull (_comfort_terms: comfort_weight, NOT pw). Ranked beside the objective: hot_water_breach_cost x pw.

Metric (one line): per scenario and per objective arm (true, descent='relaxed', descent='unpriced', and
  the batch twin), with the closures rebuilt by _solve_objectives(h) at each pw in {0, 1, 2} and evaluated
  at the published plan (power_schedule, dhw_power_schedule) and at a seeded perturbed plan:
    lin  = |J(2) - 2 J(1) + J(0)| / max(1, |J(1)|)      (affine in pw)
    icpt = |J(0) - C| / max(1, |J(1)|)                   (pw=0 leaves only the comfort terms C)
    cinv = |C(2) - C(1)|                                 (comfort terms do not move with pw)
  --breach adds: the ranked hot-water shortfall (OptimizationResult.dhw_breach_cost) with
  optimizer.hot_water_breach_cost stubbed to 1.0 and the scenario re-solved at pw=2 -> must read 2.0.
  Count key: cells where max(lin, icpt, cinv) > 1e-9.
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: RESULT fails=0 of 50; currency share
  M(1)=J(1)-C(1) reported per cell.
--perturb: mock.patch.object(HeatPumpOptimizer, '_grid_terms') so the capacity closure returns +1/pw,
  i.e. level*pw carries a constant 1.0 currency that does not scale with pw -> lin moves to ~1/|J| on every cell.
--perturb-terminal: patch optimizer._refill_price to return the plain refill price / price_weight
  (i.e. terminal cost unscaled) -> lin and icpt move on cells with a nonzero terminal term.

Command (from repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3cost/penalty_scaling.py [--only NAME] [--perturb|--perturb-terminal]
Instrumented symbol: custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._solve_objectives
  (objective, objective_batch), HeatPumpOptimizer._comfort_terms, dhw_planner.hot_water_breach_cost.
Machine: the seat sandbox (linux).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import time
import argparse
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402

import golden  # noqa: E402
from heatpump_optimizer import optimizer as optmod  # noqa: E402
from heatpump_optimizer import dhw_planner  # noqa: E402

TOL = 1e-9
HOLDER: dict = {}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--perturb-terminal", action="store_true")
    ap.add_argument("--breach", action="store_true")
    a = ap.parse_args()
    names = [a.only] if a.only else list(golden.SCENARIOS)

    cap = {}
    real_so = optmod.HeatPumpOptimizer._solve_objectives
    real_opt = optmod.HeatPumpOptimizer.optimize

    def so_spy(self, h):
        cap["h"] = h
        return real_so(self, h)

    def opt_spy(self, *, inputs):
        res = real_opt(self, inputs=inputs)
        cap["res"], cap["opt"] = res, self
        return res

    spies = [mock.patch.object(optmod.HeatPumpOptimizer, "_solve_objectives", so_spy),
             mock.patch.object(optmod.HeatPumpOptimizer, "optimize", opt_spy)]
    for p in spies:
        p.start()

    perturbs = []
    if a.perturb:
        real_gt = optmod.HeatPumpOptimizer._grid_terms

        def gt(self, n_steps, dt, start_time=None):
            capf, capb = real_gt(self, n_steps, dt, start_time)
            pw = self.config.price_weight
            off = (1.0 / pw) if pw else 0.0
            # a capacity closure carrying an unscaled constant: level*pw gains 1.0 at every pw>0
            # and 0 at pw=0, i.e. a currency term that does NOT scale with price_weight
            return (lambda tp, d=None: capf(tp, d) + off), (lambda m, d=None: capb(m, d) + off)
        perturbs.append(mock.patch.object(optmod.HeatPumpOptimizer, "_grid_terms", gt))
    if a.perturb_terminal:
        real_rp = optmod._refill_price

        def rp(prices):
            pw = HOLDER["opt"].config.price_weight
            return real_rp(prices) / pw if pw else real_rp(prices)
        perturbs.append(mock.patch.object(optmod, "_refill_price", rp))

    comfort_log = []
    real_ct = optmod.HeatPumpOptimizer._comfort_terms

    def ct_spy(self, *args, **kw):
        out = real_ct(self, *args, **kw)
        comfort_log.append(out[0] + out[1])
        return out

    t0p, t0t = time.process_time(), time.thread_time()
    fails, worst = 0, 0.0
    shares = []
    try:
        for name in names:
            golden.capture(name, golden.SCENARIOS[name])
            res, opt, h = cap["res"], cap["opt"], cap["h"]
            n = h.n_steps
            space = np.asarray(res.power_schedule, float)
            dhw = np.asarray(res.dhw_power_schedule, float) if res.dhw_power_schedule else None
            rng = np.random.default_rng(12)
            pmax = float(opt.model.params.max_electrical_power)
            space2 = np.clip(space + rng.normal(0, 0.3 * pmax, n), 0.0, pmax)
            pw0 = opt.config.price_weight
            for p in perturbs:
                p.start()
            HOLDER["opt"] = opt
            try:
                J, C, Jb, B = {}, {}, {}, {}
                for pw in (0.0, 1.0, 2.0):
                    opt.config.price_weight = pw
                    _, obj, objb, _ = real_so(opt, h)
                    with mock.patch.object(optmod.HeatPumpOptimizer, "_comfort_terms", ct_spy):
                        for arm in (None, "relaxed", "unpriced"):
                            for pi, plan in enumerate((space, space2)):
                                comfort_log.clear()
                                J[(pw, arm, pi)] = float(obj(plan, dhw, None, None, arm))
                                C[(pw, arm, pi)] = comfort_log[-1]
                    Jb[pw] = np.asarray(objb(np.stack([space, space2]), dhw, None, None, None), float)
            finally:
                opt.config.price_weight = pw0
                for p in perturbs:
                    p.stop()
            cell_worst = 0.0
            parts = []
            for arm in (None, "relaxed", "unpriced"):
                for pi in (0, 1):
                    j0, j1, j2 = (J[(w, arm, pi)] for w in (0.0, 1.0, 2.0))
                    c0, c1, c2 = (C[(w, arm, pi)] for w in (0.0, 1.0, 2.0))
                    scale = max(1.0, abs(j1))
                    lin = abs(j2 - 2 * j1 + j0) / scale
                    icpt = abs(j0 - c0) / scale
                    cinv = abs(c2 - c1)
                    cell_worst = max(cell_worst, lin, icpt, cinv)
                    if arm is None and pi == 0:
                        shares.append((name, (j1 - c1) / max(abs(j1), 1e-12)))
                        parts.append(f"J1={j1:.6g} C={c1:.6g} M1={j1 - c1:.6g} lin={lin:.1e} icpt={icpt:.1e} cinv={cinv:.1e}")
            for pi in (0, 1):
                b0, b1, b2 = (Jb[w][pi] for w in (0.0, 1.0, 2.0))
                cell_worst = max(cell_worst, abs(b2 - 2 * b1 + b0) / max(1.0, abs(b1)),
                                 abs(Jb[1.0][pi] - J[(1.0, None, pi)]) / max(1.0, abs(b1)))
            parts.append(f"published_dhw_breach_cost={float(res.dhw_breach_cost):.4g}")
            if a.breach and dhw is not None:
                # The ranked shortfall term through production (optimizer.py, arm_through): stub the
                # shortfall to a constant 1.0 and re-solve at pw=2; result.dhw_breach_cost must read 2.0.
                spec = golden.SCENARIOS[name]
                spec2 = dict(spec, opt_overrides=dict(spec.get("opt_overrides") or {}, price_weight=2.0))
                with mock.patch.object(optmod, "hot_water_breach_cost", lambda *a_, **k_: 1.0):
                    golden.capture(name, spec2)
                bval = float(cap["res"].dhw_breach_cost)
                bdev = abs(bval - 2.0)
                cell_worst = max(cell_worst, bdev)
                parts.append(f"breach_stub_at_pw2={bval:.6g}")
            bad = cell_worst > TOL
            fails += bad
            worst = max(worst, cell_worst)
            print(f"CELL {name}: {' '.join(parts)} worst={cell_worst:.2e} {'FAIL' if bad else 'ok'}")
    finally:
        for p in spies:
            p.stop()
    pc, tc = time.process_time() - t0p, time.thread_time() - t0t
    print(f"RESULT fails={fails} of {len(names)}")
    print(f"RESULT max_violation={worst:.3e} (relative)")
    sh = sorted(s for _, s in shares)
    print(f"RESULT currency_share_of_objective_range={sh[0]:.3f}..{sh[-1]:.3f}")
    print(f"RESULT thread_factor={pc / max(tc, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
    except Exception:
        sw = "na"
    print(f"RESULT swapins={sw}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
