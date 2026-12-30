"""Random stores through the hot-water planner of the tree in cwd (one build each, no space solve).
usage: stores.py <seed> <count> > rows ; compare with stores.py cmp <before> <after>"""
import sys, os, json
sys.path[:0] = [os.path.abspath(p) for p in ("tests", "tests/hastub", "custom_components")]
import numpy as np
if sys.argv[1] == "cmp":
    a, b = ([json.loads(l) for l in open(f)] for f in sys.argv[2:4])
    kinds = {}
    for x, y in zip(a, b):
        assert x["house"] == y["house"]
        k = kinds.setdefault(x["house"]["kind"], dict(n=0, missed_before=0, missed_after=0, K_before=0.0, K_after=0.0, worse=0, moved=0, moved_no_miss=0, walked_before=0, walked_after=0, cost_before=0.0, cost_after=0.0))
        k["n"] += 1; k["missed_before"] += x["gap"] > 0; k["missed_after"] += y["gap"] > 0
        k["K_before"] += x["gap"]; k["K_after"] += y["gap"]; k["worse"] += y["gap"] > x["gap"] + 1e-6
        m = x["plan"] != y["plan"]; k["moved"] += m; k["moved_no_miss"] += m and x["gap"] == 0
        k["walked_before"] += x["walked"]; k["walked_after"] += y["walked"]
        k["cost_before"] += x["cost"]; k["cost_after"] += y["cost"]
        if y["gap"] > x["gap"] + 1e-6: print("WORSE", x["house"], round(x["gap"], 3), round(y["gap"], 3))
    for k, v in sorted(kinds.items()): print(k, {q: round(w, 2) if isinstance(w, float) else int(w) for q, w in v.items()})
    sys.exit()
from dataclasses import replace
from datetime import datetime
import plant_cells as pc
from profiles import solve_inputs
from heatpump_optimizer import optimizer as om, dhw_planner as dp, work
from heatpump_optimizer.thermal_model import ThermalModel


class Stop(BaseException):
    """Raised with the first build: the space solve is not wanted."""


walked, met, real = [0], [], dp.DhwPlanner._build_dhw_requirements
meter = next(c for c in vars(work).values() if isinstance(c, type) and "walked" in vars(c))
count = meter.walked
meter.walked = lambda self, steps: (walked.__setitem__(0, walked[0] + steps), count(self, steps))[1]


def build(self, h, **k):
    walked[0] = 0
    met.append((self, h, real(self, h, **k), walked[0]))
    raise Stop


dp.DhwPlanner._build_dhw_requirements = build
rng = np.random.default_rng(int(sys.argv[1]))
kinds = ["pump outlet 55 C", "pump outlet 55 C, combi"]
for i in range(int(sys.argv[2])):
    kind, outlet = kinds[i % 2], [None, None, 55.0, 60.0][rng.integers(4)]
    vol, setp = float(rng.choice([80, 120, 150, 200, 300, 500])), float(rng.choice([45, 48, 50, 52, 55, 58]))
    start, out = float(rng.uniform(35, 58)), float(rng.uniform(-15, 12))
    low, high, cheap = float(rng.uniform(0.05, 1.0)), float(rng.uniform(1.0, 6.0)), int(rng.integers(4, 40))
    hyst, start_price = [None, None, 3.0, 5.0][rng.integers(4)], float(rng.choice([0.0, 0.0, 0.5]))
    pmin, pmax, n = float(rng.choice([0.5, 1.0, 1.5])), float(rng.choice([4.0, 6.0, 9.0])), int(rng.choice([48, 96]))
    noise = rng.uniform(0.0, 0.3, n)
    p = pc.cell_plant(kind, dhw_enabled=True, pump_max_outlet_c=outlet, dhw_tank_volume=vol, dhw_setpoint=setp, min_electrical_power=pmin, max_electrical_power=pmax)
    s = replace(pc.cell_state(start), dhw_start_hysteresis_k=hyst)
    opt = om.HeatPumpOptimizer(ThermalModel(p), om.OptimizationConfig(horizon_hours=n // 4, time_step_minutes=15, cycling_cost=start_price))
    z = np.zeros(n)
    try:
        opt.optimize(inputs=solve_inputs(initial_state=s, prices=np.where(np.arange(n) % 48 < cheap, low, high) + noise, outdoor_temps=np.full(n, out),
                     wind_speeds=z, precipitation=z, solar_radiation=z, start_time=datetime(2026, 1, 15, int(rng.integers(24)))))
    except Stop:
        pass
    planner, h, (plan, req), steps = met.pop()
    temps = planner._dhw_plan_temps(plan.schedule, h.initial_state.dhw_temperature, h.outdoor_temps, plan.draw_rates, h.dt, h.humidity)
    gap = float(np.sum(np.maximum(0.0, dp.owed_gaps(req, temps))))
    print(json.dumps(dict(house=dict(kind=("combi" if i % 2 else "tank") + (", outlet limit" if outlet else ""), i=i, vol=vol, setp=setp, start=round(start, 1), hyst=hyst, start_price=start_price, pmin=pmin, pmax=pmax, outlet=outlet, n=n),
          gap=gap, walked=steps, cost=float(np.sum(h.prices * plan.schedule) * h.dt), top=float(temps.max()), plan=np.asarray(plan.schedule).round(9).tolist())))
