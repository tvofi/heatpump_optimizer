"""worth.jsonl -> worth.txt: what taking one sensor away costs, a month, over the same house with every sensor."""
import json, sys
R = [json.loads(l) for l in open(sys.argv[1])]
K = ["indoor", "power", "dhw", "outdoor", "floor_return", "buffer", "lower", "power~"]
by = {}
for r in R: by.setdefault((r["truth"], r["house"]), {})[r["have"]] = r
print("Extra a month over the same house with every sensor, SEK; in brackets the lowest room, and the tank where hot water is the loss.\n"
      "power: a pump that learns nothing without a meter; power~: one that does.\n")
print(f"{'truth':8}{'house':14}{'all':>7} " + "".join(f"{k:>20}" for k in K))
for (t, h), d in by.items():
    if "all" not in d: continue
    a = d["all"]; line = f"{t:8}{h:14}{a['sek']:7.0f} "
    for k in K:
        x = d.get("-" + k)
        if x is None: line += f"{'-':>20}"; continue
        note = f"{x['tank']:.0f} C tank" if k in ("dhw",) else f"{x['low']:.1f} C"
        line += f"{x['sek'] - a['sek']:>+9.0f} ({note})".rjust(20)
    print(line + f"   all: {a['low']:.1f} C")
