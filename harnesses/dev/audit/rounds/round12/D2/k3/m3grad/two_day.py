"""M3 terminal-credit, consequence probe: two-day realised money with the plan's own end state carried over.

Metric (one line): per golden scenario, C1 + C2 where C1 = the plan's predicted_cost and C2 = the
predicted_cost of a continuation solve over the scenario's NEXT horizon (golden.make at 2x hours,
second half) started from the plan's end state (room/slab/zones/buffer/dhw/wood); plus each day's
minimum room temperature and degree-hours below min_temp (comfort must not be bought with it).
Arms: baseline vs --perturb-solarcap (optimizer.slab_settlement_cap deducts the horizon's mean solar
gain, kW, the ``solar_gains`` _terminal_cost receives, as hold_demand_kw does for the buffer survival).
Instrumented: HeatPumpOptimizer._terminal_cost -> _settlement_caps -> slab_settlement_cap.

Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3grad/two_day.py [--perturb-solarcap] [scenario ...]
          (default: shoulder shoulder_two_zone cool_rainy_summer mild_windy_rain winter_single_no_dhw flat_prices)
Expected: values reported per arm; the null control is the winter cells, where mean solar ~0.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674   Machine: shared Linux sandbox (x86_64)
Count key: production OptimizationResult.predicted_cost and room trajectories.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys
import time
from dataclasses import replace
from datetime import timedelta
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
from unittest import mock

import numpy as np

import golden
from heatpump_optimizer import optimizer as O

SOLARCAP = "--perturb-solarcap" in sys.argv
argv = [a for a in sys.argv[1:] if not a.startswith("--")]
names = argv or ["shoulder", "shoulder_two_zone", "cool_rainy_summer", "mild_windy_rain",
                 "winter_single_no_dhw", "flat_prices"]
STASH = {"solar": 0.0}
ORIG_SSC = O.slab_settlement_cap
ORIG_TC = O.HeatPumpOptimizer._terminal_cost


def patches():
    orig_ssc = O.slab_settlement_cap
    orig_tc = O.HeatPumpOptimizer._terminal_cost

    def ssc(params, target, out_mean, room_heat_kw=None):
        sol = STASH["solar"]
        if sol > 0.0:
            a, b = (0.0, 0.0) if room_heat_kw is None else room_heat_kw
            room_heat_kw = (a, b + sol)
        return orig_ssc(params, target, out_mean, room_heat_kw)

    def tc(self, prices, outdoor_temps, solar_gains=None, *a, **k):
        STASH["solar"] = float(np.mean(solar_gains)) if solar_gains is not None and len(solar_gains) else 0.0
        return orig_tc(self, prices, outdoor_temps, solar_gains, *a, **k)

    return [mock.patch.object(O, "slab_settlement_cap", ssc),
            mock.patch.object(O.HeatPumpOptimizer, "_terminal_cost", tc)]


def last(a, d):
    return float(a[-1]) if a else d


def comfort(res, tmin, dt):
    room = np.asarray(res.room_temp_trajectory, float)
    return float(room.min()), float(np.sum(np.maximum(0.0, tmin - room[1:])) * dt)


def main():
    if SOLARCAP:
        for p in patches():
            p.start()
    t0 = time.process_time(); tt0 = time.thread_time()
    tot = {}
    for name in names:
        rec = []
        orig = O.HeatPumpOptimizer.optimize

        def wo(self, *, inputs):
            r = orig(self, inputs=inputs)
            rec.append((self, inputs, r))
            return r
        with mock.patch.object(O.HeatPumpOptimizer, "optimize", wo):
            golden.capture(name, golden.SCENARIOS[name])
        opt, inputs, r1 = rec[0]
        spec = golden.SCENARIOS[name]
        n = len(inputs.forecast.prices); hours = spec.get("hours", 24)
        b2 = golden.make(**{**spec, "hours": 2 * hours})
        nxt = dict(prices=b2["prices"][n:2 * n], outdoor_temps=b2["outdoor"][n:2 * n],
                   wind_speeds=b2["wind"][n:2 * n], precipitation=b2["rain"][n:2 * n],
                   solar_radiation=b2["solar"][n:2 * n])
        st0 = inputs.state
        e = dict(room_temperature=last(r1.room_temp_trajectory, st0.room_temperature),
                 slab_temperature=last(r1.slab_temp_trajectory, st0.slab_temperature),
                 upper_floor_temperature=last(r1.upper_temp_trajectory, st0.upper_floor_temperature),
                 lower_floor_temperature=last(r1.lower_temp_trajectory, st0.lower_floor_temperature),
                 buffer_tank_temperature=last(r1.buffer_temp_trajectory, st0.buffer_tank_temperature),
                 dhw_temperature=last(r1.dhw_temp_trajectory, st0.dhw_temperature))
        if r1.wood_temp_trajectory:
            e["wood_tank_temperature"] = last(r1.wood_temp_trajectory, st0.wood_tank_temperature)
        st = replace(st0, **e, outdoor_temperature=float(nxt["outdoor_temps"][0]))
        inp = replace(inputs, state=st, forecast=replace(inputs.forecast, **nxt),
                      start_time=inputs.start_time + timedelta(hours=hours) if inputs.start_time else None)
        targs = []
        cur_tc = O.HeatPumpOptimizer._terminal_cost

        def grab(self, *a, **k):
            targs.append((a, k))
            return cur_tc(self, *a, **k)
        with mock.patch.object(O.HeatPumpOptimizer, "_terminal_cost", grab):
            r2 = O.HeatPumpOptimizer.optimize(opt, inputs=inp)
        # day-2 end state valued by the UNPATCHED production terminal closure, so both arms'
        # leftover heat is priced alike: adjusted = C1 + C2 + T_base(end of day 2)
        with mock.patch.object(O, "slab_settlement_cap", ORIG_SSC):
            a, k = targs[0]
            clo = ORIG_TC(opt, *a, **k)[0]
        one = lambda v: np.array([v])
        T2 = float(clo(one(last(r2.room_temp_trajectory, 0)), one(last(r2.slab_temp_trajectory, 0)),
                       one(last(r2.upper_temp_trajectory, last(r2.room_temp_trajectory, 0))),
                       one(last(r2.lower_temp_trajectory, last(r2.room_temp_trajectory, 0))),
                       one(last(r2.buffer_temp_trajectory, 0))))
        tmin = opt.config.min_temp; dt = opt.config.dt_hours
        m1, dh1 = comfort(r1, tmin, dt); m2, dh2 = comfort(r2, tmin, dt)
        c = float(r1.predicted_cost) + float(r2.predicted_cost)
        tot[name] = (c, c + T2 / opt.config.price_weight)
        print(f"CELL {name} C1={r1.predicted_cost:.4f} C2={r2.predicted_cost:.4f} C1+C2={c:.4f} "
              f"T2_base={T2:.4f} adjusted={c + T2 / opt.config.price_weight:.4f} end2_slab={last(r2.slab_temp_trajectory,0):.3f} end2_room={last(r2.room_temp_trajectory,0):.3f} "
              f"end_slab={e['slab_temperature']:.3f} end_room={e['room_temperature']:.3f} "
              f"min_room1={m1:.3f} min_room2={m2:.3f} Kh_below1={dh1:.4f} Kh_below2={dh2:.4f} solar_mean_kw={STASH['solar']:.3f}")
    for k, v in tot.items():
        print(f"RESULT two_day_cost[{k}]={v[0]:.4f} currency")
        print(f"RESULT two_day_cost_adjusted[{k}]={v[1]:.4f} currency")
    print(f"RESULT solarcap={int(SOLARCAP)}")
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-tt0,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [l for l in open('/proc/vmstat') if l.startswith('pswpin')][0].split()[1]
    except Exception:
        sw = "na"
    print(f"RESULT swapins={sw}")


main()
