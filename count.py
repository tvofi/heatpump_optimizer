"""Count solver work per cycle of one replayed day. Usage (cwd = a tree root): count.py <out.json> [step_minutes]"""
import sys, os, json, time, hashlib, dataclasses, pathlib
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import numpy as np, replay
from heatpump_optimizer import optimizer as O, thermal_model as T
import tracemalloc; tracemalloc.start = tracemalloc.stop = tracemalloc.reset_peak = lambda *a: None; tracemalloc.get_traced_memory = lambda: (0, 0)
C = {}; solves = []
def bump(k, n=1): C[k] = C.get(k, 0) + n
def wrap(owner, name, extra=None):
    f = getattr(owner, name)
    def g(*a, **k):
        bump(name); r = f(*a, **k)
        if extra: extra(r, a, k)
        return r
    g.__name__ = name; setattr(owner, name, g)
def res(r, a, k): bump("nfev", int(getattr(r, "nfev", 0))); bump("nit", int(getattr(r, "nit", 0)))
wrap(O, "_scoped_minimize", res)
for n in ("_multi_start_minimize", "_lbfgsb_restart"): wrap(O, n)
for n in ("simulate_trajectory", "simulate_trajectory_batch", "simulate_trajectory_with_dhw", "simulate_dhw_only", "compute_cop"): wrap(T.ThermalModel, n)
def flat(x, p="", out=None, d=0):  # digest per leaf
    out = {} if out is None else out
    if d > 7: return out
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        for f in dataclasses.fields(x): flat(getattr(x, f.name), p + "." + f.name, out, d + 1)
    elif isinstance(x, dict):
        for k in x: flat(x[k], f"{p}[{k}]", out, d + 1)
    elif isinstance(x, np.ndarray): out[p] = hashlib.sha1(x.tobytes()).hexdigest()[:12]
    elif isinstance(x, (list, tuple)): out[p] = hashlib.sha1(repr(x).encode()).hexdigest()[:12]
    elif isinstance(x, (int, float, str, bool, type(None))) or hasattr(x, "isoformat"): out[p] = repr(x)
    return out
import heatpump_optimizer.coordinator as CM
PUB = []
TAG = {"cycle": 0, "ask": []}
K = CM.HeatPumpOptimizerCoordinator
upd, wi = K._async_update_data, K._whatif_solve
async def _upd(self, *a, **k):
    TAG["cycle"] += 1; r = await upd(self, *a, **k); PUB.append(flat(r, "d")); return r
def _wi(self, asked, *a, **k):
    TAG["ask"].append(repr(dict(asked))[:200]); return wi(self, asked, *a, **k)
K._async_update_data, K._whatif_solve = _upd, _wi
real = O.HeatPumpOptimizer.optimize
import cProfile, pstats
PR = cProfile.Profile() if os.environ.get("PROF") else None
def prof(f, *a, **k):  # solves 10..16, the first ones the two trees differ in
    return PR.runcall(f, *a, **k) if PR and 9 <= len(solves) < 16 else f(*a, **k)
def optimize(self, *a, **k):
    ins = flat(k, "in"); ins.update(flat(a, "a")); ins.update(flat(self.model.params, "params"))
    before = dict(C); t = time.process_time(); r = prof(real, self, *a, **k); t = time.process_time() - t
    solves.append({"cycle": TAG["cycle"], "asks": TAG["ask"][:], "cpu": round(t, 4), "counts": {q: C[q] - before.get(q, 0) for q in C}, "in": ins, "out": {q: v for q, v in flat(r, "out").items() if "time" not in q.rsplit(".", 1)[-1] or "solve" not in q}})
    TAG["ask"].clear()
    print(len(solves), round(t, 2), C.get("nfev"), file=sys.stderr, flush=True)
    return r
O.HeatPumpOptimizer.optimize = optimize
out = replay.run_fixture(pathlib.Path("tests/replay/install-away.json").resolve(), int(sys.argv[2]) if len(sys.argv) > 2 else None)
json.dump({"pub": PUB, "counts": C, "solves": solves, "cost": out["cost"], "cycles": out["cycles"]}, open(sys.argv[1], "w"))
if PR:
    with open(sys.argv[1] + ".prof.txt", "w") as f: pstats.Stats(PR, stream=f).sort_stats("tottime").print_stats(18)
