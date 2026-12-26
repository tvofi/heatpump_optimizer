"""One judge for the plans of several trees.

cand.py solve TREE NAME OUT K/N DRAWS   every N-th house of rows.json from the K-th, solved in TREE, plans to OUT
cand.py judge TREE OUT RESULT K/N       every plan of OUT (whichever tree made it) lived in one plant: TREE's thermal model walked in 6 s steps, so
                                        the pump stops the moment a limit is reached, on the house's own weather, draws, start and wanted temperatures.
                                        No tree's own trajectory is used. A plan over the pump's nameplate gets the nameplate, and pays for that
cand.py table RESULT...                 per tree the sums, and every house worse than v11.2.0 beyond v11.2.0's own spread over the draws
"""
import dataclasses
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
    tree, plans, out, part = args
    out = os.path.abspath(out); g = load(tree); np = g["np"]
    mine, cases, done = {r[0]: r for r in houses(part)}, {}, {}

    def case(key):
        _, kind, _, w = mine[key]
        if isinstance(w, dict) and "add" in w:
            w = {**w, "add": {k: v for k, v in w["add"].items() if k != "days"}}
        g["solve"](kind, w, 0); r = g["SOLVED"][0]
        return g["published"](r, r.dhw_power_schedule or ())[:3]

    def live(p):
        if p["key"] not in cases:
            cases[p["key"]] = case(p["key"])
        name, model, call = cases[p["key"]]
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
        o = getattr(model, name)(**c)
        at = lambda i: np.asarray(o[i], dtype=float)[FINE::FINE]
        zones = [at(i) for i in ((2, 3) if model.params.two_zone_enabled else (0,))]
        need, floor = np.asarray(p["need"] or [], dtype=float), np.asarray(p["floor"], dtype=float)
        st = at(4) if tank else np.zeros(0); m = min(len(need), len(st))
        return {"missed": float(np.sum(np.maximum(0, need[:m] - st[:m]))) / 4, "over": sum(float(np.sum(np.maximum(0, z - p["max"]))) for z in zones) / 4,
                "under": sum(float(np.sum(np.maximum(0, floor - z))) for z in zones) / 4, "bill": float(np.dot(p["prices"], room + water)) / 4,
                "kwh": float(np.sum(room + water)) / 4, "beyond": beyond, "end": float(st[-1]) if tank else None}
    with open(out, "a") as f:
        for line in open(plans):
            p = json.loads(line)
            if p["key"] not in mine:
                continue
            same = (p["key"], p["plan"], json.dumps(p["need"]))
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
    F = ("missed", "over", "under", "bill", "kwh", "cpu")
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
        print(f"\nWORSE THAN v11.2.0 ({t}): missed water, then rooms under + over, then bill at equal water and rooms; beyond v11.2.0's spread over the draws")
        n = 0
        for k in sorted(K):
            a, b = R[k]["v11.2.0"], R[k][t]
            d = {f: mean(b, f) - mean(a, f) for f in F}; s = {f: spread(a, f) for f in F}
            room, rs = d["under"] + d["over"], s["under"] + s["over"]
            why = "water" if d["missed"] > s["missed"] + 0.05 else "rooms" if room > rs + 0.05 else "bill" if (
                d["bill"] > s["bill"] + max(0.05, 0.002 * abs(mean(a, "bill"))) and d["missed"] > -0.05 - s["missed"] and room > -0.05 - rs) else None
            if why:
                n += 1
                print(f"  {why:6}{k:14}{a[0]['name'][:70]:72}", *(f"{f} {mean(a, f):.2f}->{mean(b, f):.2f}" for f in F))
        print("  count", n)
        others = [k for k in K if not R[k][t][0]["combi"]]
        print("  houses without a combi store whose plan is v11.2.0's to the bit:", sum([x["plan"] for x in R[k][t]] == [x["plan"] for x in R[k]["v11.2.0"]] for k in others), "of", len(others))
    if "87b3510e" in trees and "candidate" in trees:
        others = [k for k in R if len(R[k]) == len(trees) and not R[k]["candidate"][0]["combi"]]
        diff = [k for k in others if [x["plan"] for x in R[k]["candidate"]] != [x["plan"] for x in R[k]["87b3510e"]]]
        print("\nNULL, candidate against 87b3510e, houses without a combi store with another plan:", len(diff), "of", len(others), diff[:20])
    print("\nover 30 s:", sorted({(x["tree"], k, x["cpu"]) for k, r in R.items() for q in r.values() for x in q if x["cpu"] > 30}))
