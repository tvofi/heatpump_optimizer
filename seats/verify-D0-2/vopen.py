"""V2 open-loop size of one of my fix arms (verify-D0-2).
METRIC gap = value(production plan) - value(plan with my arm), one whole optimize() each; `bill` the plans' energy money,
  cold/hot their degree-hours on my own walk (vlib.walk), not the finder's.
RUN: cd ~/audit-r13-D0-s2 && PYTHONPATH=tests/hastub python3 ~/verify-D0-2/vopen.py ARM CELL [CELL ...]   NULL: cells at `flat`
"""
import json, sys  # noqa: E401
import vlib as L
tt = L.TimingTracker()
for c in sys.argv[2:]:
    b = L.cell(c); n = len(b["prices"]); out = []
    for a in ("prod", sys.argv[1]):
        with L.arm(a):
            r = L.H(b["model"], b["opt_cfg"]).optimize(inputs=L.inputs(b, b["state"], 0, n))
        s, d, v = L.plan(r); _, m, lo, hi = L.walk(b, b["state"], 0, s, d, v)
        out.append(dict(V=L.value(r), obj=float(r.objective_value), bill=m, cold=lo, hot=hi, s0=float(s[0]), d=d, hold=v is not None, starts=int(r.compressor_starts)))
    p, q = out; same = bool((p.pop("d") == q.pop("d")).all())
    print("ROW", json.dumps(dict(arm=sys.argv[1], cell=c, gap=p["V"] - q["V"], pct=100 * (p["V"] - q["V"]) / abs(p["V"]), dhw_same=same, prod=p, fix=q)), flush=True)
tt.emit()
