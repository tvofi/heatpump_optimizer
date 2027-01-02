import sys, json
W = sys.path[0]
sys.argv = [sys.argv[0], "."]
exec(open(W + "/mk.py").read().split("a = q(")[0])
r = ring(q("2027-01-11T00:00"), q("2027-01-13T23:45"))
d = {k: lb.day_of(r, date.fromisoformat(k), two_zone=False, hot_water=True, every=2) for k in ("2027-01-12", "2027-01-13", "2027-01-14")}
json.dump(d, open(W + "/ans/night.json", "w"))
print("the new day:", {k: (len(v) if isinstance(v, list) else v) for k, v in d["2027-01-14"].items() if k in ("day", "first", "through", "space", "runs")})
