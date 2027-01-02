"""A plan on a level that lands in the middle of a step: what the pump is asked for in the rest of it (solve_lead.held_kw, landed)."""
import dataclasses, sys
from datetime import timedelta
from types import SimpleNamespace
sys.path.insert(0, "dev/audit/harnesses")
import numpy as np
import r13_power_loop as h
import r13_power_loop_solve as s
from heatpump_optimizer import solve_lead
Base, LEAD, SEEN = h.HeatPumpOptimizer, {}, []
class Opt(Base):
    def optimize(self, inputs):
        lim = inputs.limits
        if LEAD:
            force = SimpleNamespace(timestamps=[h.START + timedelta(minutes=15 * k) for k in range(8)], power_schedule=[LEAD["kw"]] * 8,
                                    dhw_power_schedule=[0.0] * 8, duty_floor_kw=None)
            held = solve_lead.held_kw(lim, force, h.START, np.array([LEAD["over"]]))
            lim = dataclasses.replace(lim, held_kw=held)
            inputs = dataclasses.replace(inputs, limits=lim)
        r = super().optimize(inputs=inputs)
        got = solve_lead.landed(r, lim, self)
        SEEN.append((None if lim.held_kw is None else lim.held_kw[:, 0].round(2).tolist(), [round(float(x), 2) for x in r.power_schedule[:5]], round(float(got.power_schedule[0]), 2)))
        return r
h.HeatPumpOptimizer = Opt
TS = h.ThermalState
ROOM = {}
h.ThermalState = lambda **k: TS(**{**k, **{n: ROOM["c"] for n in ("room_temperature", "upper_floor_temperature", "lower_floor_temperature")}, "slab_temperature": ROOM["c"] + 1.0})
for house, ROOM["c"] in [(a.split(":")[0], float(a.split(":")[1])) for a in sys.argv[1:]]:
    for arm, kw, over in (("rule", 0.6, 0.4),):
        LEAD.clear()
        if kw is not None:
            LEAD.update(kw=kw, over=over)
        r = s.solve(house, arm, None)
        held, plan, rest = SEEN[-1]
        print(f"{house:10s} room {ROOM["c"]} {arm:5s} level {r['level']} lead {held}: booked {plan}, the running step lands at {rest} kW  [{r['seconds']:.1f} s]", flush=True)
