"""Round 2's own cases: parameters rebuilt from __dict__, copied, pickled, or assigned before the first plant, each edited
on either side and compared with a fresh model; and the size of the parameters' dict at each step of their life.
arg2 nodrop: an assignment leaves the stamp alone (the harness's own perturbation)."""
import sys; from common import *; load(sys.argv[1])
import pickle, collections
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters as P
if sys.argv[2:] == ["nodrop"]: P.__setattr__ = object.__setattr__
real = copy.deepcopy; n = collections.Counter(); bad = collections.defaultdict(list)
def raw(p):
    q = object.__new__(P); q.__dict__.update(p.__dict__); return q
def ctor(p): return P(**{k: v for k, v in p.__dict__.items() if not k.startswith("_")})
def pick(k): return lambda p: pickle.loads(pickle.dumps(p, k))
MAKE = dict(raw=raw, ctor=ctor, copy=copy.copy, deepcopy=real, replace=dataclasses.replace, **{f"pickle{k}": pick(k) for k in range(2, 6)})
FLD = ("room_thermal_mass", "slab_thermal_mass", "heat_loss_coefficient", "slab_heat_transfer", "buffer_tank_volume", "max_electrical_power", "tank_room_temp", "lower_floor_heat_loss")
def chk(kind, what, m):
    f = ThermalModel(ctor(real(m.params))); n[kind] += 1
    if out(m, S, False, STEPS[:2]) != out(f, S, False, STEPS[:2]): bad[kind].append(f"{H}:{what}")
for H, mk, S in houses():
    for k, mkq in MAKE.items():
        for warm in (0, 1):               # the source stepped before it is copied, or never
            for fld in FLD:
                for order in ("assign, step", "step, assign", "swap in, assign"):
                    p = mk(); m = ThermalModel(p)
                    if warm: m.simulate_step(S, 1.0, 0.0)
                    q = mkq(p); m2 = ThermalModel(q) if order != "swap in, assign" else m
                    if order == "step, assign": m2.simulate_step(S, 1.0, 0.0)
                    if order == "swap in, assign": m2.params = q; m2.simulate_step(S, 1.0, 0.0)
                    setattr(q, fld, getattr(q, fld) * 1.6); w = f"{k} warm{warm} {fld} {order}"
                    chk("copy edited", w, m2); m3 = ThermalModel(p); chk("source untouched", w, m3)
                    setattr(p, fld, getattr(p, fld) * 0.6); chk("source edited", w, m3); chk("copy after source", w, m2)
                    m3.params = q; chk("swapped", w, m3); m3.params = p; chk("swapped back", w, m3)
    for fld in FLD:                        # assigned before the first plant, one and two assignments, then again after
        p = mk(); setattr(p, fld, getattr(p, fld) * 1.3); assert "_stamp" not in p.__dict__ ; m = ThermalModel(p); chk("before first plant", fld, m)
        setattr(p, fld, getattr(p, fld) * 1.3); chk("and after it", fld, m)
p = mk(); a = len(p.__dict__); m = ThermalModel(p); b = len(p.__dict__); m.simulate_step(S, 1.0, 0.0); c = len(p.__dict__); p.slab_heat_transfer = 0.9; d = len(p.__dict__); m.simulate_step(S, 1.0, 0.0); e = len(p.__dict__)
print("dict size made/model/stepped/assigned/stepped", a, b, c, d, e, "extra keys", [k for k in p.__dict__ if k.startswith("_")])
for k in n: print(f"{k:20} checks {n[k]:5} STALE {len(bad[k])} {bad[k][:3]}")
print("TOTAL", sum(n.values()), "STALE", sum(map(len, bad.values())))
