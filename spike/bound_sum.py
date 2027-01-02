import json, sys
for what, files in (a.split("=") for a in sys.argv[1:]):
    r = {k: v for f in files.split(",") for k, v in json.load(open(f)).items()}; e = [k for k, v in r.items() if "error" in v]
    worse, most, hours, free, gain = [], [], [], 0, []
    for k, v in r.items():
        if "error" in v: continue
        a, b = v["null"], v["up"]
        d = [max(0.0, max(0.0, q) - max(0.0, p)) for p, q in zip(a["peak"], b["peak"])]; h = [max(0.0, y - x) for x, y in zip(a["over"], b["over"])]
        most.append(max(d)); hours.append(max(h)); gain.append(max(y - x for x, y in zip(a["evening"], b["evening"]))); free += max(a["over"]) > 0
        if max(d) > 0.3: worse.append((int(k), round(max(d), 2), max(h)))
    most.sort(); print(f"{what}: {len(most)} houses, {len(e)} errors, {free} past a warmest with nothing asked; a room further past its warmest with the wish by more than 0.05 K in {sum(x > .05 for x in most)}, 0.3 K in {len(worse)}, 1 K in {sum(x > 1 for x in most)}; the most {most[-1]:.2f} K; longer by an hour or more in {sum(x >= 1 for x in hours)}; the warmest-gaining room rises {sorted(gain)[len(gain)//2]:.2f} K in the middle house, by under 0.3 K in {sum(x < .3 for x in gain)}")
    print("   ", sorted(worse, key=lambda x: -x[1])[:8], [v["error"][:80] for v in r.values() if "error" in v][:2])
