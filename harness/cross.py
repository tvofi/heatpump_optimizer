"""cross.py plan|score <tag> <cell index list>: the certificate cells' plans of this tree, and any plan set priced by this tree's engine.
Run from a tree's root with PYTHONPATH=tests/hastub. Plans travel as JSON in <out>."""
import ast, json, sys, os
sys.path[:0] = ["tests", "custom_components"]
OUT = os.environ["XOUT"]
src = open("tests/optimality.py").read(); tree = ast.parse(src)
want = {"_cert_inputs", "_cert_capture", "_cert_gaps", "_cert_ladder", "_CERT_CELLS", "_CERT_DHW_CELLS", "_CERT_LADDER", "_CERT_LADDERS"}
import numpy as np
from datetime import datetime
from unittest import mock as _kb_mock
from profiles import solve_inputs, prices, weather, house, DT, N
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
import heatpump_optimizer.optimizer as _kb_mod
_kb_start = None
for node in tree.body:
    names = {getattr(node, "name", None)} | {getattr(t, "id", None) for t in getattr(node, "targets", [])} | {getattr(getattr(node, "target", None), "id", None)}
    if names & want or "_kb_start" in names:
        exec(compile(ast.Module([node], []), "optimality", "exec"), globals())
CELLS = [(False, *c) for c in _CERT_CELLS] + [(True, *c) for c in _CERT_DHW_CELLS]
SEED = int(os.environ.get("SEED", "0"))
mode, tag, idx = sys.argv[1], sys.argv[2], [int(i) for i in sys.argv[3].split(",")]

def solve(cell):
    dhw, tz, pp, wp = cell
    o, m, pr, *w, st = _cert_inputs(tz, pp, wp, dhw=dhw)
    if SEED:  # a start no thermometer tells apart: room +-0.02 K, tank +-0.1 K
        g = np.random.default_rng(SEED); a, b = g.uniform(-.02, .02), g.uniform(-.1, .1)
        for k in ("room_temperature", "upper_floor_temperature", "lower_floor_temperature"): setattr(st, k, getattr(st, k) + a)
        st.buffer_tank_temperature += b
    got = []
    real = HeatPumpOptimizer._solve_objectives
    def rec(self, h):
        out = real(self, h); got.append((out, h)); return out
    with _kb_mock.patch.object(HeatPumpOptimizer, "_solve_objectives", rec):
        r, cap = _cert_capture(o, pr, *w, st)
    return o, m, np.asarray(pr, float), r, cap, got[-1][0], got[-1][1]

def price(obj, traj, pr, h, x, d):
    x = np.asarray(x, float); d = None if d is None else np.asarray(d, float)
    t = traj(x, d); room = np.asarray(t[0], float)[1:]
    zones = [np.asarray(z, float)[1:] for z in (t[2], t[3])]
    tot = x if d is None else x + d
    lo = np.min([room] + zones, axis=0) if np.ndim(zones[0]) else room
    tgt = np.asarray(h.comfort_targets, float)
    return dict(obj=float(obj(x, d) if d is not None else obj(x)), paid=float(np.sum(pr[:len(tot)] * tot) * DT), kwh=float(tot.sum() * DT),
        room_min=float(room.min()), room_mean=float(room.mean()), room_end=float(room[-1]), zone_min=float(lo.min()),
        below17=float(np.maximum(0, 17.0 - lo).sum() * DT), below_tgt=float(np.maximum(0, tgt[:len(room)] - room).sum() * DT),
        buf_end=float(np.asarray(t[4], float)[-1]) if np.ndim(t[4]) else None)

for i in idx:
    cell = CELLS[i]; name = "|".join((["dhw"] if cell[0] else []) + ["two" if cell[1] else "one", *cell[2:]])
    o, m, pr, r, cap, (traj, obj, objb, paid), h = solve(cell)
    if mode == "plan":
        d = list(map(float, r.dhw_power_schedule)) if cell[0] else None
        ub = np.array(cap["bounds"], float)[:, 1]
        starts = [("cand%d" % k, c) for k, c in enumerate(cap["candidates"])] + [
            ("ladder%g" % f, np.minimum(_kb_mod._price_ranked_start(pr, cap["base_energy"] * f, cap["pmax"], DT), ub)) for f in _cert_ladder(name)] + [("0.75ub", .75 * ub)]
        fits = {}
        for label, s in starts:
            res = _kb_mod._multi_start_minimize(cap["objective"], [s], cap["bounds"], args=cap["args"], maxiter=cap["maxiter"], batch_objective=cap["batch_objective"])
            fits[label] = (float(cap["objective"](np.asarray(res.x), *cap["args"])), [float(v) for v in res.x])
        f0 = float(cap["objective"](cap["x"], *cap["args"]))
        best = min(fits, key=lambda k: fits[k][0])
        sd = next((a for a in cap["args"] if a is not None and np.shape(a) == (N,)), None)
        json.dump(dict(name=name, reported=float(r.objective_value), seam=f0, fits={k: v[0] for k, v in fits.items()}, best=best,
            args=[None if a is None else (a if isinstance(a, str) else str(np.shape(a))) for a in cap["args"]],
            ship=[list(map(float, r.power_schedule)), d], seamx=[cap["x"].tolist(), None if sd is None else np.asarray(sd).tolist()],
            ladder=[fits[best][1], None if sd is None else np.asarray(sd).tolist()]), open(f"{OUT}/plan-{tag}-{i}.json", "w"))
        print(tag, name, "reported", r.objective_value, "seam", f0, "best", best, fits[best][0], flush=True)
    else:
        rows = {}
        for src_tag in ("base", "head"):
            p = json.load(open(f"{OUT}/plan-{src_tag}-{i}.json"))
            for kind in ("ship", "seamx", "ladder"):
                rows[f"{src_tag}.{kind}"] = price(obj, traj, pr, h, *p[kind])
        json.dump(dict(name=name, rows=rows), open(f"{OUT}/score-{tag}-{i}.json", "w"))
        print(tag, name, {k: round(v["obj"], 4) for k, v in rows.items()}, flush=True)
