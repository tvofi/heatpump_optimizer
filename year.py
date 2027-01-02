"""What is left of the yearly gain under each rule. The designer's own gain rows (J and discomfort less today's, two days, by mean outdoor temperature;
out/gain-limits.out and gainwarm.out) laid over the days of ten Stockholm years; straight lines between his temperatures, nothing at 15 C and over.
A day is 'cold' for a limit when its lowest hour is under it. Run: year.py <gain-limits.out> <gainwarm.out> <weather.json>"""
import json, sys
import numpy as np
G = {}; ARM = ("75eq", "75lin", "25eq", "25eq half", "25lin", "25lin half", "25quick", "proven", "unproven half")
for f in sys.argv[1:3]:
    for l in open(f):
        for tag in ("  J  ", ):
            if tag in l and not l.startswith("room"):
                room, out = l[:20].strip(), int(l[20:25]); v = [float(x) for x in l.split(" J ")[1].split()]
                G[room, out] = v
T = sorted({o for _, o in G}); ROOMS = list(dict.fromkeys(r for r, _ in G)); print("rooms", ROOMS, "temperatures", T)
X = np.array([np.nan if v is None else v for v in json.load(open(sys.argv[3]))["hourly"]["temperature_2m"]]); X = X[~np.isnan(X)]; D = X[:len(X) // 24 * 24].reshape(-1, 24); mean, low = D.mean(1), D.min(1); yrs = len(D) / 365.25
def val(room, i): return np.interp(mean, T + [15], [G[room, t][i] for t in T] + [0.]) / 2          # per day
def total(rooms, warm, cold, limit):
    """warm: arm at and over the limit, cold: arm under it (None: today's valve, open)."""
    a = sum(val(r, 1 + ARM.index(warm)) for r in rooms); b = 0 * a if cold is None else sum(val(r, 1 + ARM.index(cold)) for r in rooms)
    return np.where(low >= limit, a, b).sum() / yrs
five = [r for r in ROOMS if r != "sun, inner room"]
for name, rooms in (("five kinds of room", five), ("the room with 1/3 of the loss", ["sun, inner room"])) + tuple((r, [r]) for r in five):
    base = sum(val(r, 0) for r in rooms).sum() / yrs; print(f"\n{name}: today {base:.0f} a year; gain in % of it")
    for t, cases in (("equal percentage", (("as designed: 25 %, half under -5", "25eq", "25eq half", -5), ("25 %, no limit", "25eq", "25eq", -99), ("25 %, open under -5", "25eq", None, -5), ("25 %, open under 2", "25eq", None, 2), ("25 %, open under 5", "25eq", None, 5), ("25 %, 75 % under -5", "25eq", "75eq", -5), ("25 %, 75 % under 5", "25eq", "75eq", 5), ("75 % always", "75eq", "75eq", -99))),
                     ("linear", (("as designed", "25lin", "25lin half", -5), ("25 %, no limit", "25lin", "25lin", -99), ("25 %, open under -5", "25lin", None, -5), ("25 %, open under 2", "25lin", None, 2), ("25 %, open under 5", "25lin", None, 5), ("25 %, 75 % under -5", "25lin", "75lin", -5), ("25 %, 75 % under 5", "25lin", "75lin", 5), ("75 % always", "75lin", "75lin", -99))),
                     ("open or shut", (("as designed: half always", "unproven half", "unproven half", -99), ("shut, open under -5", "unproven half", None, -5), ("shut, open under 2", "unproven half", None, 2), ("shut, open under 5", "unproven half", None, 5), ("shut, open under 8", "unproven half", None, 8), ("proven, no limit", "proven", "proven", -99)))):
        print(f"  {t:17s}" + "; ".join(f"{n} {100 * total(rooms, w, c, l) / base:+.1f}" for n, w, c, l in cases))
