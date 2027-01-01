"""V2/V3 realised money of one of my fix arms over a closed-loop day (verify-D0-2).
METRIC gain = J(prod) - J(arm), J = executed money + value() of PRODUCTION's plan from the arm's end state (same solver both
  arms, so the heat left in the house and tanks is paid for); beside it the bare bill, cold/hot degree-hours, end temperatures.
RUN: cd ~/audit-r13-D0-s2 && PYTHONPATH=tests/hastub python3 ~/verify-D0-2/vloop.py ARM CELL [replan_steps=4] [days=1]
NULL: the same cell at `flat`; PERTURBATION: ARM=prod must read exactly 0.
"""
import json, sys  # noqa: E401
import vlib as L
import numpy as np


def loop(name, c, rep, days):
    N = int(days * 96); b = L.cell(c, N + 100); n = int(c.split("/")[-1][:-1]) * 4
    st, prev, money, cold, hot, S, vt = b["state"], None, 0.0, 0.0, 0.0, [], 0
    for k in range(0, N, rep):
        o = L.H(b["model"], b["opt_cfg"])
        if prev is not None:
            o._prev_shipped_plan = prev.copy()
        with L.arm(name):
            r = o.optimize(inputs=L.inputs(b, st, k, n))
        s, d, v = L.plan(r); vt += v is not None
        st, m, lo, hi = L.walk(b, st, k, s[:rep], d[:rep], None if v is None else v[:rep])
        money += m; cold += lo; hot += hi; prev = s; S += (s + d)[:rep].tolist()
    o = L.H(b["model"], b["opt_cfg"]); o._prev_shipped_plan = prev.copy()
    togo = L.value(o.optimize(inputs=L.inputs(b, st, N, n)))
    T = lambda x: None if x is None else round(float(x), 2)  # noqa: E731
    return dict(money=money, togo=togo, J=money + togo, cold=cold, hot=hot, kwh=sum(S) * L.DT, starts=int(L.runs.edge_count(np.array(S))), holds=vt,
                end=[T(st.upper_floor_temperature), T(st.lower_floor_temperature), T(st.room_temperature), T(st.buffer_tank_temperature), T(st.dhw_temperature)])


name, c = sys.argv[1:3]; rep = int((sys.argv + ["4"])[3]) if len(sys.argv) > 3 else 4; days = float(sys.argv[4]) if len(sys.argv) > 4 else 1
tt = L.TimingTracker(); a, q = loop("prod", c, rep, days), loop(name, c, rep, days)
print("ROW", json.dumps(dict(arm=name, cell=c, replan=rep, days=days, gain=a["J"] - q["J"], bill_gain=a["money"] - q["money"], pct=100 * (a["J"] - q["J"]) / abs(a["J"]), prod=a, fix=q)))
print(f"RESULT gain[{name}|{c}|{rep*15}m|{days}d]={a['J']-q['J']:.4f} SEK bill_gain={a['money']-q['money']:.4f} cold {a['cold']:.2f}->{q['cold']:.2f} hot {a['hot']:.2f}->{q['hot']:.2f} holds {a['holds']}->{q['holds']}")
tt.emit()
