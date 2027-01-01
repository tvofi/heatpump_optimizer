"""Each triaged mutant of emitter_learning.py beside the head, on inputs of the reviewer's own. Run from a checkout of the head."""
import copy, json, logging, os, subprocess, sys, types, warnings
os.environ.setdefault("OMP_NUM_THREADS", "1")
logging.disable(logging.ERROR); warnings.simplefilter("ignore")
sys.path[:0] = ["tests", "custom_components", "tests/hastub", "dev/audit/harnesses"]
import numpy as np
from harness import FakeEntry, FakeHass
import emitter_first_sample as h
from heatpump_optimizer import emitter_learning as el, emitters as em
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
SRC = open(el.__file__).read()
def build(name, old=None, new=None, src=SRC):
    if old: assert src.count(old) == 1, (name, src.count(old))
    m = types.ModuleType("heatpump_optimizer._rv_" + name); m.__package__ = "heatpump_optimizer"; m.__file__ = el.__file__
    sys.modules[m.__name__] = m
    exec(compile(src.replace(old, new) if old else src, name, "exec"), m.__dict__); return m
L1 = "    return min(max(nameplate / first, START_MIN), START_MAX)"
M = {"head": build("head"),
 "start:no-upper": build("s1", L1, "    return (max(nameplate / first, START_MIN))"),
 "start:no-lower": build("s2", L1, "    return min((nameplate / first), START_MAX)"),
 "moved:>=": build("mv", "if expected > 0.0 else 1.0", "if expected >= 0.0 else 1.0"),
 "parse:>MIN": build("p1", "(prior >= START_MIN)", "(prior > START_MIN)"),
 "parse:<MAX": build("p2", "(prior <= START_MAX)", "(prior < START_MAX)"),
 "evid:no-max": build("ev", "/ max(known, 1.0)", "/ (known)")}
OLD = build("v12", src=subprocess.run(["git", "show", "v12.0.0:custom_components/heatpump_optimizer/emitter_learning.py"], capture_output=True, text=True, check=True).stdout)
def params(house, **over):
    keys, ov = h.HOUSES[house]
    c = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={k: v for k, v in {**h.ENTRY, **keys}.items() if v is not None}, entry_id="h"))
    p = copy.deepcopy(c._thermal_model.params)
    for k, v in {**ov, **over}.items(): setattr(p, k, v)
    return p
def sample(m, p, k, n, hour, tank, cap=5.0, pump=0.0):
    nz = len(m.zone_specs(p))
    return m.Sample(hour=hour, tank_c=tank, outlet_c=tank, rooms_c=(21.0,) * nz, outdoor_c=-5.0, pump_heat_kw=pump, pump_on=False,
        has_heat_meter=False, has_outlet=True, tank_capacity_kwh_per_k=cap, tank_loss_kw=0.0, house_loss_scale=1.0,
        exchange_kw_per_k=((0.0,) * nz,) * nz, water_moves=(True,) * nz, thermostat_open=(None,) * nz, separable=(True,) * nz)
def learn(m, p, hours=60, fall=0.3):
    lr = m.EmitterLearner(); lr.ensure_specs(p); t = 45.0
    for i in range(hours):
        lr.observe(p, sample(m, p, 0, 0, float(i), t)); t -= fall
        if t < 32: t = 45.0
    return lr
def show(lr, p):
    u = lr.in_use(p)
    return f"n={lr.count}/{sum(lr.zone_counts)} start={[float(f'{x:.4g}') for x in lr._prior_scales]} strengths={[float(f'{x:.4g}') for _, x in u[0]]} ev={u[1]!r}"
def attempt(f):
    try: return f()
    except Exception as e: return f"RAISES {type(e).__name__}: {e}"
def cycle(m, p):
    lr = learn(m, p); a = show(lr, p); rec = json.loads(json.dumps(lr.as_dict()))
    back = m.EmitterLearner(); back.load(rec, p); return a + "\n      reload " + show(back, p)
if __name__ == "__main__":
    for name, over in (("one-zone radiators", {}), ("one-zone radiators", {"max_electrical_power": 0.0}), ("two-zone radiators/floor", {"max_electrical_power": 0.0}),
                       ("one-zone radiators", {"max_electrical_power": 1e6}), ("one-zone radiators", {"heat_loss_coefficient": 1e-5}), ("one-zone radiators", {"heat_loss_coefficient": 0.0}),
                       ("two-zone radiators/radiators", {"upper_floor_heat_loss": 0.0})):
        try: p = params(name, **over); sp = el.zone_specs(p)
        except Exception as e: print(name, over, "SETUP", repr(e)); continue
        print(f"\n## {name} {over}: first={[s.first_total for s in sp]} start={[s.start for s in sp]}")
        for k, m in M.items():
            if k.startswith("moved"): continue
            print(f"  {k:15}", attempt(lambda: cycle(m, p)))
    print("\n## records of v12.0.0, no sample and 1e-9 of one; and one put exactly on the old prior")
    for name in ("one-zone radiators", "two-zone radiators/floor", "two-zone floor/floor"):
        p = params(name); o = OLD.EmitterLearner(); o.ensure_specs(p); o._prior_ok = 1
        rec = json.loads(json.dumps(o.as_dict())); n = len(rec["precision"])
        ex = copy.deepcopy(rec); ex["precision"] = (np.eye(n) / el.PRIOR_REL_SD ** 2).tolist(); ex["rhs"] = [1 / el.PRIOR_REL_SD ** 2] * n
        print(name, "writer's precision", rec["precision"], "exact", 1 / el.PRIOR_REL_SD ** 2)
        for lab, r in (("written", rec), ("exact", ex)):
            for k in ("head", "moved:>="):
                def go():
                    lr = M[k].EmitterLearner(); lr.load(r, p); return show(lr, p)
                print(f"  {lab:8}{k:10}", attempt(go))
    print("\n## evidence over old and new records: least value seen")
    rng = np.random.default_rng(1)
    for k in ("head", "evid:no-max"):
        lo, cnt, neg, diff = 1.0, 0, 0, 0.0; rng = np.random.default_rng(1)
        for name in ("one-zone radiators", "two-zone radiators/floor", "two-zone fans/floor"):
            p = params(name)
            for i in range(150):
                o = OLD.EmitterLearner(); o.ensure_specs(p); n = len(o.zone_ids); hv = rng.uniform(0, 1, n) * 10.0 ** rng.uniform(-9, 1)
                o.A = o.A + np.outer(hv, hv); o.B = o.B + hv * float(hv @ rng.uniform(0, 2, n)); o.count = 1
                lr = M[k].EmitterLearner(); lr.load(json.loads(json.dumps(o.as_dict())), p); e = lr.in_use(p)[1]
                lo = min(lo, e); neg += e < 0; cnt += 1
        print(f"  {k:12} records {cnt} least {lo!r} below zero {neg}")
