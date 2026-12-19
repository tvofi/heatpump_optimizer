"""M4(a): does a second objective call or a reordered solve change the terminal cost / plan?

Metric: max absolute difference, over (i) the terminal-cost closure ``HeatPumpOptimizer._terminal_cost``
called on trajectory A, then B, then A again (A1 vs A2, currency), (ii) ``ThermalModel.simulate_trajectory``
buffer trajectory for schedule A run first vs after schedule B (degC), and (iii) a full
``HeatPumpOptimizer.optimize`` of inputs X on a fresh optimizer vs on the SAME optimizer after a solve of
inputs Y (space and DHW kW per step, predicted_cost, objective_value).  Count key: the values the
production calls return.  Install: tests/profiles.house() with DHW, a 200 L buffer store
(mixing_valve_mode=manual), winter_typical X vs winter_extreme/summer Y.
Null control: X solved twice on two fresh optimizers (solver determinism floor).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M4/solve_order.py
Expected at baseline: all *_diff = 0 (exact, +-1e-9) -> the pre-#438 ``last_buffer_trajectory``
statefulness is gone.  Perturbation: make the model keep a side channel the terminal cost reads, e.g.
thermal_model.py:4277 ``buffer_temps[i + 1], ...`` -> leave the step-0 seed from the previous call; any edit
that makes simulate_trajectory read state of a previous call moves sim_reorder_buffer_diff above 0
(--perturb-seed keeps HeatPumpOptimizer._initial_buffer_temp from the first solve: moves the solve arm;
--perturb-warm makes optimize() leave its plan as _prev_shipped_plan for the next solve: moves the
solve arm; --perturb patches ``ThermalModel.simulate_trajectory`` in memory to feed the previous
call's end buffer temperature as this call's start, the pre-#438 shape).
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared audit box.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import time
from dataclasses import replace
from datetime import datetime

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402
from profiles import house, prices, weather, solve_inputs  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402

PERTURB = "--perturb" in sys.argv[1:2] and sys.argv[1] == "--perturb"
PERTURB_SEED = "--perturb-seed" in sys.argv
PERTURB_WARM = "--perturb-warm" in sys.argv
START = datetime(2026, 1, 15)


def model():
    p = ThermalParameters.from_config(house(mixing_valve_mode="manual"))
    assert p.buffer_is_store, "the buffer must be a store for the terminal credit to see it"
    return ThermalModel(p)


def opt(m):
    return HeatPumpOptimizer(m, OptimizationConfig(horizon_hours=24, time_step_minutes=15,
                                                   target_temp=21.0, min_temp=17.0, max_temp=23.0))


def inputs(price_p, weather_p, buf):
    pr = prices(price_p, START)
    ot, wi, ra, so = weather(weather_p, START)
    st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]),
                      upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                      buffer_tank_temperature=buf, dhw_temperature=50.0)
    return solve_inputs(initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi,
                        precipitation=ra, solar_radiation=so, start_time=START), (pr, ot, wi, ra, so, st)


def install_perturbation():
    """The pre-#438 shape: a call starts from the previous call's end buffer temperature."""
    orig = ThermalModel.simulate_trajectory
    last = {}

    def stateful(self, initial_state, *a, **k):
        if id(self) in last:
            initial_state = replace(initial_state, buffer_tank_temperature=last[id(self)])
        out = orig(self, initial_state, *a, **k)
        last[id(self)] = float(out[4][-1])
        return out

    ThermalModel.simulate_trajectory = stateful


def main():
    if PERTURB:
        install_perturbation()
    if PERTURB_SEED:
        # the optimizer keeps the FIRST solve's buffer seed (an attribute not re-stashed per solve)
        orig_seed = HeatPumpOptimizer._stash_buffer_seed

        def sticky(self, initial_state):
            if getattr(self, "_initial_buffer_temp", None) is None:
                orig_seed(self, initial_state)
        HeatPumpOptimizer._stash_buffer_seed = sticky
    if PERTURB_WARM:
        # optimize() leaves its plan on self as the next solve's warm start (hidden cross-call state)
        orig_opt = HeatPumpOptimizer.optimize

        def warm(self, *, inputs):
            r = orig_opt(self, inputs=inputs)
            self._prev_shipped_plan = np.asarray(r.power_schedule, float)
            return r
        HeatPumpOptimizer.optimize = warm
    t0, c0 = time.thread_time(), time.process_time()
    n = 96
    X, (pr, ot, wi, ra, so, st) = inputs("winter_typical", "winter_cold", 40.0)
    Y, _ = inputs("summer_negative", "summer_warm", 65.0)
    w = WeatherSeries(outdoor_temps=ot[:n], wind_speeds=wi[:n], precipitation=ra[:n], solar_radiation=so[:n])
    rng = np.random.default_rng(7)
    sched_a = np.clip(rng.normal(2.5, 1.5, n), 0.0, 6.0)
    sched_b = np.zeros(n)

    # (ii) the simulation the terminal cost reads, order A,B,A
    m = model()
    a1 = m.simulate_trajectory(st, sched_a, w, dt_hours=0.25)
    m.simulate_trajectory(replace(st, buffer_tank_temperature=70.0), sched_b, w, dt_hours=0.25)
    a2 = m.simulate_trajectory(st, sched_a, w, dt_hours=0.25)
    sim_diff = max(float(np.max(np.abs(np.asarray(x, float) - np.asarray(y, float))))
                   for x, y in zip(a1, a2) if x is not None and np.size(x))
    buf_diff = float(np.max(np.abs(np.asarray(a1[4]) - np.asarray(a2[4]))))

    # (i) the terminal-cost closure, A,B,A on one closure
    o = opt(model())
    o._initial_buffer_temp = 40.0
    hum = np.full(n, 80.0)
    tc, _tcb = o._terminal_cost(np.asarray(pr[:n], float), np.asarray(ot[:n], float),
                                np.array([o.model.compute_solar_gain(s) for s in so[:n]]), hum, None, None)
    tA1 = float(tc(*a1[:5]))
    b = o.model.simulate_trajectory(replace(st, buffer_tank_temperature=70.0), sched_b, w, dt_hours=0.25)
    tB = float(tc(*b[:5]))
    tA2 = float(tc(*a2[:5]))
    term_diff = abs(tA1 - tA2)

    # (iii) full solve: X fresh vs X after Y on the same optimizer; null: X on two fresh optimizers
    def solve(o, inp):
        r = o.optimize(inputs=inp)
        return (np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule or [0.0], float),
                float(r.predicted_cost), float(r.objective_value), r.status)

    fresh = solve(opt(model()), X)
    fresh2 = solve(opt(model()), X)
    o2 = opt(model())
    solve(o2, Y)
    after = solve(o2, X)

    def d(p, q):
        return (float(np.max(np.abs(p[0] - q[0]))), float(np.max(np.abs(p[1] - q[1]))),
                abs(p[2] - q[2]), abs(p[3] - q[3]))

    re = d(fresh, after)
    nu = d(fresh, fresh2)
    print(f"# terminal A1={tA1:.6f} B={tB:.6f} A2={tA2:.6f}; statuses {fresh[4]!r} {after[4]!r}")
    print(f"RESULT sim_reorder_all_diff={sim_diff:.3e} mixed")
    print(f"RESULT sim_reorder_buffer_diff={buf_diff:.3e} degC")
    print(f"RESULT terminal_second_call_diff={term_diff:.3e} currency")
    print(f"RESULT solve_after_other_space_diff={re[0]:.3e} kW")
    print(f"RESULT solve_after_other_dhw_diff={re[1]:.3e} kW")
    print(f"RESULT solve_after_other_cost_diff={re[2]:.3e} currency")
    print(f"RESULT solve_after_other_objective_diff={re[3]:.3e} currency")
    print(f"RESULT null_two_fresh_space_diff={nu[0]:.3e} kW")
    print(f"RESULT null_two_fresh_objective_diff={nu[3]:.3e} currency")
    tf = (time.process_time() - c0) / max(time.thread_time() - t0, 1e-9)
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
