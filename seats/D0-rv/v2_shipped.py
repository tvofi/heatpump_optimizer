"""RV-D0 V2 for D0-s1-01: end-to-end shipped-plan objective, with and without thermostat-anchored seeds on the DHW path.

Metric: d_obj = res.objective_value(production) - res.objective_value(arm), where res is the
OptimizationResult HeatPumpOptimizer.optimize ships for golden.make(two_zone=True, dhw=True, <profile>)
and arm adds, to every _multi_start_minimize call that carries a DHW schedule argument, bang-bang
_price_ranked_start seeds at {1.0, 0.35, 0.20} x the thermostat reference energy
(HeatPumpOptimizer._compute_baseline_power) plus the reference itself ("anchor"), or at a dense
0.10..1.50 x grid of that energy ("dense"). Also prints comfort degree-steps below the floor of the
shipped room trajectory (all zones) so a cheaper plan that buys it with comfort is visible.
Positive d_obj = production ships a worse plan than the anchored seed set reaches.
Command: PYTHONPATH=tests/hastub /opt/hpo/venv-ci/bin/python3 $HOME/rv-D0/seat/v2_shipped.py <profile> [<profile>...]
  run from the tree's root (main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22 or baseline 92d38ecb).
Expected: winter_typical d_obj(anchor) > 0.1 if the finding holds at that tree; flat (null) ~0. Tolerance +-1e-6 rel.
Machine: cloud seat, 4 vCPU, shared with this seat's own V1 runs (objective numbers are contention-immune).
Writes nothing.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
import numpy as np  # noqa: E402
import golden  # noqa: E402
from profiles import solve_inputs  # noqa: E402
from heatpump_optimizer import optimizer as om  # noqa: E402
from heatpump_optimizer.thermal_model import WeatherSeries  # noqa: E402

ORIG = om._multi_start_minimize


def solve(profile, arm):
    s = golden.make(price_profile=profile, weather_profile="winter_cold", two_zone=True, dhw=True)
    opt = s["optimizer"]
    ctx = {}
    orig_so = om.HeatPumpOptimizer._solve_objectives

    def so(o, h):
        ctx["h"] = h
        return orig_so(o, h)

    def ms(objective, candidates, bounds, args=(), maxiter=300, batch_objective=None,
           move_starts=lambda c, m: c):
        extra = []
        if arm != "prod" and args and args[0] is not None and "h" in ctx:
            h = ctx["h"]
            lo, hi = (np.array(b, dtype=float) for b in zip(*bounds))
            base, _ = opt._compute_baseline_power(WeatherSeries.from_horizon(h), h.initial_state, h.dt,
                                                  h.comfort_targets)
            base = np.asarray(base, float)[:len(lo)]
            e = float(np.sum(np.minimum(base, hi)) * h.dt)
            pm = float(opt.model.params.max_electrical_power)
            fr = [1.0, 0.35, 0.20] if arm == "anchor" else list(np.arange(0.10, 1.501, 0.05))
            pr = np.asarray(h.prices, float)[:len(lo)]
            extra = [np.clip(om._price_ranked_start(pr, e * f, pm, h.dt), lo, hi) for f in fr]
            if arm == "anchor":
                extra.append(np.clip(base, lo, hi))
            ctx.setdefault("e_ref", e)
        return ORIG(objective, list(candidates) + extra, bounds, args=args, maxiter=maxiter,
                    batch_objective=batch_objective, move_starts=move_starts)

    with mock.patch.object(om, "_multi_start_minimize", ms), \
            mock.patch.object(om.HeatPumpOptimizer, "_solve_objectives", so):
        res = opt.optimize(inputs=solve_inputs(
            initial_state=s["state"], prices=s["prices"], outdoor_temps=s["outdoor"], wind_speeds=s["wind"],
            precipitation=s["rain"], solar_radiation=s["solar"], start_time=golden.START))
    h = ctx["h"]
    room = np.asarray(res.room_temp_trajectory, float)
    n = min(len(room), len(h.temp_min_bounds))
    below = float(np.sum(np.maximum(0, np.asarray(h.temp_min_bounds, float)[:n] - room[:n])))
    return res, below, ctx.get("e_ref")


def main():
    for p in sys.argv[1:]:
        r0, b0, _ = solve(p, "prod")
        for arm in ("anchor", "dense"):
            r1, b1, e = solve(p, arm)
            print(f"RESULT obj_prod[{p}]={r0.objective_value:.6f} objective")
            print(f"RESULT obj_{arm}[{p}]={r1.objective_value:.6f} objective")
            print(f"RESULT d_obj_{arm}[{p}]={r0.objective_value - r1.objective_value:.6g} objective")
            print(f"RESULT cost_prod[{p}]={r0.predicted_cost:.4f} cost_{arm}={r1.predicted_cost:.4f} currency")
            print(f"RESULT comfort_below_prod[{p}]={b0:.4g} comfort_below_{arm}={b1:.4g} degree-steps")
            print(f"RESULT e_ref[{p}]={e} kWh  status {r0.status} / {r1.status}")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
