"""runs.py NAME: every stretch of Heating in a hot-water step outside the hold, per tree, and hot-water stretches by length."""
import glob, itertools, json, sys
for n in sys.argv[1:]:
    for t in ("v12", "base", "head"):
        try: rows = json.load(open(f"hw_{t}_{n}.json"))
        except Exception: continue
        out = []
        for k, g in itertools.groupby(rows, key=lambda r: r[1] == "dhw" and r[2] == "Heating" and not r[5]):
            g = list(g)
            if k: out.append((g[0][0][3:], len(g), round(sum(r[4] for r in g) / 60, 2)))
        ch = [(g[0][0][3:], len(g)) for k, g in ((k, list(g)) for k, g in itertools.groupby(rows, key=lambda r: r[2] == "DHW (Hot Water)" and r[4] > 0)) if k]
        ht = [len(list(g)) for k, g in itertools.groupby(rows, key=lambda r: r[2]) if k == "Heating"]
        print(n, t, "heating there:", sum(x[1] for x in out), "min", round(sum(x[2] for x in out), 2), "kWh; longer than 1:", [x for x in out if x[1] > 1][:12], "| charges", len(ch), "under 6 min:", [x for x in ch if x[1] < 6][:12], "| heating modes under 10 min", sum(x < 10 for x in ht), "of", len(ht))
