"""One limit for every house, and what moves it: cycle length, a wrong floor area. COMMAND: python3 limits.py <folder>"""
import glob
import sys
import numpy as np
from stream import rows, verdicts

L = (.06, .065, .07, .075, .08)
ev = {}
for minutes in (12, 24, 36, 60):
    for f in sorted(glob.glob(sys.argv[1] + "/*.npz")):
        g = np.load(f); g = {k: g[k] for k in g.files}; name = f.split("/")[-1][:-4].replace("_", " ")
        if minutes > 12 and name not in ("true blocks", "light blocks", "fan", "fan light", "true onoff", "light 1 K sensor", "bad 0.15", "bad 0.2", "true blocks tank", "bad .15 blocks tank"):
            continue
        ev[minutes, name] = [rows(g, j, "tank" not in name, minutes) for j in range(40)]
group = lambda n: "fan, good place" if n in ("fan", "fan light") else "other, good place" if n.startswith(("true", "light", "leaky")) or n in ("floor",) else n
for minutes in (12, 24, 36, 60):
    table, of = {}, {}
    for (m, name), houses in ev.items():
        if m != minutes or name in ("moved", "floor bad .2") or "modulate tank" in name:
            continue
        for e in houses:
            of[group(name)] = of.get(group(name), 0) + 1
            for lim in L:
                table.setdefault(group(name), {}).setdefault(lim, 0); table[group(name)][lim] += any(s for _, s in verdicts(e, lim, 24)[0])
    print(f"cycle {minutes} min; houses warned at any moment, by limit {L}")
    for n, t in table.items():
        print(f"   {n:24s} of {of[n]:4d}: " + "  ".join(f"{t[x]:4d}" for x in L))
print("floor area entered 30 % too large (the value judged grows by 1.3), cycle 12:")
for n in ("true blocks", "light blocks", "fan light", "light 1 K sensor", "leaky light"):
    print(f"   {n:24s} " + "  ".join(f"{sum(any(s for _, s in verdicts([(d, u, v * 1.3) for d, u, v in e], x, 24)[0]) for e in ev[12, n]):4d}" for x in L))
