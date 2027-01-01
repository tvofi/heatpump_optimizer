"""V2/V3 realised money (vloop2: day score added) of one of my fix arms over a closed-loop day (verify-D0-2).
METRIC gain = J(prod) - J(arm), J = executed money + value() of PRODUCTION's plan from the arm's end state (same solver both
  arms, so the heat left in the house and tanks is paid for); beside it the bare bill, cold/hot degree-hours, end temperatures.
RUN: cd ~/audit-r13-D0-s2 && PYTHONPATH=tests/hastub python3 ~/verify-D0-2/vloop2.py ARM CELL [replan_steps=4] [days=1]
METRIC gain_day = Jr(prod) - Jr(arm), Jr = production's own 24 h objective (money, comfort, starts, terminal credit) of the powers and
  valve targets EXECUTED from the day's start state: no second solve in it. J's hot-water breach of the follow-up plan is split off.
NULL: the same cell at `flat`; PERTURBATION: ARM=prod must read exactly 0.
"""
import json, sys  # noqa: E401
from dataclasses import replace
import vlib as L
import numpy as np


class Stop(Exception):
    pass


def day_score(b, S, D, VT):
    """Production's objective of the executed first day, taken from its own _solve_objectives."""
    o, box, real = L.H(b["model"], replace(b["opt_cfg"], horizon_hours=24.0)), {}, L.H._solve_objectives

    def grab(self, h, *a, **k):
        box["h"] = h
        raise Stop
    with L.mock.patch.object(L.H, "_solve_objectives", grab):
        try:
            o.optimize(inputs=L.inputs(b, b["state"], 0, 96))
        except Stop:
            pass
    p = b["model"].params
    vt = None if np.isnan(VT).all() else np.where(np.isnan(VT), float(p.mixing_valve_target or p.comfort_ceiling), VT)
    f = real(o, replace(box["h"], valve_targets=vt))[1]
    return float(f(S, D) if p.dhw_enabled else f(S))


def loop(name, c, rep, days):
    N = int(days * 96); b = L.cell(c, N + 100); n = int(c.split("/")[-1][:-1]) * 4
    st, prev, money, cold, hot, S, vt = b["state"], None, 0.0, 0.0, 0.0, [], 0
    SS, DD, VV = [], [], []
    for k in range(0, N, rep):
        o = L.H(b["model"], b["opt_cfg"])
        if prev is not None:
            o._prev_shipped_plan = prev.copy()
        with L.arm(name):
            r = o.optimize(inputs=L.inputs(b, st, k, n))
        s, d, v = L.plan(r); vt += v is not None
        st, m, lo, hi = L.walk(b, st, k, s[:rep], d[:rep], None if v is None else v[:rep])
        money += m; cold += lo; hot += hi; prev = s; S += (s + d)[:rep].tolist(); SS += s[:rep].tolist(); DD += d[:rep].tolist(); VV += [np.nan] * rep if v is None else v[:rep].tolist()
    o = L.H(b["model"], b["opt_cfg"]); o._prev_shipped_plan = prev.copy()
    e = o.optimize(inputs=L.inputs(b, st, N, n)); togo = float(e.objective_value); breach = L.value(e) - togo
    jr = day_score(b, np.array(SS[:96]), np.array(DD[:96]), np.array(VV[:96], float))
    T = lambda x: None if x is None else round(float(x), 2)  # noqa: E731
    return dict(jr=jr, togo_breach=breach, money=money, togo=togo, J=money + togo, cold=cold, hot=hot, kwh=sum(S) * L.DT, starts=int(L.runs.edge_count(np.array(S))), holds=vt,
                end=[T(st.upper_floor_temperature), T(st.lower_floor_temperature), T(st.room_temperature), T(st.buffer_tank_temperature), T(st.dhw_temperature)])


name, c = sys.argv[1:3]; rep = int((sys.argv + ["4"])[3]) if len(sys.argv) > 3 else 4; days = float(sys.argv[4]) if len(sys.argv) > 4 else 1
tt = L.TimingTracker(); a, q = loop("prod", c, rep, days), loop(name, c, rep, days)
print("ROW", json.dumps(dict(arm=name, cell=c, replan=rep, days=days, gain=a["J"] - q["J"], gain_day=a["jr"] - q["jr"], pct_day=100 * (a["jr"] - q["jr"]) / abs(a["jr"]), bill_gain=a["money"] - q["money"], pct=100 * (a["J"] - q["J"]) / abs(a["J"]), prod=a, fix=q)))
print(f"RESULT gain[{name}|{c}|{rep*15}m|{days}d]={a['J']-q['J']:.4f} SEK gain_day={a['jr']-q['jr']:.4f} bill_gain={a['money']-q['money']:.4f} cold {a['cold']:.2f}->{q['cold']:.2f} hot {a['hot']:.2f}->{q['hot']:.2f} holds {a['holds']}->{q['holds']}")
tt.emit()
