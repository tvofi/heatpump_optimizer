"""What the plan's own judges say of a wish: the breach notice under a cap, and the release of a person's own off-slots.

Houses of tests/golden.py moved to start at 16:00. `quiet`: an Off window 18-19 h. `manual`: the person's own plan keeps
the heat off 17-20 h. `+1.5`: a wish of 1.5 degrees until 22:00. `ablation`: judged by the floor the wish raised.
  breach   predictive_info["power_cap_breach_c"], K; the notice and the repair issue come over 0.5 K
  released how many of the person's off-slots the solve gave back "for safety"
Run: PYTHONPATH=tests:tests/hastub python3 wish_judged.py [name,name]
"""
import logging, sys
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
from dataclasses import replace
from datetime import datetime
import numpy as np
logging.disable(logging.CRITICAL)
import golden as G
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.comfort_floor import HOUSE, Asked

START = datetime(2026, 1, 15, 16)
G.START = START
C, FLOOR = O.HeatPumpOptimizer, O.solve_floor
ORIG = C.optimize
TEN = START.replace(hour=22)


def solve(name, kind, wish, ablate):
    box = {}

    def opt(self, *, inputs):
        config, when = self.config, inputs.start_time or START
        n = len(inputs.weather.prices) if hasattr(inputs, "weather") and hasattr(inputs.weather, "prices") else int(round(config.horizon_hours / config.dt_hours))
        hours = START.hour + np.arange(n) * config.dt_hours
        limits = inputs.limits
        if kind == "quiet":
            limits = replace(limits, off_steps=(hours >= 18) & (hours < 19))
        if kind == "manual":
            limits = replace(limits, space_pins=np.where((hours >= 17) & (hours < 20), 0.0, np.nan))
        if wish:
            now = config.get_comfort_temp(when.hour + when.minute / 60.0, when)
            self.config = replace(config, asked={HOUSE: Asked(now + 1.5, TEN.replace(tzinfo=when.tzinfo))})
        try:
            r = ORIG(self, inputs=replace(inputs, limits=limits))
        finally:
            self.config = config
        room = np.asarray(r.lower_temp_trajectory or r.room_temp_trajectory, float)[1:n + 1]
        box.update(breach=(r.predictive_info or {}).get("power_cap_breach_c"), released=len(r.manual_released_space or ()),
                   room=float(room[(hours >= 19) & (hours < 22)].mean()))
        return r

    def held(*args):
        floor, raise_ = FLOOR(*args)
        return floor, raise_._replace(unasked=floor)

    C.optimize, O.solve_floor = opt, held if ablate else FLOOR
    try:
        G.capture(name, G.SCENARIOS[name])
    except (SystemExit, Exception) as e:
        box.setdefault("err", repr(e)[:160])
    finally:
        C.optimize, O.solve_floor = ORIG, FLOOR
    return box


for name in (sys.argv[1] if len(sys.argv) > 1 else "winter_single_no_dhw,shoulder_two_zone,capacity_curve").split(","):
    for kind in ("-", "quiet", "manual"):
        for label, wish, ablate in (("no wish", False, False), ("+1.5", True, False), ("+1.5, ablation", True, True)):
            print(f"{name:24s} {kind:7s} {label:15s}", solve(name, kind, wish, ablate), flush=True)
