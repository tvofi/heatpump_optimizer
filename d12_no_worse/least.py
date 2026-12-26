"""least.py TREE ROWS.json PLANS.jsonl[.gz] OUT.jsonl [SECONDS]: is a plan's room warmth needed to serve its hot water?

For each row's plan (variant 0): among all plans one pump can run (space and hot water each step, together at most its maximum), which has the
least K*h of room over the maximum while hot water is served as the plan serves it (no more K*h short) and no room gets colder than the
plan's (K*h under the minimum), the store stays under the limit the plan kept, on TREE's own plant? The search starts from the plan, from the plan
with no space heat, and goes down the gradient; then, from the plan and from the best so far, it empties runs of 16, 8, 4 and 2 steps and fills the hot water
back at the latest steps before each shortfall, which no gradient finds. Money plays no part. What it finds is reachable; that nothing lower exists it does not prove,
so its word is WORSE (the warmth can be had lower) or OPEN, never a pass.
Prints, per row: the plan's warmth, the least found, warmth with no heat bought at all (nothing can be below it by the pump's doing), and money and starts of the found plan.
"""
import gzip
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
tree, rows_in, plans_in, out_to = (os.path.abspath(p) for p in sys.argv[1:5])
LONG = float(sys.argv[5]) if len(sys.argv) > 5 else 240.0
src = open(HERE + "/solve.py").read()
sys.argv = ["solve.py", "run", tree]
os.chdir(tree)
sys.path[:0] = [tree + "/tests"]
exec(src[:src.index('if what == "rows":')])
warnings.simplefilter("ignore")
O.HeatPumpOptimizer._terminal_cost = capped(O.HeatPumpOptimizer._terminal_cost)  # heat above the user's limit earns nothing here either
from scipy.optimize import minimize  # noqa: E402
rows = {(k, n): w for k, n, w in json.load(open(rows_in))}
opened = gzip.open if plans_in.endswith(".gz") else open
plans = [d for d in map(json.loads, opened(plans_in, "rt")) if d["variant"] == 0 and (d["set"], d["row"]) in rows]
with open(out_to, "w") as f:
    for d in plans:
        key = d["set"], d["row"]
        CALLS.clear()
        again = solve(key[0], rows[key], 0)
        if not CALLS or not d.get("heat") or again["prices"] != d["prices"]:  # the house and its day come from a solve here, the plan from the file
            print(f"{' '.join(key)[:70]}: REFUSED: no walk of this house, or no heat kept in the plan")
            continue
        name, model, call, opt, fields = CALLS[0]
        if name != "simulate_trajectory_with_dhw":
            print(f"{' '.join(key)[:70]}: no hot water planned")
            continue
        call = {**call, "valve_targets": np.array(d["valve"]) if d["valve"] else None}
        n, top, need = len(d["space"]), d["pump"], np.array(d["need"])
        px = np.array(d["prices"])
        space, hot, _, _ = within(d["space"], d["hot"], d["space"], top)
        heat0 = within(d["space"], d["hot"], d["heat"], top)[2]
        share = np.where(space > 1e-6, heat0 / np.where(space > 1e-6, space, 1.0), 1.0)  # the part of a step's space draw the room's circuit gets

        def walk(x):
            s, h = x[:n], x[n:]
            t = getattr(model, name)(**{**call, "space_power_schedule": s * share, "dhw_power_schedule": h})
            air = [np.asarray(t[i], dtype=float)[1:] for i, k in ((2, "upper"), (3, "lower")) if d[k]] or [np.asarray(t[0], dtype=float)[1:]]
            tank, store = np.asarray(t[4], dtype=float)[1:], np.asarray(t[5], dtype=float)
            kh = lambda v: float(np.maximum(v, 0.0).sum()) / 4
            m = min(len(need), len(tank))
            return {"warm": kh(np.max(air, axis=0) - d["max"]), "cold": kh(np.array(d["floor"]) - np.min(air, axis=0)), "water": kh(need[:m] - tank[:m]),
                    "over": float(np.maximum(store[1:] - np.maximum(store[:-1], d["top"]), 0.0).sum())}

        x0 = np.concatenate([space, hot])
        back = np.asarray(getattr(model, name)(**{**call, "space_power_schedule": np.array(d["heat"], dtype=float), "dhw_power_schedule": np.array(d["hot"], dtype=float)})[0], dtype=float)
        if len(back) != len(d["room"]) or float(np.max(np.abs(back - d["room"]))) > 1e-3:
            print(f"{' '.join(key)[:70]}: REFUSED: the kept plan does not walk to its published rooms here")
            continue
        mine = walk(x0)

        def loss(x):
            g = walk(x)
            spill = np.maximum(x[:n] + x[n:] - top, 0.0).sum() / 4
            return g["warm"] + 20.0 * (max(g["water"] - mine["water"] - 0.05, 0.0) + max(g["cold"] - mine["cold"] - 0.05, 0.0)) + 2.0 * max(g["over"] - mine["over"] - 0.05, 0.0) + 20.0 * spill

        def slope(x):
            base, g = loss(x), np.zeros(2 * n)
            for i in range(2 * n):
                step = 0.05 if x[i] + 0.05 <= top else -0.05
                y = x.copy()
                y[i] += step
                g[i] = (loss(y) - base) / step
            return g

        began, best = time.time(), (loss(x0), x0)
        starts = [x0, np.concatenate([np.zeros(n), hot]), np.concatenate([0.5 * space, hot]), np.concatenate([np.zeros(n), np.minimum(hot + space, top)])]
        for x in starts:
            left = LONG / len(starts)
            t0 = time.time()

            def stop(_x):
                if time.time() - t0 > left:
                    raise TimeoutError
            seen = []

            def noted_loss(x):
                v = loss(x)
                if not seen or v < seen[0][0]:
                    seen[:] = [(v, x.copy())]
                return v
            try:
                minimize(noted_loss, x, jac=slope, method="L-BFGS-B", bounds=[(0.0, top)] * (2 * n), callback=stop, options={"maxiter": 200, "maxls": 12})
            except TimeoutError:
                pass
            if seen and seen[0][0] < best[0] - 1e-9:
                best = seen[0]
        # later charges: the hot water the plan serves, asked of every step; a run emptied is filled back as late as it can be
        asks = np.minimum(need[:n], np.asarray(getattr(model, name)(**{**call, "space_power_schedule": x0[:n] * share, "dhw_power_schedule": x0[n:]})[4], dtype=float)[1:n + 1])
        per_k = model.params.dhw_store.capacity_kwh_per_c * 4.0 / 2.5  # kW over one step that lift the store by one kelvin, near enough

        def filled(x):
            x = x.copy()
            for _ in range(80):
                tank = np.asarray(getattr(model, name)(**{**call, "space_power_schedule": x[:n] * share, "dhw_power_schedule": x[n:]})[4], dtype=float)
                short = np.flatnonzero(asks - tank[1:n + 1] > 0.02)
                if not short.size:
                    break
                k = int(short[0])
                room = np.flatnonzero(((top - x[:n] - x[n:])[:k + 1] > 1e-3) & ((tank[1:k + 2] < d["top"] - 0.05) | (np.arange(k + 1) >= k)))
                if not room.size:
                    break
                j = int(room[-1])
                x[n + j] += min(max(float(asks[k] - tank[k + 1]) * per_k, 0.05), top - x[j] - x[n + j])
            return x
        for x in (x0, best[1]):
            low = loss(x)
            for long in (16, 8, 4, 2):
                for k in range(0, n, long):
                    y = x.copy()
                    y[k:k + long] = y[n + k:n + k + long] = 0.0
                    if np.array_equal(x, y):
                        continue
                    y = filled(y)
                    if loss(y) < low - 1e-3:
                        x, low = y, loss(y)
            if low < best[0] - 1e-9:
                best = (low, x)
        s, h, _, _ = within(best[1][:n], best[1][n:], best[1][:n], top)
        found = walk(np.concatenate([s, h]))
        ok = found["water"] <= mine["water"] + 0.1 and found["cold"] <= mine["cold"] + 0.1 and found["over"] <= mine["over"] + 0.1
        if not ok or found["warm"] > mine["warm"]:
            s, h, found = space, hot, mine
        none = walk(np.zeros(2 * n))
        money = lambda s, h: float(((s + h) * px).sum()) / 4

        def number(s, h):  # TREE's own objective of a plan, the yardstick's number
            out = getattr(model, name)(**{**call, "space_power_schedule": s * share, "dhw_power_schedule": h})
            CAP.append(d["top"])
            got = score(opt, fields, model, call, s, h, s * share, call["valve_targets"], out)
            CAP.clear()
            return got
        better = [mine["warm"] - found["warm"], number(space, hot) - number(s, h)]
        r = {"row": " ".join(key), "plan": {k: round(v, 3) for k, v in mine.items()}, "least": {k: round(v, 3) for k, v in found.items()}, "nothing_bought": {k: round(v, 3) for k, v in none.items()},
             "money": [round(money(space, hot), 2), round(money(s, h), 2)], "kwh": [round(float(space.sum() + hot.sum()) / 4, 1), round(float(s.sum() + h.sum()) / 4, 1)],
             "improvable": [round(v, 3) for v in better], "seconds": round(time.time() - began), "space": [round(float(v), 4) for v in s], "hot": [round(float(v), 4) for v in h]}
        r["word"] = "WORSE: the warmth can be had lower with the same hot water" if found["warm"] < mine["warm"] - max(0.05, 0.05 * mine["warm"]) else "OPEN: nothing lower found, which proves nothing"
        print(json.dumps(r), file=f, flush=True)
        print(f"{r['row'][:70]}: {r['word']}\n   rooms over their maximum: the plan {mine['warm']:.2f} K*h, the least found {found['warm']:.2f}, with nothing bought {none['warm']:.2f}; hot water short {mine['water']:.2f} | {found['water']:.2f} | {none['water']:.2f}; "
              f"cold {mine['cold']:.2f} | {found['cold']:.2f}; store over {mine['over']:.2f} | {found['over']:.2f}; money {r['money']}, kWh {r['kwh']}, {r['seconds']} s"
              + (f"\n   IMPROVABLE by {better[0]:.2f} K*h / {better[1]:.2f} in number (for the solver's list; beside a row that passes it changes no word)" if better[0] > 0.05 else ""), flush=True)
