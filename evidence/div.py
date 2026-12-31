"""div.py <tree> <arm>: house 72 with the division in _to_ceiling as it stands / guarded / wrong on purpose; every return value and plan is hashed."""
import os, sys, json, hashlib, warnings, logging
tree, arm = os.path.abspath(sys.argv[1]), sys.argv[2]
os.chdir(tree); sys.path[:0] = [tree + "/tests/hastub", tree + "/tests", tree]
import numpy as np, setup_outcomes as S
from custom_components.heatpump_optimizer import dhw_charges as D
import inspect
ALL = [v for m in list(sys.modules.values()) for v in list(vars(m).values()) if isinstance(v, type) and "_to_ceiling" in vars(v)]
ALL = list({id(v): v for v in ALL}.values()); cls = next(v for v in ALL if "_rise" in vars(v)); print("classes", [(v.__module__, v.__qualname__) for v in ALL], "subclasses", cls.__subclasses__(), file=sys.stderr)
rise, ceil = cls._rise, cls._to_ceiling; stat = {"calls": 0, "zero_rise": 0, "inf_fills": 0, "neg": 0}; h = hashlib.sha256()
import traceback
real_warn = []
def _rise(self, k, temp, level):
    r = rise(self, k, temp, level)
    if getattr(self, "_in", False):
        a = np.asarray(r, float); stat["zero_rise"] += int((a == 0).sum()); stat["neg"] += int((a < 0).sum())
        if arm == "guarded": r = np.where(a == 0, 1e-300, a)          # a finite, huge share: never a fill
        self._z = a == 0
    return r
def _to(self, k, temp):
    self._in = True
    try: p, f = ceil(self, k, temp)
    finally: self._in = False
    stat["calls"] += 1; stat["inf_fills"] += int((np.asarray(f) & self._z).sum())
    if arm == "wrong": f = np.asarray(f) | self._z; p = np.where(self._z, self.levels[-1], p)
    h.update(np.asarray(p, float).tobytes()); h.update(np.asarray(f).tobytes()); return p, f
cls._rise, cls._to_ceiling = _rise, _to
logging.disable(logging.CRITICAL); warnings.simplefilter("always")
def show(m, c, f, l, *a, **k):
    if "divide" in str(m) and not real_warn: real_warn.append("".join(traceback.format_stack(limit=14)))
warnings.showwarning = show
row = S.M.houses()["houses"][72]; _, _, spec = S.M.load_population()
o = S.run_house(72, row, spec)
g = lambda x: {k: x.get(k) for k in ("status", "kwh", "dhw_kwh", "max_tot")} if x else None
print("first warning", (real_warn or ["none"])[0], file=sys.stderr); print(json.dumps({"arm": arm, "outputs": h.hexdigest()[:16], **stat, "main": g(o), "cold": g(o.get("cold_rerun")), "twin": g((o.get("twin") or {}).get("twin_res"))}))
