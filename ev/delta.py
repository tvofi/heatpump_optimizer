import json, sys
a, b = (json.load(open(p))  for p in sys.argv[1:3])
def v(r, k):
    x = r["values"].get(k)
    return None if x is None or x == "None" else float.fromhex(x)
moved = [n for n in b if a[n]["values"] != b[n]["values"]]
print(f"{len(b)} scenarios, moved {len(moved)}")
for n in moved:
    p = max((abs(float.fromhex(a[n]["values"][k]) - float.fromhex(x)) for k, x in b[n]["values"].items()
             if k.startswith(("result.power_schedule", "result.heating_schedule", "result.space_power")) and "0x" in x and k in a[n]["values"]), default=0.0)
    o0, o1 = v(a[n], "result.objective_value"), v(b[n], "result.objective_value")
    c0, c1 = v(a[n], "result.predicted_cost"), v(b[n], "result.predicted_cost")
    print(f"{n}: objective {o0:.6f} -> {o1:.6f} ({100*(o1-o0)/abs(o0):+.3f} %), predicted_cost {c0} -> {c1}, max power move {p:.3f} kW, values differing {sum(a[n]['values'].get(k)!=x for k,x in b[n]['values'].items())}")
