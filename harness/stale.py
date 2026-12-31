"""Reviewer's staleness harness. Oracle: a fresh ThermalModel on a deepcopy of the parameters as they stand, same
emitter factor. arg2: none | nodrop (assignment keeps the stamp) | nowatch (in-place edits unseen): the harness's own perturbations."""
import sys; from common import *; load(sys.argv[1])
import pickle, threading, random, collections
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters as P
from heatpump_optimizer import zone_physics as zp, defrost, emitters
from dataclasses import fields, replace
pert = sys.argv[2] if len(sys.argv) > 2 else "none"
from operator import attrgetter
BLIND = attrgetter("two_zone_enabled")
if pert == "nodrop": P.__setattr__ = object.__setattr__
if pert == "nowatch":
    _i = zp._PreparedPlant.__init__
    def init(self, m, e): _i(self, m, e); self.watch = BLIND; self.seen = BLIND(self.params)
    zp._PreparedPlant.__init__ = init
bad, n, moved = collections.defaultdict(list), collections.Counter(), collections.Counter()
FAST = STEPS[:3]
def fresh(m):
    f = ThermalModel(copy.deepcopy(m.params)); f._emitter_factor = m._emitter_factor; return out(f, STATE, BATCH, FAST)
def check(kind, what, m, before=None):
    try: want = fresh(m)
    except Exception as e: want = type(e).__name__
    try: got = out(m, STATE, BATCH, FAST)
    except Exception as e: got = type(e).__name__
    n[kind] += 1
    if want != before: moved[kind] += 1
    if got != want: bad[kind].append(f"{H}:{what}")
def news(name, v, p):
    if isinstance(v, bool): return [not v]
    if name == "zone_groups": return [tuple(replace(z, ua_share=z.ua_share * 1.7) for z in v), v[:-1]] if v else []
    if name == "zone_loss_ratios": return [tuple(x * 1.3 + 0.01 * i for i, x in enumerate(v))] if v else []
    if name == "mixing_valve_mode": return ["none" if v != "none" else "manual"]
    if name in ("upper_floor_emitter", "lower_floor_emitter"): return [k for k in emitters.LAWS if k != v]
    if name == "topology_layout_override": return ["single_tank_valve", "no_valve"]
    if name == "defrost_derate": return [defrost.DefrostDerate()]
    if name in ("internal_gains_profile", "dhw_hourly_draw_pattern"): return [[0.7] * 24, tuple([0.7] * 24)]
    if name == "upper_slab_fit": return [(1.4, 0.8)]
    if name in ("emitter_output", "zone_open_parts"): return [tuple((z.group_id, 0.6) for z in p.zone_groups) or (("upper", 0.6), ("lower", 0.8))]
    if name == "zone_water_moves": return [tuple((z.group_id, i % 2 == 0) for i, z in enumerate(p.zone_groups)) or (("upper", False),)]
    if isinstance(v, (int, float)): return [v * 1.37 + 0.013]
    if v is None and name in ("pump_max_outlet_c", "coupling_phi", "buffer_room_current", "ambient_humidity", "dhw_inlet_current"): return [12.0]
    return []
def edit_inside(v):
    """every in-place edit of a mutable value, one at a time, nested ones too"""
    import numpy as np
    if isinstance(v, list):
        if v:
            yield "l[-1]", lambda: v.__setitem__(-1, v[0] if v[-1] != v[0] else 0.5)
            yield "l[:]", lambda: v.__setitem__(slice(None), [0.9] * len(v))
            for x in v: yield from edit_inside(x)
        yield "append", lambda: v.append(v[-1] if v else 1.0)
        yield "clear", v.clear
    elif isinstance(v, dict):
        for k in list(v): yield f"d[{k}]", lambda k=k: v.__setitem__(k, 0.41); break
    elif isinstance(v, np.ndarray): yield "a[0]", lambda: v.__setitem__(0, 0.41)
    elif dataclasses.is_dataclass(v) and not v.__dataclass_params__.frozen:
        for f in fields(v):
            x = getattr(v, f.name); yield from ((f"{f.name}.{a}", b) for a, b in edit_inside(x))
            if isinstance(x, (int, float)): yield f"{f.name}=", lambda f=f, x=x: setattr(v, f.name, type(x)(x + 1))
def model(p, warm=True):
    m = ThermalModel(p)
    if warm: out(m, STATE, BATCH, FAST)
    return m
for H, mk, STATE in houses():
    BATCH = False
    base = model(mk()); b0 = fresh(base)
    for f in fields(P):
        if not f.compare: continue
        for v in news(f.name, getattr(mk(), f.name), mk()):
            m = model(mk()); setattr(m.params, f.name, v); check("assign", f.name, m, b0)
            try: fresh(m)
            except Exception: continue  # not a house the model accepts
            q = mk(); m = model(q); old = getattr(q, f.name); setattr(q, f.name, v); out(m, STATE, False, FAST[:1]); setattr(q, f.name, old); check("assign and back", f.name, m)
            try: r = replace(mk(), **{f.name: v})
            except Exception: continue
            m = model(mk()); m.params = r; check("replace()", f.name, m, b0)
    m = model(mk()); m._emitter_factor = 0.55; check("emitter factor", "", m, b0)
    # in place, with the containers the program and the tests hold
    def rich():
        p = mk(); p.internal_gains_profile = [0.1 + i * .01 for i in range(24)]; p.defrost_derate = defrost.DefrostDerate(); p.dhw_weekly_windows = [[] for _ in range(7)]; return p
    r0 = fresh(ThermalModel(rich()))
    for f in fields(P):
        for i, (nm, _) in enumerate(edit_inside(getattr(rich(), f.name))):
            p = rich(); m = model(p); list(edit_inside(getattr(p, f.name)))[i][1](); check("in place", f"{f.name}.{nm}", m, r0)
            # assigned after the plant was prepared (watch must follow a field that was None), then edited in place
            p = mk(); m = model(p); setattr(p, f.name, getattr(rich(), f.name)); out(m, STATE, False, FAST[:1]); list(edit_inside(getattr(p, f.name)))[i][1](); check("assigned then in place", f"{f.name}.{nm}", m)
            # equal parameters swapped in: the watched container is now another object
            p = rich(); m = model(p); m.params = copy.deepcopy(p); out(m, STATE, False, FAST[:1]); list(edit_inside(getattr(m.params, f.name)))[i][1](); check("equal swapped then in place", f"{f.name}.{nm}", m)
            # shared containers: copy.copy / replace keep the same list
            p = rich(); m = model(p); m2 = model(copy.copy(p)); list(edit_inside(getattr(p, f.name)))[i][1](); check("shared container", f"{f.name}.{nm}", m2, r0)
    # copies and pickles, of the parameters and of the model, edited on either side
    for nm, cp in (("copy", copy.copy), ("deepcopy", copy.deepcopy), ("pickle", lambda x: pickle.loads(pickle.dumps(x, 5))), ("replace", replace)):
        for fld in ("room_thermal_mass", "heat_loss_coefficient", "lower_floor_heat_loss", "buffer_max_temp", "buffer_tank_volume", "max_electrical_power"):
            for side in (0, 1):
                p = rich(); m = model(p); q = cp(p); (p, q)[side].__setattr__(fld, getattr(p, fld) * 1.4)
                check(f"params {nm}", f"{fld} own{side}", m); m.params = q; check(f"params {nm}", f"{fld} swapped{side}", m); m.params = p; check(f"params {nm}", f"{fld} back{side}", m)
                if nm == "replace": continue
                p = rich(); m = model(p); w = cp(m); (m, w)[side].params.__setattr__(fld, getattr(p, fld) * 1.4)
                check(f"model {nm}", f"{fld} old{side}", m); check(f"model {nm}", f"{fld} new{side}", w); check(f"model {nm}", f"{fld} old again{side}", m)
    # two sets of parameters alternating on one model; two models on one set
    a, b = mk(), mk(); b.heat_loss_coefficient *= 1.5; b.upper_floor_heat_loss *= 1.5; b.slab_heat_transfer *= 1.2
    m = model(a)
    for i in range(6):
        m.params = (b, a)[i % 2]; check("alternating", str(i), m)
        if i == 3: a.slab_thermal_mass *= 2; a.room_thermal_mass *= 2; a.upper_floor_thermal_mass *= 2
    p = mk(); m1, m2 = model(p), model(p); p.slab_heat_transfer *= 2; p.radiator_power_fraction = 0.7; check("two models, one set", "", m1); check("two models, one set", "", m2)
    # a write past __setattr__ : disclosed apart
    p = mk(); m = model(p); object.__setattr__(p, "slab_heat_transfer", p.slab_heat_transfer * 2); check("BYPASS object.__setattr__", "", m, b0)
    p = mk(); m = model(p); p.__dict__.update(slab_heat_transfer=p.slab_heat_transfer * 2); check("BYPASS __dict__", "", m, b0)
    # random walks, all kinds mixed
    BATCH = True; rng = random.Random(H); p = rich(); m = model(p); flds = [f.name for f in fields(P) if f.compare]
    for i in range(40):
        k = rng.randrange(6); fl = rng.choice(flds)
        if k <= 2:
            for v in news(fl, getattr(m.params, fl), m.params)[:1]:
                if fl != "zone_groups": setattr(m.params, fl, v)
        elif k == 3: m.params = rng.choice((copy.copy, copy.deepcopy, replace))(m.params)
        elif k == 4:
            e = list(edit_inside(m.params.defrost_derate)); e and rng.choice(e[:3])[1]()
        else: m.params.internal_gains_profile = [rng.random() for _ in range(24)]
        check("random walk", f"{i}:{k}:{fl}", m)
print("perturbation", pert)
for k in n: print(f"{k:32} checks {n[k]:5} moved {moved[k]:5} STALE {len(bad[k])} {bad[k][:4]}")
print("TOTAL", sum(n.values()), "STALE", sum(map(len, bad.values())))
