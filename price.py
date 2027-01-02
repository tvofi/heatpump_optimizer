"""At which price the heat a tried plan leaves out is counted: price.py MONEY.jsonl POSLIVED.jsonl

refill: `_refill_price`, the low quarter of the day's prices. paid: what the present plan pays per kWh, `price_tiles.realised_price`.
Each beside what the setting costs once the house has got used to it."""
import json
import statistics as st
import sys
from wlib import *
from heatpump_optimizer import optimizer as om, price_tiles

def table(name, rows):
    q = lambda x, p: sorted(x)[min(len(x) - 1, int(p * len(x)))]
    for w in ("refill", "paid", "lower"):
        e = [abs(r[w] - r["lived"]) / r["day"] * 100 for r in rows]
        moved = [r for r in rows if abs(r["lived"]) >= 0.03 * r["day"]]
        wrong = [f"{r['house'][0]}:{r['ask']} {r[w]:+.2f}/{r['lived']:+.2f}" for r in moved if r[w] * r["lived"] < 0]
        print(f"{name} {w:7s} error % of the day {st.median(e):.1f} {q(e, .9):.1f} {max(e):.1f} mean {st.mean(e):.1f}; n={len(rows)}; moved {len(moved)}, wrong way {wrong}")

money = [json.loads(x) for x in open(sys.argv[1])]
pos, day = [], {}
for r in map(json.loads, open(sys.argv[2])):
    if r["at"] in ("own",):
        day[r["house"]] = r["spend"][0]
    else:
        pos.append(dict(house=r["house"], ask=r["at"], day=day[r["house"]], lived=r["lived"], spend=r["spend_first"], between=r["page"]))
ratio = {}
for h in sorted({r["house"] for r in money + pos}):
    o, i = job(h)
    r = o.optimize(inputs=i)
    p = np.asarray(i.forecast.prices, float)
    f, paid = om._refill_price(p), price_tiles.realised_price(r, o.config.dt_hours)
    ratio[h] = paid / f
    print(h, "refill %.3f paid %.3f mean %.3f min %.3f" % (f, paid, p.mean(), p.min()))
for rows in (money, pos):
    for r in rows:
        k = ratio[r["house"]]
        r["refill"] = r["between"]
        r["paid"] = r["spend"] + (r["between"] - r["spend"]) * k
        r["lower"] = r["spend"] + (r["between"] - r["spend"]) * min(k, 1.0)
table("asks", money)
table("positions", pos)
for r in pos:
    print(r["house"][0], r["ask"], "lived %+.2f refill %+.2f paid %+.2f spend %+.2f" % (r["lived"], r["refill"], r["paid"], r["spend"]))
