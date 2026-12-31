"""settled2.py LO HI: heat _settled_groups says its circuits get, against the same circuits' own law (bent) at the temperatures it returns, kW. Zero = settled. cwd = tree."""
from rh import *
import collections
from dataclasses import replace
from heatpump_optimizer import emitters as E
lo, hi = int(sys.argv[1]), int(sys.argv[2]); r = collections.defaultdict(list); real = vs._nzone_steady; keep = {}
def steady(*a, **k): x = real(*a, **k); keep["x"] = x; return x
vs._nzone_steady = steady
for t in range(lo, hi):
    rng = np.random.default_rng([31, t]); label, p = house(rng, valves=("manual", "wood"), bent=.8)
    m = tm.ThermalModel(p); s = state(rng, p); out = float(rng.uniform(-15, 8)); c = vs._valve_draw_circuits(m, s, 0., 0., 0.); z = tm.zone_arrays(p.zones) if hasattr(tm, "zone_arrays") else vs.zone_arrays(p.zones)
    for level in (22., 28., 35., 45., 55., 70.):
        try: st, q = vs._settled_groups(m, s, (out, 0., 0., 0.), c, level)
        except ValueError: r["other shape", label.split()[0]].append((0., t, level)); continue
        node = np.asarray(z.node(*keep["x"]), float); w = np.array([min(level, x.top_c) for x in c]); own = sum(float(E.bent(x.ua * max(0., wi - n), max(wi - n, .1), x.bend)) for x, wi, n in zip(c, w, node))
        r["bent" if any(x.bend for x in c) else "straight", label.split(",")[0].split()[0]].append((round(abs(own - q), 6), t, level, round(q, 2)))
for k, v in sorted(r.items()): v.sort(); print(k, "cases", len(v), "median", v[len(v)//2][0], "worst", v[-3:])
