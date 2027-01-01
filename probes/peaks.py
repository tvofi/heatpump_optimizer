"""A capacity tariff that bills several peaks: what the shipped plan costs by the exact bill.

usage: peaks.py <tree> [quick]
One line per house: the exact bill (energy and peak), the objective with the exact peak in place of the surrogate,
the surrogate's own reading of the shipped plan's peak, K h under the floor, evaluations and CPU.
"""
import os, sys, time
for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[n] = "1"
tree = sys.argv[1]
for p in ("tests/hastub", "tests", "custom_components"):
    sys.path.insert(0, os.path.join(tree, p))
import logging
logging.disable(logging.CRITICAL)
from datetime import datetime, timezone
import numpy as np
from heatpump_optimizer import optimizer as om, tariff, thermal_model as tm
from profiles import prices, solve_inputs, weather

START = datetime(2026, 1, 15, tzinfo=timezone.utc)
quick = len(sys.argv) > 2
real = om._scoped_minimize


def solve(steps, minutes, count, distinct, price_kw, threshold, two, dhw, load, day):
    evals = []

    def counted(*a, **k):
        res = real(*a, **k)
        evals.append(int(res.nfev))
        return res
    om._scoped_minimize = counted
    params = tm.ThermalParameters.from_config({"two_zone_mode": "on" if two else "off", "dhw_enabled": dhw, "mixing_valve_mode": "none"})
    out, wind, rain, sun = (np.resize(np.asarray(x, dtype=float)[::minutes // 15], steps) for x in weather(day, START))
    price = np.resize(np.asarray(prices("winter_typical", START), dtype=float)[::minutes // 15], steps)
    base = {"flat": np.full(steps, 0.5), "spike": np.where(np.arange(steps) * minutes // 60 % 24 == 18, 6.0, 0.4),
            "twin": np.where(np.isin(np.arange(steps) * minutes // 60 % 24, (7, 18)), 4.0, 0.4)}[load]
    opt = om.HeatPumpOptimizer(tm.ThermalModel(params), om.OptimizationConfig(
        horizon_hours=steps * minutes // 60, time_step_minutes=minutes, target_temp=21.0, min_temp=19.0, max_temp=23.0,
        peak_price_per_kw=price_kw, peak_threshold_kw=threshold, peak_count=count, peak_distinct_days=distinct, baseline_load_kw=base))
    began = time.process_time()
    res = opt.optimize(inputs=solve_inputs(
        initial_state=tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                                      outdoor_temperature=float(out[0]), dhw_temperature=50.0),
        prices=price, outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun, start_time=START))
    cpu = time.process_time() - began
    drawn = np.asarray(res.power_schedule, dtype=float) + (np.asarray(res.dhw_power_schedule, dtype=float) if res.dhw_power_schedule else 0.0)
    bill = opt._peak_billing(steps, minutes / 60.0, START)
    exact = float(tariff.peak_cost(drawn, base, bill))
    soft = float(tariff.peak_cost_batch(drawn[None], base, bill)[0])
    room = np.asarray(res.room_temp_trajectory, dtype=float)
    return (res.predicted_cost + exact, res.objective_value - soft + exact, exact, soft,
            float(np.maximum(0.0, 19.0 - room).sum() * minutes / 60.0), sum(evals), cpu)


if __name__ == "__main__":
    for steps, minutes in (((48, 30),) if quick else ((48, 30), (96, 30))):
        for two, dhw in ((False, False), (False, True), (True, False), (True, True)):
            for day in ("winter_cold", "shoulder") if not quick else ("winter_cold",):
                for load in ("flat", "spike", "twin"):
                    for count, distinct in ((3, False), (5, False), (2, False), (3, True)):
                        for price_kw, threshold in ((60.0, 2.0),):
                            try:
                                cost, obj, exact, soft, cold, e, cpu = solve(steps, minutes, count, distinct, price_kw, threshold, two, dhw, load, day)
                                print(f"{steps}x{minutes} two={int(two)} dhw={int(dhw)} {day} {load} k={count} days={int(distinct)}: bill {cost:.4f} objective {obj:.4f} "
                                      f"peak {exact:.4f} read {soft:.4f} under {cold:.3f} evals {e} cpu {cpu:.2f}", flush=True)
                            except Exception as err:  # noqa: BLE001 - both trees are compared on it
                                print(f"{steps}x{minutes} two={int(two)} dhw={int(dhw)} {day} {load} k={count} days={int(distinct)}: {type(err).__name__} {err}", flush=True)
