"""V2 own harness for D2-k3-2 (terminal credit), independent of terminal_credit.py.

Metric (one line): stored-heat shortfall at the 24 h boundary,
    gap_kwh_th = S(plan48 at step n) - S(plan24 at its end, step n)
where plan24 is the production 24 h solve (closed by _terminal_cost) and plan48 is the
production 48 h solve over the same first 24 h of prices/weather and the next 24 h
(the 24 h boundary sits mid-horizon, so no terminal heuristic prices it), and
S = HeatPumpOptimizer._stored_thermal_energy (uncapped, building + buffer per the branch).
A terminal cost that values end heat at its continuation value reads gap ~0;
one that undervalues it reads gap > 0 (the 24 h plan ends emptier than the 48 h plan
chooses to be at the same instant). Also reported: room/slab at step n in both plans,
and the 25th-percentile refill price vs the price-weighted mean of the 48 h plan's
day-2 draw (what the continuation actually paid per kWh_el).
--perturb: optimizer._REFILL_PRICE_QUANTILE 0.25 -> 1.0.
Run (repo root): PYTHONPATH=tests/hastub python3 SCR/own/D2-k3-2.py [--perturb] [scenario ...]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import contextlib
from dataclasses import replace
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
import numpy as np
import golden
from heatpump_optimizer import optimizer as O

PERTURB = "--perturb" in sys.argv
names = [a for a in sys.argv[1:] if not a.startswith("--")] or [
    "winter_single_no_dhw", "building_preset", "flat_prices", "wide_band"]


def solve(name, spec):
    cap = {}
    real = O.HeatPumpOptimizer.optimize

    def spy(self, *, inputs):
        r = real(self, inputs=inputs)
        cap.setdefault("first", (self, inputs, r))
        return r
    with mock.patch.object(O.HeatPumpOptimizer, "optimize", spy):
        golden.capture(name, spec)
    return cap["first"]


def S(opt, st0, res, j):
    st = replace(st0, room_temperature=float(res.room_temp_trajectory[j]),
                 slab_temperature=float(res.slab_temp_trajectory[j]))
    if res.upper_temp_trajectory:
        st = replace(st, upper_floor_temperature=float(res.upper_temp_trajectory[j]),
                     lower_floor_temperature=float(res.lower_temp_trajectory[j]))
    if res.buffer_temp_trajectory:
        st = replace(st, buffer_tank_temperature=float(res.buffer_temp_trajectory[j]))
    return opt._stored_thermal_energy(st)


Q = float(os.environ.get("Q", "1.0"))  # perturbed quantile; default 1.0 (the finder's perturbation)
ctx = mock.patch.object(O, "_REFILL_PRICE_QUANTILE", Q) if PERTURB else contextlib.nullcontext()
gaps = {}
with ctx:
    for name in names:
        spec = golden.SCENARIOS[name]
        hours = spec.get("hours", 24)
        o24, i24, r24 = solve(name, spec)
        o48, i48, r48 = solve(name, {**spec, "hours": 2 * hours})
        n = len(r24.power_schedule)
        same = np.allclose(np.asarray(r48.prices[:n]), np.asarray(r24.prices)) and \
            np.allclose(np.asarray(r48.outdoor_temps[:n]), np.asarray(r24.outdoor_temps))
        s24, s48 = S(o24, i24.state, r24, n), S(o48, i48.state, r48, n)
        p48 = np.asarray(r48.prices, float)
        tot48 = np.asarray(r48.power_schedule, float) + (np.asarray(r48.dhw_power_schedule, float) if r48.dhw_power_schedule else 0.0)
        d2 = tot48[n:]
        pw = float(np.sum(p48[n:] * d2) / max(np.sum(d2), 1e-9))
        q25 = float(np.percentile(p48[n:], 25))
        gaps[name] = s48 - s24
        print(f"CELL {name} same_day1_inputs={same} S48(n)={s48:.3f} S24(end)={s24:.3f} gap_kwh_th={s48 - s24:+.3f} "
              f"room48={r48.room_temp_trajectory[n]:.3f} room24={r24.room_temp_trajectory[n]:.3f} "
              f"slab48={r48.slab_temp_trajectory[n]:.3f} slab24={r24.slab_temp_trajectory[n]:.3f} "
              f"day2_q25={q25:.4f} day2_drawweighted_price={pw:.4f} ratio_q25_over_paid={q25 / pw if pw else float('nan'):.3f}")
print("RESULT perturb=%d " % PERTURB + " ".join(f"gap[{k}]={v:+.3f}" for k, v in gaps.items()))
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
