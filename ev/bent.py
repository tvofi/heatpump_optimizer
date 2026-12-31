"""usage: plans.py <tree> <out.json> [--control] : 18 scenarios + 25 seeded random houses, every number bit for bit."""
import sys, os, json, hashlib, dataclasses, enum, datetime as dt
import numpy as np
tree, out = sys.argv[1], sys.argv[2]
control = "--control" in sys.argv
os.chdir(tree); sys.path.insert(0, os.path.join(tree, "tests"))
src = open("tests/stress.py").read().split("# Build each distinct scenario once")[0]
g = {"__name__": "stress_head", "__file__": os.path.join(tree, "tests/stress.py")}
import types
m = types.ModuleType("stress_head"); m.__dict__.update(g); sys.modules["stress_head"] = m
exec(compile(src, g["__file__"], "exec"), m.__dict__)
build = m.build_case

def flat(x, p, o):
    if isinstance(x, enum.Enum): o[p] = repr(x)
    elif isinstance(x, (bool, str, type(None), int, np.integer, np.bool_)): o[p] = repr(x)
    elif isinstance(x, (float, np.floating)): o[p] = float(x).hex()
    elif isinstance(x, np.ndarray):
        for i, v in enumerate(x.tolist()): flat(v, f"{p}[{i}]", o)
    elif isinstance(x, dict):
        for k in sorted(x, key=repr):
            if "solve_time" not in str(k): flat(x[k], f"{p}.{k}", o)
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x): flat(v, f"{p}[{i}]", o)
    elif dataclasses.is_dataclass(x):
        for f in dataclasses.fields(x):
            if "solve_time" not in f.name: flat(getattr(x, f.name), f"{p}.{f.name}", o)
    elif isinstance(x, (dt.datetime, set, frozenset, range)): o[p] = repr(x)
    else: raise TypeError((p, type(x)))

combi = lambda mode: {"combi_store": mode}
cold = {"dhw_temperature": 25.0}
S = {}
for season in ("summer", "winter"):
    for tz in (False, True): S[f"sep_{season}_{1+tz}z"] = dict(season=season, two_zone=tz)
S["fuse_cap"] = dict(season="winter", power_cap_kw=3.0)
S["pin_off"] = dict(season="winter", pin_off_steps=(20, 21, 22))
S["cold_tank"] = dict(season="winter", state=cold)
S["cold_tank_cap"] = dict(season="winter", state=cold, power_cap_kw=1.2)
S["slab_house"] = dict(season="winter", building="heavy_old" if "heavy_old" in m.BUILDINGS else list(m.BUILDINGS)[-1])
S["radiator_house"] = dict(season="winter", building="light_new")
S["space_only"] = dict(season="winter", dhw=False)
for mode in ("layered", "uniform", "tank_in_tank"):
    for tz in (False, True): S[f"{mode}_{1+tz}z"] = dict(season="winter", two_zone=tz, config=combi(mode))
S["layered_cold_cap"] = dict(season="winter", config=combi("layered"), state=cold, power_cap_kw=1.2)
assert len(S) == 18
rng = np.random.default_rng(20261230)
pick = lambda seq: seq[int(rng.integers(len(seq)))]
for i in range(25):
    s = dict(season=pick(list(m.SEASONS)), building=pick([None, *m.BUILDINGS]), two_zone=bool(rng.integers(2)),
             dhw=bool(rng.integers(4)), tariff=bool(rng.integers(2)), pv=bool(rng.integers(2)),
             cycling=pick([0.0, 0.0, 0.05]), cop_scale=float(rng.uniform(0.8, 1.2)),
             state={"room_temperature": float(rng.uniform(18, 23)), "dhw_temperature": float(rng.uniform(25, 58))},
             power_cap_kw=pick([None, None, 1.2, 3.0]), pin_off_steps=pick([None, None, (8, 9), (40, 41, 42)]))
    mode = pick([None, None, "layered", "uniform", "tank_in_tank"])
    if s["dhw"] and mode: s["config"] = combi(mode)
    S[f"random_{i:02d}"] = s
if "--bent" in sys.argv:
    orig = m.ThermalParameters.from_config
    m.ThermalParameters.from_config = lambda cfg: dataclasses.replace(orig(cfg), emitter_evidence=1.0, upper_floor_emitter="radiators", lower_floor_emitter="floor", mixing_valve_mode="manual", buffer_tank_volume=200.0)
    S = {f"bent_{se}_{dh}": dict(season=se, two_zone=True, dhw=dh == "dhw") for se in ("winter", "winter_mild", "shoulder") for dh in ("dhw", "space")}
if control:
    S = {"sep_winter_1z": dict(S["sep_winter_1z"], cop_scale=1.0001)}
res = {}
for name, spec in S.items():
    run = build(**spec)
    o = {}
    flat(run["result"], "result", o)
    res[name] = {"values": o, "work": [run["solver_evals"], run["solver_calls"], run["solver_simulate_steps"]]}
    print(name, len(o), res[name]["work"], o.get("result.objective_value"), flush=True)
json.dump(res, open(out, "w"), sort_keys=True)
print("DONE", len(res))
