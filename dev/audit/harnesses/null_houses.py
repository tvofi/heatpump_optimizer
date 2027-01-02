"""Which kinds of house the held level can reach: minutes of a 3 h closed loop (tests/plants.py) with one, per kind; then what a solve takes up.

    PYTHONPATH=tests/hastub:tests:custom_components python3 null_houses.py      from the root of a tree with sketch.patch
"""
import math
import plants
import numpy as np
from heatpump_optimizer import optimizer, power_loop, solve_record
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import ThermalParameters, partload_factor

plants.__dict__.setdefault("math", math)
pa, Base = plants._fb_pa, plants._FbCoord
SEEN, OVER = [], {}


class Coord(Base):
    def __init__(self, **k):
        super().__init__(**{**k, **{a: b for a, b in OVER.items() if a in ("power_entity", "unit")}})
        extra = {a: b for a, b in OVER.items() if a not in ("power_entity", "unit")}
        if extra:
            self._config = EntryConfig.from_mapping({**dict(self._config), **extra})


plants._FbCoord = Coord
arbitrate = pa._arbitrate


async def watched(c, held, inp, duty, now):
    out = await arbitrate(c, held, inp, duty, now)
    SEEN.append(held.loop.held_kw(now))
    return out
pa._arbitrate = watched
LOW = dict(plan=0.5, load=6.0, kw=3.0, stop_k=8.0)
KINDS = {
    "whole degrees, no hysteresis read": ({}, dict(hyst=False)),
    "half degrees, no hysteresis read": ({}, dict(hyst=False, step=0.5, sensor=0.1)),
    "whole degrees, start hysteresis 2 K read": ({}, dict(hyst=True)),
    "tenths": ({}, dict(hyst=False, step=0.1, sensor=0.1)),
    "the option off": ({}, dict(hyst=False, flat=True)),
    "no power meter": (dict(power_entity=False), dict(hyst=False)),
    "room set-point": (dict(unit="indoor"), dict(hyst=False)),
}
for name, (over, case) in KINDS.items():
    OVER.clear(), OVER.update(over), SEEN.clear()
    plants._sc_loop(**{**LOW, **case})
    print(f"{name}: {sum(v is not None for v in SEEN)} of {len(SEEN)} passes hold a level")

house, plan = ThermalParameters(cop_partload_derate=0.2), optimizer.OptimizationConfig()
WRITES = {"compressor_freq_entity": "number.hz", "freq_control_mode": "control"}
night = np.where(np.arange(96) % 96 < 24, 2.9, 99.0)
for name, held, entry, caps in (
    ("none held", None, {}, None), ("3.0 kW held, no limit", 3.0, {}, None), ("3.0 kW held, the plan writes the frequency", 3.0, WRITES, None),
    ("3.0 kW held, a limit of 3.0 all day", 3.0, {}, np.full(96, 3.0)), ("3.0 kW held, a limit of 2.99 all day", 3.0, {}, np.full(96, 2.99)),
    ("3.0 kW held, a limit of 2.9 from midnight to six", 3.0, {}, night), ("3.0 kW held, a limit of 2.9 in one step", 3.0, {}, np.r_[2.9, np.full(95, 99.0)]),
    ("0.4 kW held, under the pump's own minimum", 0.4, {}, None), ("9.0 kW held, over its maximum", 9.0, {}, None),
):
    level = solve_record.run_level(held, entry, house, caps)
    config, params = solve_record.on_level(plan, house, level)
    same = [float(a) == float(b) for a, b in (
        (partload_factor(house, 3.5), partload_factor(params, 3.5)),
        (optimizer._power_fraction(3.5, house), optimizer._power_fraction(3.5, params)))]
    print(f"{name}: level {level}, lowest booked {params.min_electrical_power}, whole runs {config.clamp_planned_levels}, "
          f"the same objects {config is plan and params is house}, efficiency and displacement at 3.5 kW unchanged {all(same)}")
print("held for", power_loop.HELD_AFTER)
