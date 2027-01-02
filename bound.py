"""Does the steady bound hold in a moving plan? N houses with groups drawn at random: 2 to 4 rooms, each with its own radiator share, loss, mass,
open wall, night figure and warmest. Per house two plans through the real coordinator: nothing asked, and 1.5 to 3 K more asked of the
house until 22:00. Counts the houses where a room is longer, or warmer, past its own warmest than without the wish.
Run: PYTHONPATH=tests/hastub python3 bound.py OUT.json i/n HOUSES [nobound]"""
import json, random, sys
sys.argv, args = [sys.argv[0], sys.argv[1], sys.argv[2], "null"], sys.argv[:]
import asyncio
import matrix as m
import numpy as np
from heatpump_optimizer import coordinator as cm, thermostat, zone_groups as zg
if "nobound" in args:
    cm.with_loop = lambda config, p, outdoor: config
i, n = map(int, args[2].split("/"))
out = {}
for seed in range(int(args[3]))[i::n]:
    rnd = random.Random(seed); k = rnd.choice((2, 3, 3, 4)); g = []
    for j in range(k):
        day = rnd.choice((20.0, 21.0, 21.0, 22.0)); night = day - rnd.choice((0.0, 1.5, 4.0))
        slab = {} if rnd.random() < 0.7 else dict(emitter_kind="slab", slab_mass_kwh_per_k=rnd.uniform(1.0, 5.0), slab_transfer_kw_per_k=rnd.uniform(0.1, 0.5))
        g.append(zg.ZoneGroupSpec(f"z{j}", f"Room {j}", emitter_share=rnd.uniform(0.15, 1.0), ua_share=rnd.uniform(0.3, 1.0), thermal_mass_kwh_per_k=rnd.uniform(1.0, 5.0),
                                  comfort_min_c=min(night, 17.0), comfort_day_c=day, comfort_night_c=night, comfort_max_c=day + rnd.choice((2.0, 3.0, 4.0)), **slab,
                                  adjacency=((f"z{j-1}", rnd.choice((0.0, 0.03, 0.1))),) if j else ()))
    extra = {"zone_groups": zg.serialize_zone_groups(g)}; by = rnd.choice((1.5, 2.0, 3.0)); got = {}
    hold = thermostat.turn
    try:
        for arm in ("null", "up"):
            thermostat.turn = lambda c, v, place, until=None: hold(c, 21.0 + by, place, until=until)
            keep = m.d.run_cell
            def grab(*a, **kw):
                r = keep(*a, **kw); got[arm + "r"] = r[-1][2]._optimization_result; return r
            m.d.run_cell = grab
            res = m.run(extra, arm); m.d.run_cell = keep
            air = [np.asarray(t, float) for t in got[arm + "r"].zone_temps.values()]
            got[arm] = {"over": [float((t > z.comfort_max_c + 0.05).sum() / 4) for t, z in zip(air, g)], "peak": [float(t.max() - z.comfort_max_c) for t, z in zip(air, g)],
                        "evening": res["evening"], "cost": res["cost"], "asked": res["asked"]}
    except Exception as err:  # noqa: BLE001
        got = {"error": repr(err)}
    finally:
        thermostat.turn = hold; m.d.run_cell = keep
    out[seed] = {k2: v for k2, v in got.items() if not k2.endswith("r") or k2 == "error"}
    print(seed, out[seed].get("error", "ok"), flush=True); json.dump(out, open(args[1], "w"))
