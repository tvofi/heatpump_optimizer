"""read.py DIR: one line per solve, then its rounds and the heat bought per 3 hours."""
import glob, json, sys
for f in sorted(glob.glob(sys.argv[1] + "/*.jsonl")):
    for l in open(f):
        r = json.loads(l)
        s, d, b = r["a_power_schedule"], r["a_dhw_power_schedule"], r["a_buffer_temp_trajectory"]
        hot = [k for k, x in enumerate(d) if x > 1e-6]
        print(r["tree"], r["house"], "work", r["work"], "nudge", r.get("nudge"), "cpu", r["cpu"], "obj", r["obj"], "cost", r["cost"], "miss", r["miss"], "late", r["late"], "evals", r["evals"],
              "last charge", hot[-1] if hot else None, "of", len(s), "bought kWh", round((sum(s) + sum(d)) / 4, 2), "last 3 h kWh", round((sum(s[-12:]) + sum(d[-12:])) / 4, 2),
              "store end C", b[-1], "store min C", min(b), "end content against 55 C kWh", r["store_kwh"], "cost with the tank settled", r["settled_tank"], "with tank, slab and house", r["settled"])
        for t in r["trace"]:
            print("     ", *t)
        print("     space", [round(sum(s[k:k + 12]) / 4, 1) for k in range(0, len(s), 12)], "hot water", [round(sum(d[k:k + 12]) / 4, 1) for k in range(0, len(d), 12)])
