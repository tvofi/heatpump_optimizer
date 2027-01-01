"""Which kinds of house the held level can reach: minutes of a 3 h closed loop (tests/plants.py) with one, per kind.

    PYTHONPATH=tests/hastub:tests:custom_components python3 null_houses.py      from the root of a tree with sketch.patch
"""
import math
import plants
from heatpump_optimizer import power_loop, solve_record
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import ThermalParameters
from heatpump_optimizer import draw_range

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
hub, draw = ThermalParameters(), draw_range.DrawRange()
band = solve_record.solve_band(draw, hub, {}, 0.0)
print("none held:", solve_record.band_fields(band), solve_record.level_fields(band), "| 3.0 kW held:",
      (lambda b: (solve_record.band_fields(b), solve_record.level_fields(b), b.as_dict()["planned_min_kw"]))(solve_record.solve_band(draw, hub, {}, 0.0, 3.0)))
