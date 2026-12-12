"""Reviewer's probe (rev-4179): clamped caps x priced second source (#4202, merged into this head)."""
import sys, dataclasses
import numpy as np
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import golden as G
from profiles import solve_inputs
from heatpump_optimizer import optimizer as om
PMIN, PMAX = 3.0, 3.5
def solve(cap, src_cost, src_cap=2.0):
    sc = G.make(dhw=True, weather_profile="winter_cold", config_overrides={"buffer_tank_volume": 0.0},
                opt_overrides={"clamp_planned_levels": True},
                param_overrides={"min_electrical_power": PMIN, "max_electrical_power": PMAX})
    n = len(sc["prices"])
    caps = None if cap is None else np.full(n, cap)
    si = solve_inputs(initial_state=sc["state"], prices=sc["prices"], outdoor_temps=sc["outdoor"],
        wind_speeds=sc["wind"], precipitation=sc["rain"], solar_radiation=sc["solar"],
        start_time=G.START, power_caps_extra=caps)
    if src_cost is not None:
        fc = dataclasses.replace(si.forecast, second_source=om.SecondSource(capacity_kw=np.full(n, src_cap), design_spread_k=5.0),
                                 source_cost=np.full(n, src_cost))
        si = dataclasses.replace(si, forecast=fc)
    res = sc["optimizer"].optimize(inputs=si)
    sp = np.asarray(res.power_schedule, float); dh = np.asarray(res.dhw_power_schedule or np.zeros_like(sp), float)
    tot = sp + dh; cv = np.full(n, np.inf) if caps is None else caps
    return dict(over=int(np.sum(tot > cv + 1e-3)), sub=int(np.sum((tot > 1e-6) & (tot < PMIN - 1e-3))),
                breach=res.predictive_info.get("power_cap_breach_c"),
                src_kwh=None if res.source_kw_schedule is None else round(float(np.sum(res.source_kw_schedule)) * 0.25, 2))
for name, cap, cost in [("X2 cap2.1 priced-src 0.10", 2.1, 0.10), ("X2 cap2.1 priced-src 2.0", 2.1, 2.0),
                        ("X2-null no-cap priced-src 0.10", None, 0.10), ("C0 cap2.1 no-src", 2.1, None)]:
    print("RESULT", name, solve(cap, cost))
