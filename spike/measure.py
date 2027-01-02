"""Prototype measurements of R13-LOOK-BACK, server side. Run from the tree with both patches applied:
PYTHONPATH=tests/hastub:tests:custom_components python spike/measure.py <day record's measure.py> <folder for the answers>"""
import json, sys, time
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace
from zoneinfo import ZoneInfo

source = open(sys.argv[1]).read().split('print("== the record against')[0]  # its houses and its two-day run
# Emit real optimizer action modes (matching optimizer.py) instead of "optimizing",
# and do not synthesize DHW draws on houses with dhw_enabled=False.
source = source.replace(
    'dhw = (k * minutes // 15) % 24 in (4, 5)',
    'dhw = bool(cfg.get("dhw_enabled", True)) and (k * minutes // 15) % 24 in (4, 5)',
).replace(
    '"mode": "optimizing"',
    '"mode": ("pre_heat" if kw and price(t) < 0.7 else "normal" if kw else "hot_water" if dhw else "idle")',
)
exec(compile(source, "record_houses", "exec"))
from heatpump_optimizer import accuracy, look_back as lb, plan_rows
OUT = sys.argv[2]
STOCKHOLM = ZoneInfo("Europe/Stockholm")
dt.DEFAULT_TIME_ZONE = STOCKHOLM


def ask(c, rec, day, **kw):
    p = c.thermal_params
    return lb.day_of(rec.ring, day, every=kw.pop("every", 2), two_zone=kw.pop("two_zone", p.two_floors), hot_water=kw.pop("hot_water", bool(p.dhw_enabled)), **kw)


def near(a, b, tol):
    return abs((a or 0.0) - (b or 0.0)) <= tol


print("== the day's totals against the ledger's running totals, two days from a local midnight")
start = datetime(2026, 12, 1, tzinfo=STOCKHOLM).astimezone(timezone.utc)
worst = [0.0, 0.0, 0.0, 0]
for name in HOUSES:
    for minutes in (10, 30, 120):
        c, rec, run = house(name, minutes, start=start)
        days = [ask(c, rec, date(2026, 12, d)) for d in (1, 2)]
        led = c._energy_totals
        newest = [(dr.NONE if (v := rec.ring.cells[k][rec.ring.last % dr.QUARTERS]) == dr.NONE else v / dr.COLUMNS[k][0]) for k in ("space", "dhw", "cost")]  # the open quarter, which no answer holds yet
        kwh = sum((d["totals"]["space"] or 0) + (d["totals"]["dhw"] or 0) for d in days)
        cost = sum(d["totals"]["cost"] or 0 for d in days) + newest[2]
        rows_open = newest[0] + newest[1]
        kwh += rows_open
        ran = [d["totals"]["ran_s"] for d in days]
        rows = sum(r["space_power"] for d in days for r in d["space"]) / 4 + sum(r["dhw_power"] for d in days for r in d["dhw"]) / 4 + rows_open
        worst = [max(worst[0], abs(kwh - led["total_energy_kwh"])), max(worst[1], abs(cost - led.get("total_cost", 0.0))), max(worst[2], abs(rows - kwh)), worst[3] + 1]
        if minutes == 30:
            t = days[0]["totals"]
            print(f"{name:28s} kWh {kwh:7.3f}/{led['total_energy_kwh']:7.3f} cost {cost:7.3f}/{led.get('total_cost', 0.0):7.3f} ran {ran} of {run} "
                  f"metered {t['metered_h']} known {t['known_h']} of {t['of_h']} dhw rows {len(days[0]['dhw'])} modes {sorted({r['mode'] for r in days[0]['runs']})}")
        if minutes == 30:
            json.dump(days[1], open(f"{OUT}/house_{name.replace(chr(32), chr(95)).replace(chr(44), str())}.json", "w"))
print("largest difference over", worst[3], "runs: kWh", round(worst[0], 4), "cost", round(worst[1], 4), "; kWh summed from the rows' two decimals", round(worst[2], 3))

print("== rows are the plan's rows")
c, rec, _ = house("meter, one zone, hot water", 30, start=start)
d = ask(c, rec, date(2026, 12, 1))
n = 3
h = {"t": ["x"] * n, "price": [1.0] * n, "price_known": [True] * n, "outdoor": [0.0] * n, "space_power": [1.0] * n, "dhw_power": [1.0] * n, "room": [1.0] * n,
     "upper": [1.0] * n, "lower": [1.0] * n, "dhw_temp": [1.0] * n, "dhw_temp_lo": [1.0] * n, "dhw_temp_hi": [1.0] * n, "space_reason": ["a"] * n,
     "dhw_reason": ["a"] * n, "pv_surplus": [0.0] * n, "space_heat_price": [0.0] * n, "dhw_heat_price": [0.0] * n}
print("no key of its own but 'partial', space", {k for r in d["space"] for k in r} - set(plan_rows.space_forecast(h)[0]), "hot water", {k for r in d["dhw"] for k in r} - set(plan_rows.dhw_forecast(h)[0]))

print("== clock changes")
for first, label in ((date(2026, 10, 24), "October"), (date(2027, 3, 27), "March")):
    s = datetime(first.year, first.month, first.day, tzinfo=STOCKHOLM).astimezone(timezone.utc)
    c, rec, _ = house("meter, one zone, hot water", 30, start=s, days=3)
    d = ask(c, rec, first + timedelta(days=1))
    times = [r["t"] for r in d["space"]]
    print(label, "rows", len(times), "of_h", d["totals"]["of_h"], "known_h", d["totals"]["known_h"], "start", d["start"], "end", d["end"], "each once", len(set(times)) == len(times), "in order", times == sorted(times))
    json.dump(d, open(f"{OUT}/change_{label}.json", "w"))

print("== days with no data, and a part")
c, rec, _ = house("meter, one zone, hot water", 30, start=start + timedelta(hours=9, minutes=20), days=1)
for day, what in ((date(2026, 11, 20), "before the record"), (date(2026, 12, 1), "from 09:20 on"), (date(2026, 12, 9), "not come yet")):
    d = ask(c, rec, day)
    print(f"{what:20s} rows {len(d['space'])} runs {len(d['runs'])} totals", d["totals"], "first row", d["space"][0]["t"] if d["space"] else None)
    json.dump(d, open(f"{OUT}/{what.replace(' ', '_').replace(':', '')}.json", "w"))
print("a zero where nothing is known:", any(v == 0 for v in (ask(c, rec, date(2026, 11, 20))["totals"][k] for k in ("space", "dhw", "cost", "ran_s"))))

print("== a hole of three hours in the middle")
c, rec, _ = house("meter, one zone, hot water", 30, start=start, days=1)
q0 = int(start.timestamp()) // 900
for q in range(q0 + 40, q0 + 52):
    rec.ring.cells["lap"][q % dr.QUARTERS] = dr.NONE
d = ask(c, rec, date(2026, 12, 1))
hole = d["space"][40:52]
print("rows", len(d["space"]), "the twelve without energy, price or run", len(hole) == 12 and all(r[k] is None for r in hole for k in ("space_power", "price", "ran_s")), "and, after the reading that closed the quarter before, without a temperature", all(r.get(k) is None for r in hole[1:] for k in ("room", "outdoor")), "the row before and after not", all(d["space"][i]["space_power"] is not None for i in (39, 52)), "known_h", d["totals"]["known_h"], "runs over it", [r for r in d["runs"] if r["start"] < hole[6]["t"] < r["end"]])
json.dump(d, open(f"{OUT}/hole.json", "w"))

print("== fifteen days in a ring of fourteen")
c, rec, _ = house("meter, one zone, hot water", 30, start=start, days=14.6)
json.dump({str(date(2026, 11, 28) + timedelta(days=k)): ask(c, rec, date(2026, 11, 28) + timedelta(days=k)) for k in range(20)}, open(f"{OUT}/fortnight.json", "w"))
for k in (0, 1, 2, 14, 15):
    d = ask(c, rec, date(2026, 12, 1) + timedelta(days=k))
    print("day", k + 1, "rows", len(d["space"]), "known_h", d["totals"]["known_h"], "first", d["first"], "through", d["through"])

print("== what the answer weighs and costs")
print("the plan's memo is left alone:", plan_rows.space_forecast(h) is not None, (lambda a, b: a == b and len(a) == n)(plan_rows.space_forecast(h), (ask(c, rec, date(2026, 12, 10)), plan_rows.space_forecast(h))[1]))
d = ask(c, rec, date(2026, 12, 10))
cols = {name: lb.cells(rec.ring, name, range(rec.ring.last - 95, rec.ring.last + 1)) for name in dr.COLUMNS}
spent = []
for _ in range(41):
    s = time.process_time(); ask(c, rec, date(2026, 12, 10)); spent.append(time.process_time() - s)
text = json.dumps(d, separators=(",", ":"))
import zlib
print("as rows", len(text), "bytes, packed", len(zlib.compress(text.encode())), "; as columns", len(json.dumps(cols, separators=(",", ":"))), "; ms", round(sorted(spent)[20] * 1e3, 2), "largest", round(max(spent) * 1e3, 2))

print("== yesterday's replay beside the day: one interval, one cost")
c, rec, _ = house("solar cells, fee", 30, start=start, days=2)
promise = {"start": start.isoformat(), "step_minutes": 15, "room": [21.0] * 97, "cost": [0.0] * 97}
m = accuracy.measured_since(c._accuracy.samples, start, promise)
d = ask(c, rec, date(2026, 12, 1))
print("replay", m["cost"][-1], "over", m["hours"], "h; day", d["totals"]["cost"], "over", d["totals"]["priced_h"], "h; room", m["room"][10], [r.get("room") for r in d["space"][20:24]])

print("== who ran, where the house can tell")
for on, mode, space, dhw in ((None, "pre_heat", 0.5, 0.0), (None, "off", 0.0, 0.0), (0, "pre_heat", 0.5, 0.0), (420, "pre_heat", 0.5, 0.0), (420, "off", 0.4, 0.0), (420, "idle", 0.1, 0.4), (0, None, None, None)):
    print(on, mode, space, dhw, "->", lb._ran(on, mode, space, dhw))

print("== zone groups from the rooms' record")
from heatpump_optimizer.room_history import History
t0 = int(start.timestamp()) // 60
hist = History(times=[t0 + 30 * k for k in range(4)], rooms={"a": {"t": [2100, 2110, None, 2130]}, "b": {"t": [1900, None, None, 1950]}})
groups = [SimpleNamespace(group_id="up", rooms=("a", "b")), SimpleNamespace(group_id="down", rooms=("c",))]
print(lb.zone_rows(hist, groups, range(q0, q0 + 10)))

print("== a house without hot water, and one with no source of irradiance")
none = {}
exec(compile(source.replace('dhw = bool(cfg.get("dhw_enabled", True)) and (k * minutes // 15) % 24 in (4, 5)', "dhw = False"), "no_hot_water", "exec"), none)
for name in ("no hot water", "two floors, buffer, valve"):
    c, rec, _ = none["house"](name, 30, start=start, days=1)
    c._dhw = None
    d = ask(c, rec, date(2026, 12, 1))
    print(f"{name:28s} dhw rows {len(d['dhw'])} total {d['totals']['dhw']} upper/lower", {(r.get("upper") is not None, r.get("lower") is not None) for r in d["space"]}, "sun", len(d["sun"]), {r["ghi"] for r in d["sun"]})
    json.dump(d, open(f"{OUT}/plain_{name.split(',')[0].replace(' ', '_')}.json", "w"))

print("== extra preview fixtures: partial_meter, zone_groups, fi_long_date")
c_pm, rec_pm, _ = house("meter, one zone, hot water", 30, start=start, days=1)
q0_pm = int(start.timestamp()) // 900
for q in range(q0_pm + 48, q0_pm + 96):
    rec_pm.ring.cells["metered"][q % dr.QUARTERS] = 0
d_pm = ask(c_pm, rec_pm, date(2026, 12, 1))
json.dump(d_pm, open(f"{OUT}/partial_meter.json", "w"))
print("partial_meter metered_h", d_pm["totals"]["metered_h"], "known_h", d_pm["totals"]["known_h"])

from heatpump_optimizer.room_history import History as _ZoneHist
c_zg, rec_zg, _ = house("meter, one zone, hot water", 30, start=start, days=1)
t0_zg = int(start.timestamp()) // 60
zh = _ZoneHist(
    times=[t0_zg + 30 * k for k in range(48)],
    rooms={
        "up_bed": {"t": [round((20.4 + 0.6 * math.sin(k / 7)) * 100) for k in range(48)]},
        "down_living": {"t": [round((21.6 + 0.4 * math.cos(k / 6)) * 100) for k in range(48)]},
    },
)
zgroups = [SimpleNamespace(group_id="up", rooms=("up_bed",)), SimpleNamespace(group_id="down", rooms=("down_living",))]
d_zg = ask(c_zg, rec_zg, date(2026, 12, 1), history=zh, groups=zgroups)
json.dump(d_zg, open(f"{OUT}/zone_groups.json", "w"))
print("zone_groups keys", sorted(d_zg["zones"]), "len", {k: len(v) for k, v in d_zg["zones"].items()})

fi_start = datetime(2026, 3, 11, tzinfo=STOCKHOLM).astimezone(timezone.utc)
c_fi, rec_fi, _ = house("meter, one zone, hot water", 30, start=fi_start, days=1)
d_fi = ask(c_fi, rec_fi, date(2026, 3, 11))
json.dump(d_fi, open(f"{OUT}/fi_long_date.json", "w"))
print("fi_long_date", d_fi["day"], "rows", len(d_fi["space"]))

# Ensure two_floors fixture actually sets thermal_params.two_zone_enabled and populates upper/lower.
c_2f, rec_2f, _ = house("two floors, buffer, valve", 30, start=start, days=1)
q0_2f = int(start.timestamp()) // 900
for q in range(q0_2f, q0_2f + 96):
    if rec_2f.ring.has(q):
        i = q - q0_2f
        rec_2f.ring.cells["room"][q % dr.QUARTERS] = round((21.2 + 0.4 * math.sin(i / 8)) * 100)
        rec_2f.ring.cells["lower"][q % dr.QUARTERS] = round((19.7 + 0.3 * math.cos(i / 9)) * 100)
d_2f = ask(c_2f, rec_2f, date(2026, 12, 1), two_zone=True, hot_water=False)
json.dump(d_2f, open(f"{OUT}/two_floors.json", "w"))
print("two_floors upper", sum(r.get("upper") is not None for r in d_2f["space"]), "lower", sum(r.get("lower") is not None for r in d_2f["space"]), "dhw", len(d_2f["dhw"]))

print("== the action itself, one house, its own facts")
import asyncio
import homeassistant.helpers.config_validation as cv
cv.date = date.fromisoformat  # the stub has none; Home Assistant has
from heatpump_optimizer import services
def call(c, **data):
    services._loaded_coordinators = lambda hass, entry=None: [("e1", c)]
    return asyncio.run(services.handle_get_day(None, SimpleNamespace(data=data)))["days"]["e1"]
for name in ("meter, one zone, hot water", "two floors, buffer, valve"):
    c, rec, _ = house(name, 30, start=start, days=2)
    c.integration_version, c.update_interval = "x", timedelta(minutes=30)
    for data, what in (({}, "no sun in the plan"), ({"solar_forecast": [{"t": "x", "ghi": 1.0}]}, "sun in the plan")):
        c.data = data
        a = call(c, day=date(2026, 12, 1))
        same = {k: v for k, v in a.items() if k not in ("version", "sun")} == {k: v for k, v in ask(c, rec, date(2026, 12, 1)).items() if k != "sun"}
        print(f"{name:28s} {what:20s} keys {sorted(a)} as the reader gives it {same} sun {len(a['sun'])} {sorted({r['ghi'] for r in a['sun']}, key=str)[:3]}")
    print("JSON as Home Assistant writes it", len(json.dumps(a)) > 1000)

print("== a temperature that moves: how far the drawn line is from it, in minutes of the curve's own steepest stretch")
from bisect import bisect_left
def line(points, t):
    i = bisect_left(points, (t,))
    if i == 0 or i == len(points):
        return None
    (a, x), (b, y) = points[i - 1], points[i]
    return x + (y - x) * (t - a) / (b - a)
truth = lambda s: 21.0 + 1.5 * math.sin(s / 86400.0 * 2 * math.pi * 3)  # three waves a day
steepest = 1.5 * 2 * math.pi * 3 / 86400.0
for minutes in (10, 15, 30, 60, 120):
    ring = dr.Ring()
    s0 = int(start.timestamp()) - 3 * 3600 + 7 * 60  # a cycle seven minutes past the quarter
    s = s0
    while s < s0 + 30 * 3600:
        end_ = s + minutes * 60
        for q, _ in dr.quarters(s, end_):
            ring.begin(q); ring.put("space", q, 0.1, add=True); ring.put("room", q, truth(end_))
        ring.last = int((end_ - 1) // 900); s = end_
    out = []
    for every in (None, max(1, round(minutes / 15))):
        if every is None:
            pts = [(q * 900, v) for q, v in zip(range(int(start.timestamp()) // 900, ring.last), lb.cells(ring, "room", range(int(start.timestamp()) // 900, ring.last))) if v is not None]
        else:
            pts = [(datetime.fromisoformat(r["t"]).timestamp(), r["room"]) for r in lb.day_of(ring, date(2026, 12, 1), two_zone=False, hot_water=False, every=every)["space"] if r.get("room") is not None]
        errs = [abs(line(pts, t) - truth(t)) for t in range(int(start.timestamp()) + 7200, int(start.timestamp()) + 79200, 300) if line(pts, t) is not None]
        out.append((len(pts), round(max(errs), 2), round(max(errs) / steepest / 60)))
    print(f"interval {minutes:3d} min: as recorded {out[0]}, one reading an interval {out[1]}  (points, K, minutes)")
