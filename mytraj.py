"""Fresh houses (seeds from OFFSET), arms: null, house up, first room up, and room 0 lasting beside a short wish of another room (first end asked for)."""
import json, random, sys
sys.argv, args = [sys.argv[0], sys.argv[1], sys.argv[2], "null"], sys.argv[:]
import asyncio, matrix as m, numpy as np
from datetime import timedelta
from heatpump_optimizer import coordinator as cm, thermostat, zone_groups as zg
_w=cm.with_loop
def _rec(*a):
    r=_w(*a); print("   with_loop", [(k,v.value,v.until and v.until.hour) for k,v in r.asked.items()], r.asked_loop); return r
cm.with_loop=_rec
if "nobound" in args: cm.with_loop = lambda config, p, s, o, n: config
i, n = map(int, args[2].split("/")); off, cnt = int(args[3]), int(args[4]); out = {}
for seed in range(off, off + cnt)[i::n]:
    rnd = random.Random(seed); k = rnd.choice((2, 3, 3, 4)); g = []
    for j in range(k):
        day = rnd.choice((20.0, 21.0, 21.0, 22.0)); night = day - rnd.choice((0.0, 1.5, 4.0))
        slab = {} if rnd.random() < 0.7 else dict(emitter_kind="slab", slab_mass_kwh_per_k=rnd.uniform(1.0, 5.0), slab_transfer_kw_per_k=rnd.uniform(0.1, 0.5))
        g.append(zg.ZoneGroupSpec(f"z{j}", f"Room {j}", emitter_share=rnd.uniform(0.15, 1.0), ua_share=rnd.uniform(0.3, 1.0), thermal_mass_kwh_per_k=rnd.uniform(1.0, 5.0),
                                  comfort_min_c=min(night, 17.0), comfort_day_c=day, comfort_night_c=night, comfort_max_c=day + rnd.choice((2.0, 3.0, 4.0)), **slab,
                                  adjacency=((f"z{j-1}", rnd.choice((0.0, 0.03, 0.1))),) if j else ()))
    extra = {"zone_groups": zg.serialize_zone_groups(g)}; by = rnd.choice((1.5, 2.0, 3.0)); got = {}; hold = thermostat.turn
    weak = max(range(k), key=lambda j: g[j].ua_share / g[j].emitter_share)
    async def two(c, v, place, until=None):
        await hold(c, g[weak].comfort_day_c + 2.0, zg.zone_place(f"z{weak}"), until=thermostat.ALWAYS)
        other = (weak + 1) % k
        return await hold(c, g[other].comfort_day_c + 1.0, zg.zone_place(f"z{other}"), until=(m.d.T0 + timedelta(hours=2)).isoformat())
    ARMS = {"null": None, "up": lambda c, v, p, until=None: hold(c, 21.0 + by, p, until=until),
            "weak": lambda c, v, p, until=None: hold(c, g[weak].comfort_day_c + by, zg.zone_place(f"z{weak}"), until=until),
            "always": lambda c, v, p, until=None: hold(c, g[weak].comfort_day_c + 2.0, zg.zone_place(f"z{weak}"), until=thermostat.ALWAYS), "two": two}
    for arm, fn in ARMS.items():
        keep = m.d.run_cell
        def grab(*a, **kw):
            r = keep(*a, **kw); got[arm + "r"] = r[-1][2]._optimization_result; return r
        try:
            thermostat.turn = fn or hold; m.d.run_cell = grab
            res = m.run(extra, "null" if fn is None else "up")
            air = [np.asarray(t, float) for t in got.pop(arm + "r").zone_temps.values()]
            print(arm, "loop", got.get("L"), "\n   ", *["/".join(f"{v:.1f}" for v in t[::8]) for t in air], sep="\n    "); got[arm] = {"over": [float((t > z.comfort_max_c + 0.05).sum() / 4) for t, z in zip(air, g)], "peak": [float(t.max() - z.comfort_max_c) for t, z in zip(air, g)],
                        "peak2h": [float(t[:9].max() - z.comfort_max_c) for t, z in zip(air, g)], "evening": res["evening"], "asked": res["asked"]}
        except Exception as e: got[arm] = {"error": repr(e)[:200]}
        finally: thermostat.turn = hold; m.d.run_cell = keep
    out[seed] = got; print(seed, [a for a in got if "error" in got[a]], flush=True); json.dump(out, open(args[1], "w"))
