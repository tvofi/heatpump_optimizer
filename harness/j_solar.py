"""Judge: D6-s6-05 solar half through optimize(), over PV surplus levels. Metric: kWh told as solar, and the most the surplus can cover.
Run from a tree root with PYTHONPATH=tests/hastub:tests:custom_components"""
import sys, io, contextlib, numpy as np
sys.path.insert(0, sys.argv[1])
with contextlib.redirect_stdout(io.StringIO()):
    import h_narr as H
for lvl in (0.0, 0.05, 0.15, 0.5, 2.0, 6.0):
    s = np.concatenate([np.zeros(32), np.full(32, lvl), np.zeros(32)])
    r = H.solve(np.full(96, 1.0), s, H.prices)
    told = sum(i["kwh"] for i in H.items(r, H.prices) if i["reason"] == "solar_surplus")
    can = sum(min(r.power_schedule[i], s[i]) for i, c in enumerate(r.space_reasons) if c == "solar_surplus") * .25
    print(f"RESULT surplus={lvl} told={told:.2f} coverable={can:.2f} over={told - can:.2f}")
