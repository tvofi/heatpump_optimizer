"""D0-s1-01, the verifier's own search: local moves on the shipped hot-water plan, no dynamic program.
METRIC gain = SEK the shipped hot-water schedule costs above the best plan reached by dropping a charged step, moving a step's energy to
another step, or trimming a step, space fixed. PARITY on the production tank walk, every step: tank >= min(requirement - 0.03, shipped tank),
<= max(ceiling, shipped), end tank >= shipped end - 0.01, each level 0 or >= 0.6 kW block, space + hot water <= 6 kW. A lower bound on the overspend.
LOOP realised = SEK/day of the followed house (v2common.loop, 30 min re-planning, day 2 of 2) with and without the same search; d_dhw its hot water alone is not split.
RUN  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D0-1/v2_dhw.py open I/M [min_power]   |   loop PRICE WEATHER"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2common as v
import numpy as np


def improve(opt, inp, s, d, draws):
    m, pm = opt.model, opt.model.params
    price, out = np.asarray(inp.forecast.prices, float), np.asarray(inp.forecast.outdoor_temps, float)
    t0, n = float(inp.state.dhw_temperature), len(d)
    walk = lambda x: np.asarray(m.simulate_dhw_only(t0, x, out, draws, v.DT, None), float)[1:]
    base = walk(d)
    req = getattr(opt, "_dhw_requirement", None)
    if req is None:
        return d, 0.0, 0.0
    req = np.asarray(getattr(req, "owed", req), float)[:n]
    lo, hi, end = np.minimum(req - .03, base), np.maximum(float(pm.dhw_max_temp), base) + 1e-6, base[-1] - .01
    least = max(v.om.runs.LEAST_HOT_WATER_KW, 0.6 * pm.min_electrical_power)
    room = np.maximum(6.0 - s, d)
    fits = lambda x: (lambda w: bool((w >= lo - 1e-9).all() and (w <= hi).all() and w[-1] >= end))(walk(x))
    best = d.copy()
    for _ in range(12):
        on, moves = np.where(best > 1e-6)[0], []
        for i in on:
            x = best.copy(); x[i] = 0; moves.append(x)
            for c in (least, .9 * best[i], .75 * best[i]):
                if least <= c < best[i]:
                    x = best.copy(); x[i] = c; moves.append(x)
            for j in range(n):
                if j != i and price[j] < price[i]:
                    for f in (1.0, 1.05, .9):
                        x = best.copy(); x[i] = 0; x[j] += f * best[i]
                        if least <= x[j] <= min(4.8, room[j]): moves.append(x)
                    y = best.copy(); q = best[i] - least
                    if q > .05 and least <= best[j] + q <= min(4.8, room[j]):
                        y[i], y[j] = least, best[j] + q; moves.append(y)
        cost = np.array([float(price @ x) for x in moves]) if moves else np.zeros(0)
        now = float(price @ best)
        for k in np.argsort(cost):
            if cost[k] >= now - 1e-3:
                break
            if fits(moves[k]):
                best = moves[k]; break
        else:
            break
        if float(price @ best) >= now - 1e-3:
            break
    return best, float(price @ (d - best)) * v.DT, float(np.maximum(0, req - .05 - base).max())


if sys.argv[1] == "open":
    i, m = map(int, sys.argv[2].split("/"))
    cfg = {"heat_pump_min_power": float(sys.argv[3])} if len(sys.argv) > 3 else None
    P = ("winter_typical", "winter_extreme", "winter_narrow", "winter_moderate", "shoulder", "summer_typical", "flat")
    cells = [(p, x, z) for p in P for x in ("winter_mild", "winter_cold", "summer_cool") for z in (False, True)]
    agg = {}
    for p, x, z in cells[i::m]:
        opt, inp = v.house(p, x, z, True, "plain", cfg=cfg)
        seen, real = [], v.om._played_plan
        def rec(o, *a, **k):
            seen.append(np.asarray(a[3], float)); return real(o, *a, **k)
        with v.mock.patch.object(v.om, "_played_plan", rec):
            r = opt.optimize(inputs=inp)
        s, d = np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule, float)
        b, g, short = improve(opt, inp, s, d, seen[-1])
        print(f"RESULT dhw_gain[{p}/{x}/two={z}]={g:.4f} SEK of plan {r.predicted_cost:.3f}, steps {(d > 0).sum()}->{(b > 0).sum()}, kWh {d.sum()*.25:.2f}->{b.sum()*.25:.2f}, worst shortfall {short:.3f} K", flush=True)
else:
    p, x = sys.argv[2:4]
    mk = lambda: v.house(p, x, False, True, "plain")
    a = v.loop(mk); b = v.loop(mk, post=lambda o, i, r, s, d, w: improve(o, i, s, d, w)[0])
    c = ((b["ends"][1][2] - b["ends"][0][2]) - (a["ends"][1][2] - a["ends"][0][2])) * .3489 / 2.5 * a["price"]
    print("PROD", a); print("ARM ", b)
    print(f"RESULT realised[{p}/{x}]={a['paid'] - b['paid'] + c:+.4f} SEK/day of {a['paid']:.3f} (d_room {b['room'] - a['room']:+.3f} K, tank_min {a['tank_min']:.2f}->{b['tank_min']:.2f})")
v.tail()
