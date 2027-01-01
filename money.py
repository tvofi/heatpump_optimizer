"""Which money a tried setting may show: money.py OUT.jsonl <letters> [days]

Each setting's first day as the page would solve it, then the same day lived over and over, each from where the last plan
ended. The mean of the last two days is what the setting costs once the house has got used to it: no heat borrowed or lent.
First-day answers compared, all against the present settings' first day:
  spend   : what the plans buy
  today   : spend plus each plan's own `deferred_energy_cost`, whose reference is a thermostat on that plan's own settings
  between : spend plus what the tried plan's end holds less than the present plan's end, `_deferred_energy_cost(now, tried)`,
            one reference for both; caps "now" (heat above today's use is worth nothing) or none"""
import json
import os
import sys

sys.path.insert(0, os.environ["STUDY"])
from dataclasses import replace

from wlib import *
from asks import ASKS, change
from heatpump_optimizer import optimizer as om

FIELDS = {"room_temperature": "room_temp_trajectory", "slab_temperature": "slab_temp_trajectory", "upper_floor_temperature": "upper_temp_trajectory",
          "lower_floor_temperature": "lower_temp_trajectory", "upper_slab_temperature": "upper_slab_temp_trajectory", "dhw_temperature": "dhw_temp_trajectory",
          "buffer_tank_temperature": "buffer_temp_trajectory", "wood_tank_temperature": "wood_temp_trajectory"}


def end(start, r):
    new = {}
    for f, t in FIELDS.items():
        xs = getattr(r, t, None)
        if xs is not None and len(xs) and hasattr(start, f):
            new[f] = float(xs[-1])
    return replace(start, **new)


def lived(j, days):
    o, i = pickle.loads(pickle.dumps(j))
    spend, first, at = [], None, i.state
    for _ in range(days):
        r = o.optimize(inputs=replace(i, state=at))
        at = end(at, r)
        spend.append(r.predicted_cost)
        first = first or (r, at)
    return o, i, first, spend


if __name__ == "__main__":
    f, days = open(sys.argv[1], "a"), int(sys.argv[3]) if len(sys.argv) > 3 else 5
    for letter in sys.argv[2]:
        h = next(x for x in HOUSES if x.startswith(letter))
        cfg = HOUSES[h]["cfg"]
        o, i, (now, now_end), spend0 = lived(job(h), days)
        fc = i.forecast
        caps = o._settlement_caps(np.asarray(fc.outdoor_temps, float), humidity=fc.humidity)
        water = bool(o.model.params.dhw_enabled)
        if water:
            caps = {**caps, "dhw": float(o.model.params.dhw_tank_setpoint)}
        for a in ASKS:
            ch = change(cfg, a)
            if ("water" in a and "dhw_tank_volume" not in cfg) or refused(h, ch):
                continue
            _o, _i, (r, r_end), spend = lived(job(h, ch), days)
            raw = r.predicted_cost - now.predicted_cost
            held = {k: o._deferred_energy_cost(now_end, r_end, np.asarray(fc.prices, float), np.asarray(fc.outdoor_temps, float), include_dhw=water, caps=c, humidity=fc.humidity)
                    for k, c in (("capped", caps), ("bare", None))}
            row = dict(house=h, ask=a, day=round(now.predicted_cost, 2), lived=round(float(np.mean(spend[-2:]) - np.mean(spend0[-2:])), 2), drift=round(float(spend[-1] - spend[-2]), 2), spend=round(raw, 2),
                       today=round(raw + r.deferred_energy_cost - now.deferred_energy_cost, 2), between=round(raw + held["capped"], 2), bare=round(raw + held["bare"], 2))
            f.write(json.dumps(row) + "\n")
            f.flush()
            print(row, flush=True)
