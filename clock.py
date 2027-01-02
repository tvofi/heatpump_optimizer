import sys, io, contextlib, json
W = sys.path[0]; sys.argv = [sys.argv[0], W + "/ans3"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(W + "/mk.py").read().split("a = q(")[0])
r = ring(q("2026-10-22T22:00"), q("2026-10-26T12:00"))
days = {k: lb.day_of(r, date.fromisoformat(k), two_zone=False, hot_water=True, every=2) for k in ("2026-10-24", "2026-10-25", "2026-10-26")}
json.dump({**days, "2027-01-13": days["2026-10-26"]}, open(W + "/ans3/clock.json", "w"))
print({k: (len(v["space"]), v["totals"]["of_h"], v["totals"]["known_h"]) for k, v in days.items()}, "through", days["2026-10-26"]["through"])
