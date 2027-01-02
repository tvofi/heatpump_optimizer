import sys, json
from datetime import date, datetime
from zoneinfo import ZoneInfo
from homeassistant.util import dt
TZ = ZoneInfo("Europe/Stockholm"); dt.DEFAULT_TIME_ZONE = TZ
from heatpump_optimizer import day_record as dr, look_back as lb
OUT = sys.argv[1]
def q(s): return int(datetime.fromisoformat(s).replace(tzinfo=TZ).timestamp()) // 900
def ring(a, last, kw=0.0, mode="idle", why="idle_dearer", on=0):
    r = dr.Ring()
    for k in range(a, last + 1):
        r.begin(k)
        for n, v in (("space", kw / 4), ("dhw", 0.0), ("cost", 0.1), ("price", 1.25), ("metered", 1.0), ("room", 21.0 + (k % 8) / 10), ("outdoor", 1.0), ("tank", 48.0), ("on", on)):
            r.put(n, k, v)
        r.put("mode", k, r.code(mode)); r.put("why_space", k, r.code(why)); r.put("why_dhw", k, r.code("idle"))
    r.last = last
    return r
def days(r, every):
    return {d: lb.day_of(r, date.fromisoformat(d), two_zone=False, hot_water=True, every=every) for d in ("2027-01-12", "2027-01-13")}
a = q("2027-01-11T00:00")
json.dump(days(ring(a, q("2027-01-13T14:00")), 8), open(OUT + "/two_hours.json", "w"))
json.dump(days(ring(a, q("2027-01-13T16:00")), 8), open(OUT + "/two_hours_next.json", "w"))
json.dump(days(ring(a, q("2027-01-13T11:00"), kw=2.0, mode="normal", why="x", on=900), 2), open(OUT + "/outage.json", "w"))
print("-- a quarter that ran 30 s, 5 min, 14 min of 15, held mostly idle")
for on in (30, 300, 840): print(on, lb._ran(on, "idle", 0.01, 0.0))
r = ring(a, q("2027-01-13T14:00"))
real = 0
for h in range(0, 24, 4):  # six runs of 65 min from the full hour; the plan asked 60
    s = q(f"2027-01-12T{h:02d}:00")
    for k in range(5):
        on = 900 if k < 4 else 300
        real += on
        for n, v in (("on", on), ("space", 2.0 * on / 3600)):
            r.cells[n][(s + k) % dr.QUARTERS] = dr.NONE; r.put(n, s + k, v)
        if k < 4:
            r.cells["mode"][(s + k) % dr.QUARTERS] = r.code("normal"); r.cells["why_space"][(s + k) % dr.QUARTERS] = r.code("cheap_hours")
d = lb.day_of(r, date(2027, 1, 12), two_zone=False, hot_water=True, every=1)
ran = [x for x in d["runs"] if x["mode"] in ("normal",)]
mins = lambda x: (datetime.fromisoformat(x["end"]) - datetime.fromisoformat(x["start"])).total_seconds() / 60
print("ran", real / 60, "min; drawn", sum(map(mins, ran)), "min;", [(x["start"][11:16], x["end"][11:16]) for x in ran][:2])
print("the tail quarter's row:", {k: v for k, v in d["space"][4].items() if k in ("t", "space_power", "reason", "ran_s")})
json.dump({"2027-01-12": d}, open(OUT + "/tail.json", "w"))
e = lb.day_of(dr.Ring(), date(2027, 1, 13), two_zone=False, hot_water=True)
print("-- a record that has not been read from disk: first", e["first"], "through", e["through"], "rows", len(e["space"]))
