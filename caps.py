"""The stored heat counted up to the present settings' caps, or whole: caps.py POSLIVED.jsonl OUT.jsonl <letters>

Each ready position: the page's figure both ways, beside what it costs once the house has got used to it; and the stores at both ends."""
from money import *

truth = {(r["house"], r["at"]): r for r in map(json.loads, open(sys.argv[1]))}
f = open(sys.argv[2], "a")
for letter in sys.argv[3]:
    h = next(x for x in HOUSES if x.startswith(letter))
    o, i, (now, _e), s0 = lived(job(h), 1)
    for name, low in (("warmest", 20.0), ("cheapest", 18.0)):
        _o, _i, (r, _re), s = lived(job(h, {"min_temperature": low, "comfort_temp_night": low + 0.5}), 1)
        capped = o.settled_apart(now, r, i)
        keep = o._settlement_caps
        cap = {k: round(float(v), 1) for k, v in (keep(np.asarray(i.forecast.outdoor_temps, float), float(o.model.params.dhw_tank_setpoint) if o.model.params.dhw_enabled else None, humidity=i.forecast.humidity) or {}).items()}
        o._settlement_caps = lambda *a, **k: None
        whole = o.settled_apart(now, r, i)
        o._settlement_caps = keep
        last = lambda p: {k[:5]: round(float(getattr(p, k)[-1]), 2) for k in ("room_temp_trajectory", "slab_temp_trajectory", "upper_slab_temp_trajectory", "lower_temp_trajectory", "upper_temp_trajectory", "dhw_temp_trajectory", "buffer_temp_trajectory") if getattr(p, k, None) is not None and len(getattr(p, k))}
        row = dict(house=h, at=name, spend=round(s[0] - s0[0], 2), capped=round(capped, 2), uncapped=round(whole, 2), lived=truth[h, name]["lived"], caps=cap, now=last(now), then=last(r))
        f.write(json.dumps(row) + "\n"); f.flush(); print(row, flush=True)
