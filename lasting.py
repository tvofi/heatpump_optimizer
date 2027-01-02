"""Can the page say what a position costs in the long run without a solve: lasting.py POSLIVED.jsonl

`reference_day` (a thermostat on a steady day, no solve) differenced between tried and present settings, at the price the present
plan pays; beside the page's first-day figure and the lived one. `half`: the first two solved days' mean, `second`: the second day."""
from money import *
from heatpump_optimizer import price_tiles

by = {}
for r in map(json.loads, open(sys.argv[1])):
    by.setdefault(r["house"], {})[r["at"]] = r
err = {k: [] for k in ("page", "reference", "second")}
for h, v in by.items():
    o, i = job(h)
    now = o.optimize(inputs=i)
    paid = price_tiles.realised_price(now, o.config.dt_hours)
    base = o.reference_day(i)[1]
    for name, low in (("warmest", 20.0), ("cheapest", 18.0)):
        o2, i2 = job(h, {"min_temperature": low, "comfort_temp_night": low + 0.5})
        kwh = o2.reference_day(i2)[1] - base
        r = v[name]
        got = dict(page=r["page"], reference=kwh * paid, second=r["spend"][1] - v["own"]["spend"][1])
        for k, x in got.items():
            err[k].append((abs(x - r["lived"]) / v["own"]["spend"][0] * 100, x * r["lived"] < 0 and abs(r["lived"]) > 0.03 * v["own"]["spend"][0]))
        print(h[:1], name, "lived %+.2f" % r["lived"], {k: round(x, 2) for k, x in got.items()}, "kWh %+.1f of %.1f" % (kwh, base))
for k, e in err.items():
    print(k, "error, % of the day: median", round(float(np.median([x for x, _ in e])), 1), "worst", round(max(x for x, _ in e), 1), "wrong way", sum(w for _, w in e))
