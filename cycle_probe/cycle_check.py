"""cycle_check.py TREE [NAME ...]: does a disinfection cycle that is due complete? The plan is made again every half hour, as the product does, and the
state follows the plan's own walk. A house stops once its store has stood at 59.5 C or more for 20 minutes without a break (the credit under free
disinfection), or after 24 hours. One line a house: hours until 59 C was read (the plain credit) and until the hold was full, the longest hold, the hottest store.
Houses: a combi store with limits 50, 55, 60 and 70 C and a separate tank at 50 and 55, one and two zones, -8 and +6 C. COMPLETED is the hard column."""
import json
import os
import sys

os.chdir(sys.argv[1])
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from datetime import datetime, timedelta  # noqa: E402

import numpy as np  # noqa: E402
from plants import _ct_params  # noqa: E402
from profiles import solve_inputs  # noqa: E402
from heatpump_optimizer import optimizer as O, thermal_model as TM  # noqa: E402

CYCLE = dict(dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_legionella_interval_days=7.0, dhw_combi_legionella_force=True)
prices = np.full(96, 1.5)
prices[:20], prices[64:80] = 0.8, 4.0
houses = [(f"{'combi' if combi else 'separate'} {limit:.0f}, {1 + two} zone{'s' * two}, {air:+.0f} C", dict(combi=combi, dhw_setpoint=limit, two_zone_enabled=two), air)
          for combi, limits in ((True, (50.0, 55.0, 60.0, 70.0)), (False, (50.0, 55.0))) for limit in limits for two in (False, True) for air in (-8.0, 6.0)]
part, of = map(int, os.environ.get("PART", "0/1").split("/"))
for name, kw, air in houses[part::of]:
    if len(sys.argv) > 2 and not any(name.startswith(x) for x in sys.argv[2:]):
        continue
    model = TM.ThermalModel(_ct_params(**{**CYCLE, **kw}))
    st = TM.ThermalState(room_temperature=21.0, slab_temperature=23.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=50.0,
                         dhw_temperature=50.0, outdoor_temperature=air, dhw_hours_since_legionella=160.0)
    read, full, hold, longest, top, solves = None, None, 0, 0, 0.0, 0
    for n in range(int(os.environ.get("PLANS", 48))):
        opt = O.HeatPumpOptimizer(model, O.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0))
        r = opt.optimize(inputs=solve_inputs(
            initial_state=st, prices=np.roll(prices, -2 * n), outdoor_temps=np.full(96, air), wind_speeds=np.zeros(96), precipitation=np.zeros(96),
            solar_radiation=np.zeros(96), start_time=datetime(2026, 1, 15) + timedelta(minutes=30 * n)))
        solves += 1
        # the first half hour of the plan, walked alone so that every store's end state is carried
        TM_w = O.WeatherSeries(outdoor_temps=np.full(2, air), wind_speeds=np.zeros(2), precipitation=np.zeros(2), solar_radiation=np.zeros(2))
        hours = np.array([0.5 * n + 0.25 * i for i in range(2)]) % 24.0
        end = []
        walk = model.simulate_trajectory_with_dhw(st, np.asarray(r.power_schedule[:2], dtype=float), np.asarray(r.dhw_power_schedule[:2], dtype=float), TM_w, step_hours=hours,
                                                  dt_hours=0.25, end_state=end)
        for i, t in enumerate(walk[4][1:]):
            top = max(top, float(t))
            hold = hold + 1 if t >= 59.5 else 0
            longest = max(longest, max(0, hold - 1) * 15)
            at = 0.5 * n + 0.25 * (i + 1)
            read = at if read is None and t >= 59.0 else read
            full = at if full is None and (hold - 1) * 15 >= 20 else full
        if os.environ.get("TRACE"):
            print(n, r.dhw_breach_cost, np.round(walk[4], 2).tolist(), np.round(r.dhw_power_schedule[:4], 2).tolist(), np.round(r.buffer_temp_trajectory[:8], 2).tolist(), np.round(np.asarray(opt._dhw_requirement)[:7], 1).tolist(), flush=True)
        st = end[0]
        st.dhw_hours_since_legionella = 160.0 + 0.5 * (n + 1)
        if full is not None:
            break
    print(json.dumps(dict(house=name, completed=full is not None, read_59_after_h=read, hold_full_after_h=full, longest_hold_min=longest, hottest=round(top, 2), plans=solves)), flush=True)
print("CYCLE END", flush=True)
