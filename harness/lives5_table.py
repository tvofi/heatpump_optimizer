"""lives5_table.py: out/lives beside each other, v1135 (its production code is main's at dfbf802919) and head; the early review's own runs of main are read where this box ran none."""
import json, glob, os
H = os.path.dirname(os.path.abspath(__file__)); R = {}
for d in (H + "/../../early/out/lives", H + "/../out/lives"):
    for f in glob.glob(d + "/*.json"):
        try: r = json.loads(open(f).read())
        except ValueError: continue
        if d.startswith(H + "/../../early") and r["tree"] != "main": continue
        R[r["house"], r["day"], r["seed"], {"main": "v1135"}.get(r["tree"], r["tree"])] = r
print("| house | C | seed | tree | net money | kWh a day | K h tap under 45 | K h under 20 day / 19.5 night | rooms | over 23 C K h | store most | starts | cpu s |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for k in sorted(R, key=lambda k: (k[0], int(k[1]), k[2], k[3])):
    r = R[k]; print(f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {r['net']:.2f} | {r['kwh']/4:.1f} | {r['tap_kh']:.2f} | {r['day_under20_kh']} / {r['night_under195_kh']} | {r['room_min']}-{r['room_max']}, mean {r['room_mean']} | {r['over_kh']:.2f} | {r['store_max']} | {r['starts']:.0f} | {r['cpu']:.0f} |")
