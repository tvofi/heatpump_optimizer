"""One judge for the plans of several trees.

cand.py solve TREE NAME OUT K/N DRAWS   every N-th house of rows.json from the K-th, solved in TREE, plans to OUT
cand.py judge TREE RESULT K/N PLANS...  every plan of PLANS (whichever tree made it) lived in one plant: TREE's thermal model walked in 6 s steps, on the
                                        house's own weather, draws and start. No tree's own trajectory is used. The same for every tree:
                                        - wanted hot water: v11.2.0's list for that house and draw. PLANS must hold v11.2.0's plans
                                        - missed: K*h under that list, no higher than what the tap's minimum asks of the store. ready: the rest, up to the
                                          list, and ready_k its deepest K. The rooms' maximum and floor are v11.2.0's too
                                        - bill: the draw whose heat enters the store or the floor. Heat a limit refuses is not paid for, and a plan over
                                          the pump's nameplate gets the nameplate and pays for that
                                        - left: heat in store, tank, slab and rooms at the end, by rule.py's price (unit) and masses (held). net = bill - left
                                        - missed_own: what the plan misses of its own tree's list, asked_less: how much less that list asks than v11.2.0's
cand.py table RESULT...                 per tree the sums, and every house worse than v11.2.0 beyond v11.2.0's own spread over the draws, money as net
"""
import dataclasses
import gzip
import hashlib
import json
import os
import sys

J = os.path.dirname(os.path.abspath(__file__)) + "/"
what, args = sys.argv[1], [os.path.abspath(a) if os.path.exists(a) else a for a in sys.argv[2:]]
FINE = int(os.environ.get("STEPS", "150"))


def load(tree):
    src = open(J + "solve.py").read().split('\nif what == "rows":')[0]
    sys.argv = ["solve.py", "run", tree, "x", "x"]
    sys.path.insert(0, J)
    g = {"__file__": J + "solve.py", "__name__": "x"}
    exec(compile(src, J + "solve.py", "exec"), g)
    g["warnings"].simplefilter("ignore")
    return g


def houses(part):
    k, n = map(int, part.split("/"))
    return [r for i, r in enumerate(json.load(open(J + "rows.json"))) if i % n == k]


if what == "solve":
    tree, name, out, part, draws = args
    out = os.path.abspath(out); g = load(tree)
    with open(out, "a") as f:
        for key, kind, row, w in houses(part):
            for v in range(int(draws)):
                d = g["solve"](kind, w, v)
                keep = {q: d.get(q) for q in ("space", "hot", "heat", "valve", "need", "max", "floor", "prices", "bill", "cpu", "status", "pump", "combi")}
                plan = hashlib.md5(json.dumps([d["space"], d["hot"], d.get("heat"), d.get("valve")]).encode()).hexdigest()[:12]
                print(json.dumps({"tree": name, "key": key, "name": row, "draw": v, "plan": plan, **keep}), file=f, flush=True)
elif what == "judge":
    tree, out, part, *plans = args
    out = os.path.abspath(out); g = load(tree); np = g["np"]
    mine, cases, done = {r[0]: r for r in houses(part)}, {}, {}
    TM, rule = g["TM"], g["rule"]
    P = [p for a in plans for p in map(json.loads, (gzip.open if a.endswith(".gz") else open)(a, "rt")) if p["key"] in mine]
    asked = {(p["key"], p["draw"]): {q: p[q] for q in ("need", "max", "floor")} for p in P if p["tree"] == "v11.2.0"}
    book = {"last": 0.0, "made": 0.0, "hot": 1.0, "flux": False, "rows": []}
    heat_of, charge_of, flux_of, bounded = TM.delivered_heat_kw, TM.dhw_charge_kw, TM._combi_flux_beside, TM.outlet_bounded_kw
    step_of, tank_of = TM.ThermalModel.simulate_step, TM.ThermalModel.simulate_dhw_step

    def delivered_heat(*a, **k):
        got = heat_of(*a, **k)
        if np.ndim(got) == 0:
            book["last"] = float(got)
        return got

    def charged(*a, **k):
        """Beside each charge, the share of the draw whose heat the store took: of what the pump makes from it with no limit in the way."""
        got = charge_of(*a, **k)
        book["made"] = book["last"]; book["hot"] = min(1.0, got / book["last"]) if book["last"] > 0 else 1.0
        return got

    def flux(*a, **k):
        book["flux"], book["hot"] = True, 1.0
        try:
            return flux_of(*a, **k)
        finally:
            book["flux"] = False

    def stepped(self, *a, **k):
        book["last"] = 0.0
        got, made = step_of(self, *a, **k), book["last"]
        if not book["flux"]:
            book["rows"].append([1.0 - min(1.0, max(0.0, self._step_buffer_refused) / made) if made > 0 else 1.0, book["hot"]])
            book["hot"] = 1.0
        return got

    def tanked(self, *a, **k):
        got, asks, made = tank_of(self, *a, **k), k["dhw_power_thermal"], book["made"]
        took = asks if self.params.pump_max_outlet_c is None else bounded(self.params, self.params.dhw_store, asks, k["dhw_temp"], k["dt_hours"])
        book["rows"][-1][1] = min(1.0, max(0.0, took - max(0.0, self._step_dhw_refused)) / made) if made > 0 else 1.0
        book["hot"] = 1.0
        return got

    def swap(heat, charge, flow, step, tank):
        TM.delivered_heat_kw, TM.dhw_charge_kw, TM._combi_flux_beside = heat, charge, flow
        TM.ThermalModel.simulate_step, TM.ThermalModel.simulate_dhw_step = step, tank

    def case(key):
        _, kind, _, w = mine[key]
        if isinstance(w, dict) and "add" in w:
            w = {**w, "add": {k: v for k, v in w["add"].items() if k != "days"}}
        d = g["solve"](kind, w, 0); r = g["SOLVED"][0]
        return (*g["published"](r, r.dhw_power_schedule or ())[:3], {k: d[k] for k in ("mass", "top", "hot_top")})

    def live(p):
        if p["key"] not in cases:
            cases[p["key"]] = case(p["key"])
        name, model, call, held = cases[p["key"]]
        tank, w = "dhw_power_schedule" in call, call["weather"]
        one = len(np.asarray(call["space_power_schedule" if tank else "power_schedule"])); n = len(p["space"]); days = n // one

        def fine(a):
            a = np.asarray(a)
            return np.repeat(np.tile(a, (days,) + (1,) * (a.ndim - 1)), FINE, axis=0)
        W = {}
        for f in dataclasses.fields(w):
            v = getattr(w, f.name)
            W[f.name] = fine(v) if isinstance(v, (np.ndarray, list, tuple)) and len(v) >= one else v
        room, water, heat, beyond = g["within"](p["space"], p["hot"], p["heat"] or p["space"], p["pump"])
        c = {**call, "weather": type(w)(**W), ("space_power_schedule" if tank else "power_schedule"): np.repeat(heat, FINE), "dt_hours": 0.25 / FINE,
             **({"dhw_power_schedule": np.repeat(water, FINE), "dhw_draw_rates": fine(call["dhw_draw_rates"])} if tank else {})}
        c.pop("trail", None)
        at0 = float(np.asarray(call["step_hours"])[0]) if call.get("step_hours") is not None else 0.0
        c["step_hours"] = at0 + 0.25 / FINE * np.arange(n * FINE)
        if "valve_targets" in call or p["valve"]:
            c["valve_targets"] = np.repeat(np.asarray(p["valve"], float), FINE) if p["valve"] else None
        book["rows"], book["hot"] = [], 1.0
        swap(delivered_heat, charged, flux, stepped, tanked)
        try:
            o = getattr(model, name)(**c)
        finally:
            swap(heat_of, charge_of, flux_of, step_of, tank_of)
        took = np.array(book["rows"])
        assert took.shape == (n * FINE, 2), took.shape
        took = took.reshape(n, FINE, 2).mean(axis=1)
        paid = np.asarray(room) * took[:, 0] + np.asarray(water) * took[:, 1]
        end = dict(zip(("room", "slab", "upper", "lower", *(("dhw", "buffer", "wood") if tank else ("buffer", "-", "wood"))), o))
        left = rule.held(held, {k: v for k, v in end.items() if v is not None})[0]
        px = np.asarray(p["prices"], dtype=float)
        at = lambda i: np.asarray(o[i], dtype=float)[FINE::FINE]
        zones = [at(i) for i in ((2, 3) if model.params.two_zone_enabled else (0,))]
        want = asked[p["key"], p["draw"]]
        need, own = np.asarray(want["need"] or [], dtype=float), np.asarray(p["need"] or [], dtype=float)
        floor, top = np.asarray(want["floor"], dtype=float), np.asarray(want["max"], dtype=float)
        least = np.minimum(need, model.params.dhw_store.store_temp_for_tap(model.params.dhw_min_temp)) if len(need) else need
        st = at(4) if tank else np.zeros(0); short = lambda q: float(np.sum(np.maximum(0, q[:len(st)] - st[:len(q)]))) / 4
        q = min(len(need), len(own)); bill = float(np.dot(px, paid)) / 4; worth = rule.unit(px) * sum(left.values())
        deep = need[:len(st)] - np.maximum(st[:len(need)], least[:len(st)])
        return {"missed": short(least), "ready": short(need) - short(least), "ready_k": float(max(0.0, deep.max())) if len(deep) else 0.0, "missed_own": short(own), "asked_less": float(np.sum(np.maximum(0, need[:q] - own[:q]))) / 4,
                "asked_max": [float(max(need, default=0)), float(max(own, default=0))],
                "over": sum(float(np.sum(np.maximum(0, z - top))) for z in zones) / 4,
                "under": sum(float(np.sum(np.maximum(0, floor - z))) for z in zones) / 4, "bill": bill, "left": worth, "net": bill - worth,
                "refused": float(np.dot(px, np.asarray(room) + np.asarray(water) - paid)) / 4, "kwh": float(np.sum(paid)) / 4, "beyond": beyond, "end": float(st[-1]) if tank else None}
    with open(out, "a") as f:
        for p in P:
            same = (p["key"], p["plan"], json.dumps([p["need"], asked[p["key"], p["draw"]], p["prices"]]))
            if same not in done:
                done[same] = live(p) if not p["status"].startswith("failed") else {"failed": True}
            print(json.dumps({**{q: p[q] for q in ("tree", "key", "name", "draw", "plan", "cpu", "status", "combi")}, "said": p["bill"], **done[same]}), file=f, flush=True)
else:
    R = {}
    for a in args:
        for r in map(json.loads, open(a)):
            R.setdefault(r["key"], {}).setdefault(r["tree"], []).append(r)
    trees = sorted({t for r in R.values() for t in r}); mean = lambda q, f: sum(x.get(f) or 0.0 for x in q) / len(q)
    spread = lambda q, f: max(x.get(f) or 0.0 for x in q) - min(x.get(f) or 0.0 for x in q)
    F = ("missed", "ready", "ready_k", "over", "under", "net", "bill", "left", "refused", "missed_own", "kwh", "cpu")
    bad = [(k, t, x["status"]) for k, r in R.items() for t, q in r.items() for x in q if x.get("failed") or x["status"].startswith("failed")]
    print("not solved:", bad)
    lost = [(k, t) for k, r in R.items() for t in trees if t not in r]
    print("houses", len(R), "missing arms:", lost)
    K = [k for k in R if not any(b[0] == k for b in bad) and len(R[k]) == len(trees)]
    for label, ks in (("houses with one store for rooms and taps", [k for k in K if R[k][trees[0]][0]["combi"]]), ("the other houses", [k for k in K if not R[k][trees[0]][0]["combi"]])):
        print(f"\n{label}: {len(ks)}")
        for t in trees:
            print(f"  {t:10}", *(f"{f} {sum(mean(R[k][t], f) for k in ks):.2f}" for f in F), "slowest", round(max((x["cpu"] for k in ks for x in R[k][t]), default=0), 1))
    for t in trees:
        if t == "v11.2.0":
            continue
        print(f"\nWORSE THAN v11.2.0 ({t}): missed water, then rooms under + over, then money (bill less the heat left) at equal water and rooms; beyond v11.2.0's spread over the draws")
        n = 0
        for k in sorted(K):
            a, b = R[k]["v11.2.0"], R[k][t]
            d = {f: mean(b, f) - mean(a, f) for f in F}; s = {f: spread(a, f) for f in F}
            room, rs = d["under"] + d["over"], s["under"] + s["over"]
            why = "water" if d["missed"] > s["missed"] + 0.05 else "rooms" if room > rs + 0.05 else "money" if (
                d["net"] > s["net"] + max(0.05, 0.002 * abs(mean(a, "bill"))) and d["missed"] > -0.05 - s["missed"] and room > -0.05 - rs) else None
            if why:
                n += 1
                print(f"  {why:6}{k:14}{a[0]['name'][:70]:72}", *(f"{f} {mean(a, f):.2f}->{mean(b, f):.2f}" for f in F))
        print("  count", n)
        print("  readiness deeper than v11.2.0's by more than 1 K (named, hot water above the tap's minimum):",
              [(k, round(mean(R[k]["v11.2.0"], "ready_k"), 2), round(mean(R[k][t], "ready_k"), 2)) for k in sorted(K) if mean(R[k][t], "ready_k") > max(1.0, mean(R[k]["v11.2.0"], "ready_k") + 1e-6)])
        moved = [k for k in sorted(K) if any(abs(x["asked_max"][0] - x["asked_max"][1]) > 0.5 for x in R[k][t] if "asked_max" in x)]
        print("  houses whose highest wanted hot water differs from v11.2.0's by over 0.5 K:", moved)
        others = [k for k in K if not R[k][t][0]["combi"]]
        print("  houses without a combi store whose plan is v11.2.0's to the bit:", sum([x["plan"] for x in R[k][t]] == [x["plan"] for x in R[k]["v11.2.0"]] for k in others), "of", len(others))
    if "87b3510e" in trees and "candidate" in trees:
        others = [k for k in R if len(R[k]) == len(trees) and not R[k]["candidate"][0]["combi"]]
        diff = [k for k in others if [x["plan"] for x in R[k]["candidate"]] != [x["plan"] for x in R[k]["87b3510e"]]]
        print("\nNULL, candidate against 87b3510e, houses without a combi store with another plan:", len(diff), "of", len(others), diff[:20])
    print("\nover 30 s:", sorted({(x["tree"], k, x["cpu"]) for k, r in R.items() for q in r.values() for x in q if x["cpu"] > 30}))
