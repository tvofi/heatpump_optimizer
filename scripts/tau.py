"""tau.py NAME=weigh.json..: S1's estimate for each arm with stock, by the width of the prior it was fitted under. unit: weight = 3.39 x per cent."""
import json, sys
J = {a.split("=")[0]: json.load(open(a.split("=")[1])) for a in sys.argv[1:]}; f = next(iter(J.values()))
for a, s in f["pin_stock"].items():
    if s: print(f"{a:34}{s:6.0f}", "  ".join(f"sd {t}: b {j['behaviour'][a]['b']:+.2f}, weight {3.39*j['behaviour'][a]['halving_pct']:+.2f} ({3.39*j['behaviour'][a]['halving_ci'][0]:+.2f}, {3.39*j['behaviour'][a]['halving_ci'][1]:+.2f}) p {j['behaviour'][a]['p']}" for t, j in J.items()))
