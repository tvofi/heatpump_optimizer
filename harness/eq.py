"""Reviewer's instrument: the seven changed functions, base against head, exec'd from each tree's own source."""
import ast, sys, timeit, warnings, itertools, types
from collections.abc import Mapping, Sequence
from typing import Any
import numpy as np
base, head = sys.argv[1:3]
P = "custom_components/heatpump_optimizer/"
class Requirement(np.ndarray): pass
FN = {"coordinator": "_liquid_fraction", "dhw_planner": "hot_water_gaps", "runs": "running_share", "setup_history": "_kept",
      "valve_store": "wood_share", "zone_learning": "_mean_of", "zone_solver": "_binding"}
def load(root, mod, name):
    t = ast.parse(open(f"{root}/{P}{mod}.py").read())
    f = next(n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == name)
    ns = {"np": np, "Any": Any, "Mapping": Mapping, "Sequence": Sequence, "SHORTFALL_K": 0.05, "SNOW_CM_PER_MM_WATER": 0.7,
          }
    k = ast.parse(open(f"{root}/{P}const.py").read())
    for n in k.body + t.body:  # module constants the function's defaults or body name
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            try: exec(compile(ast.Module([n], []), mod, "exec"), ns)
            except Exception: pass
    for h in [t, k]: pass
    ns.setdefault("SHORTFALL_K", 0.05)
    exec(compile(ast.Module([n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == "floor_kw"] + [f], []), mod, "exec"), ns)
    return ns[name]
F = {m: (load(base, m, n), load(head, m, n)) for m, n in FN.items()}
def run(f, a, k):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try: r = f(*a, **k)
        except Exception as e: return ("raise", type(e).__name__, str(e)), None, len(w)
    return None, r, len(w)
def same(x, y):
    ex, rx, wx = x; ey, ry, wy = y
    if ex or ey or wx != wy: return ex == ey and wx == wy
    if type(rx) is not type(ry): return False
    if rx is None: return True
    a, b = np.asarray(rx), np.asarray(ry)
    return (a.dtype, a.shape, a.strides, a.flags.owndata, a.flags.writeable) == (b.dtype, b.shape, b.strides, b.flags.owndata, b.flags.writeable) and a.tobytes() == b.tobytes()
rng = np.random.default_rng(0); nan, inf = np.nan, np.inf
V = [np.array([]), np.array(3.0), 3.0, np.array([0.0, nan, inf, -inf, -0.0, 2.5]), rng.normal(20, 15, 6), rng.normal(1, 1, (3, 6)),
     np.arange(6), np.arange(6, dtype=np.float32), [1, 2, 3, 4, 5, 6], np.asfortranarray(rng.random((6, 6))), rng.random(12)[::2],
     rng.random(6).view(Requirement), np.ma.array(rng.random(6), mask=[0, 1, 0, 0, 1, 0]), np.array([None, 1.0], dtype=object), None, "x", np.zeros((0, 6))]
S = [types.SimpleNamespace(state=s) for s in ("on", "off", "x", "unknown")]
C = {"coordinator": [((a, b), {}) for a, b in itertools.product(V, V)],
     "dhw_planner": [((a, b), k) for a, b in itertools.product(V, V) for k in ({}, {"dead_band": 0.0})],
     "runs": [((a, f), {}) for a in V for f in (0.0, 1.5, -1.0, nan)],
     "valve_store": [((a, b, c, d), {}) for a, b in itertools.product(V, V) for c in (0.0, 35.0, V[4]) for d in (20.0, V[4])],
     "zone_solver": [((a, b), {}) for a in (rng.random((3, 7)), rng.random((1, 7)), np.full((3, 7), nan), np.zeros((3, 1)), np.zeros((0, 7)), rng.random(7), np.ones((2, 7)))
                     for b in (rng.random((3, 6)), np.ones((2, 6)), np.ones((1, 6)), 0.0, np.zeros((3, 0)), np.zeros((0, 6)))],
     "setup_history": [((o, r), {}) for o in ({}, {"away": "e1"}, {"away": "e1", "optimizer": "e2"}, {"optimizer": "e2", "away": "e1"})
                       for r in ({}, {"e1": S, "e2": S}, {"e1": S, "e2": S[:2]}, {"e1": [None, S[0]], "e2": [S[1], None]}, {"e1": [None], "e2": [None]})],
     "zone_learning": [((c,), {}) for c in ([], [V[4]], [V[4], V[3]], [V[4], V[0]], [V[0], V[0]], [V[6], V[6]], [V[7], V[7]], [V[3], V[3]], [V[5], V[5]],
                       [V[11], V[11]], [V[12], V[12]], [V[13], V[13]], [1.0, 2.0], [np.array([1, 0], bool)], (V[4], V[4]), np.stack([V[4], V[3]]),
                       np.stack([V[4], V[3]]).view(Requirement), np.ma.stack([V[12], V[12]]), [np.array(["a"])], [np.array([1 + 2j])], [np.array(["2026-01-01"], "M8[D]")])]}
bad = 0
for m, cs in C.items():
    rs = [(run(F[m][0], *c), run(F[m][1], *c)) for c in cs]
    d = [i for i, (x, y) in enumerate(rs) if not same(x, y)]
    print(f"{m}.{FN[m]}: {len(cs)} inputs, {sum(x[0] is not None for x, _ in rs)} raise at both ends, differ {len(d)}"); bad += len(d)
    for i in d: print("   DIFF", [type(a).__name__ for a in cs[i][0]], rs[i][0][:1], type(rs[i][0][1]), rs[i][1][:1], type(rs[i][1][1]))
w = np.where(np.ones(3) > 0, 1.0, 0.0); print("np.asarray(np.where(...)) is the same object:", np.asarray(w) is w, "| 0-d too:", np.asarray(z := np.where(True, 1.0, 0.0)) is z)
# null control: a planted value and dtype change must read as differ
print("control, planted copy-to-float32 seen:", not same((None, w, 0), (None, w.astype("f4"), 0)), "| planted 1 ulp seen:", not same((None, w, 0), (None, np.nextafter(w, 2), 0)))
a, b = rng.random(96), rng.random(97)
A = {"coordinator": (a, a), "dhw_planner": (a, b), "runs": (a, 1.5), "zone_learning": ([a, a, a],), "valve_store": (a, a, 35.0, a), "zone_solver": (rng.random((3, 97)), rng.random((3, 96)))}
for m, x in A.items():
    t = [min(timeit.repeat(lambda: f(*x), number=4000, repeat=9)) / 4000 * 1e9 for f in F[m]]
    print(f"{m}: {t[0]:.0f} ns base, {t[1]:.0f} ns head")
print("np.asarray on an ndarray: %.0f ns" % (min(timeit.repeat(lambda: np.asarray(a), number=100000, repeat=7)) * 1e4))
print("numpy", np.__version__, "python", sys.version.split()[0], "differ total", bad)
