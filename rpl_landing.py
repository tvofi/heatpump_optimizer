"""solve_lead on a level: the first plan on 3.2 kW lands in the middle of a step; the plan before it asked for less than the pump drew."""
import dataclasses, sys
from datetime import timedelta
from types import SimpleNamespace as N
sys.path.insert(0, "dev/audit/harnesses")
import numpy as np
import r13_power_loop as h
from heatpump_optimizer import solve_lead, solve_record
@dataclasses.dataclass
class R:
    power_schedule: list
    dhw_power_schedule: list
    duty_floor_kw: float
cfg, params = h.build("floor")
config, own = solve_record.on_level(h.solve_config(cfg), params, 3.2)
opt = h.HeatPumpOptimizer(h.ThermalModel(own), config)
for old in (0.6, 1.5, 3.2):
    row = []
    for over in (0.1, 0.2, 0.3, 0.4, 0.5):
        force = N(timestamps=[h.START + timedelta(minutes=15 * k) for k in range(8)], power_schedule=[old] * 8, dhw_power_schedule=[0.0] * 8, duty_floor_kw=None)
        held = solve_lead.held_kw(N(space_pins=None, dhw_pins=None), force, h.START, np.array([over]))
        got = solve_lead.landed(R([3.2] * 8, [0.0] * 8, 3.2), N(held_kw=held, power_caps_extra=None), opt)
        row.append(f"{over:.1f}: {got.power_schedule[0]:.2f}")
    print(f"plan before {old} kW, booked 3.2 in the running step; asked for the rest of it, by the share gone:", ", ".join(row))
# What the loop then writes, for a pump at 3.2 kW with its water at 35 degrees on a whole-degree step, and whether the level stands.
from datetime import datetime, timezone
from heatpump_optimizer import power_loop as pl
from heatpump_optimizer.inputs import SetpointGrid
T = datetime(2026, 1, 15, 8, 0, tzinfo=timezone.utc)
for later in (3.2, 4.93):
    st, draw = pl.LoopState(), 3.2
    for m in range(31):
        now = T + timedelta(minutes=m)
        plan = 0.6 if m < 20 else later
        p = pl.LoopPass(now=now, base_c=36.0, start_c=40.0, water_c=35.0, plan_kw=plan, low_kw=1.0, draw_kw=draw, clear_c=20.0, lowest_c=21.0, least_c=15.0,
                        highs_c=(60.0,), grid=SetpointGrid("C", 1.0, 15.0, 60.0), delivers=True, hyst_k=None, meter_age=timedelta(0), written_c=None)
        out = pl.step(st, p)
        if m >= 20:
            draw += 0.08 * (out - 35.0)  # the closed loop's middle pump: kW per K and minute
    print(f"plan 0.6 for 20 minutes, then {later}: writes {out} at water 35, draws {draw:.2f} kW ten minutes later, level {st.held_kw(now)}")
