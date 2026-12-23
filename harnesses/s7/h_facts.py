#!/usr/bin/env python3
"""D5-s7-01, one executed check per fact. Usage: python3 h_facts.py ROOT  (writes rows01.tsv beside itself).
Metric: quoted comment sentences of tests/features.py that the tree at ROOT contradicts (C1) or cannot resolve (C2).
verdict: false = the sentence is false/unresolvable (finding row confirmed); holds = it is right; gone = quote absent."""
import ast, inspect, math, os, re, sys
from pathlib import Path
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve(); here = Path(__file__).resolve().parent
os.chdir(root); sys.path[:0] = [str(root / p) for p in ("tests", "tests/hastub", "custom_components")]
from heatpump_optimizer import climate, const, freq_control, dhw_planner, optimizer, thermal_model, flow_meter, inputs, coordinator  # noqa
C = root / "custom_components/heatpump_optimizer"
raw = (root / "tests/features.py").read_text().splitlines()
norm, lineof = "", []
for i, l in enumerate(raw, 1):
    t = " ".join(re.sub(r"^\s*#+:?", "", l).split()) + " "
    norm += t; lineof += [i] * len(t)
def where(q):
    k = norm.find(" ".join(q.split()))
    return lineof[k] if k >= 0 else None
rows = []
def row(fid, q, check, observed, false, kind="text", note=""):
    ln = where(q)
    rows.append((fid, "tests/features.py", ln or "-", q, check, observed, "gone" if ln is None else ("false" if false else "holds"), kind, note))

# 1 frequency ratio bound
m = freq_control.FrequencyMap(); m.observe(40.0, 44.0, 20.0, 120.0)
row("01.01", "a ratio above FREQ_MAX_KW_PER_HZ (1.5", "const + observe(40 Hz, 44 kW = 1.1 kW/Hz)", f"const={freq_control.FREQ_MAX_KW_PER_HZ}; 1.1 folded={bool(m.buckets)}", freq_control.FREQ_MAX_KW_PER_HZ != 1.5)
# 2 default tank: the referent is the golden fixture _q_solve builds on, not the product default
from golden import make
v = make(dhw=True, price_profile="flat")["optimizer"].model.params.dhw_tank_volume
row("01.02", "on the default 300 L tank", "golden.make(dhw=True, flat) params.dhw_tank_volume (the _mk_golden the unit sits on)", f"fixture={v} L; product DEFAULT_DHW_TANK_VOLUME={const.DEFAULT_DHW_TANK_VOLUME}", v != 300.0, note="finder compared the wrong referent")
src, first = inspect.getsourcelines(climate.HeatPumpOptimizerClimate.async_set_temperature)
cl = (C / "climate.py").read_text().splitlines()
for fid, q in (("01.03", "through the climate entity's set_temperature path (climate.py:281)"), ("01.04", "the thermostat's set_temperature (climate.py:281)")):
    row(fid, q, "inspect.getsourcelines(async_set_temperature)", f"spans {first}-{first+len(src)-1}; line 281 is {cl[280].strip()!r}", not first <= 281 < first + len(src))
tm = (C / "thermal_model.py").read_text()
guards = [n.lineno for n in ast.walk(ast.parse(tm)) if isinstance(n, ast.If) and ast.unparse(n.test) == "wind_speeds is None"]
row("01.05", "`thermal_model.py:2716 GUARD_OFF` (`if wind_speeds is None:` -> `if False:`)", "AST: If statements testing 'wind_speeds is None'; line 2716", f"if-guards at {guards}; line 2716 is {tm.splitlines()[2715].strip()[:60]!r}", 2716 not in guards, note="quoted CI report; neither the line nor the if-statement exists now")
def maxcalls(p, pred):
    return [n.lineno for n in ast.walk(ast.parse((C / p).read_text())) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "max" and pred(ast.unparse(n))]
hits = [(p.name, l) for p in C.glob("*.py") for l in maxcalls(p.name, lambda s: re.fullmatch(r"max\((\w+\.)*ua(_kw_per_c)?, 1e-06\)", s))]
row("01.06", "Three planner methods read it as `max(ua, 1e-6)`", "AST over the integration for max(ua, 1e-6)", f"calls={hits}", not hits)
mass = const.POSITIVE_PARAM_FLOOR * const.WATER_SPECIFIC_HEAT
row("01.07", "1e-6 kWh/K is 8.62e-04 L -- two orders under it", "POSITIVE_PARAM_FLOOR*c_p/1e-6", f"ratio={mass/1e-6:.2f}, log10={math.log10(mass/1e-6):.2f}", math.log10(mass / 1e-6) < 1.5)
opt_defs = {n.name for n in ast.walk(ast.parse((C / "optimizer.py").read_text())) if isinstance(n, ast.FunctionDef)}
def seam(fid, name, note=""):
    home = [p.name for p in C.glob("*.py") if re.search(rf"def {name}\b", p.read_text())]
    row(fid, f"optimizer.py:{name}", "AST defs of optimizer.py; hasattr(HeatPumpOptimizer)", f"defined in {home}; on HeatPumpOptimizer={hasattr(optimizer.HeatPumpOptimizer, name)}", name not in opt_defs, note=note)
for i, n in enumerate(("_dhw_window_floors", "_plan_dhw_min_cost", "_repair_dhw_floor", "_plan_dhw_cheapest_first", "_clamp_dhw_to_capacity")):
    seam(f"01.{8+i:02d}", n)
def names(skip="tests/features.py"):
    for p in root.rglob("*.py"):
        r = p.relative_to(root).as_posix()
        if p.is_file() and r != skip and r.split("/")[0] in ("custom_components", "tools", "tests"):
            yield r, p.read_text()
ident = lambda nm: [r for r, s in names() if re.search(rf"\b{nm}\b", s)]
row("01.13", "exceeds EULER_STABILITY_MAX_RATIO", "identifier search over custom_components, tools, tests; production const", f"defined/used in {ident('EULER_STABILITY_MAX_RATIO')}; EULER_MONOTONE_MAX_RATIO={getattr(thermal_model, 'EULER_MONOTONE_MAX_RATIO', None)}", not ident("EULER_STABILITY_MAX_RATIO"))
row("01.14", "as ``_feedback_sent`` leaves it", "identifier search", f"found in {ident('_feedback_sent')}", not ident("_feedback_sent"))
pp = "tools/audit/w5-partition/partition.py"
row("01.15", f"enumerated by {pp} at this", "path existence", f"exists={(root/pp).exists()}; tools/coverage/partition.py exists={(root/'tools/coverage/partition.py').exists()}", not (root / pp).exists(), note="sentence is qualified 'at this branch's merge base': true as history, unresolvable as a path")
rca = root / "dev/audit/rca/R9-N-future-instant.md"
t = rca.read_text() if rca.exists() else ""
row("01.16", "(the RCA's repro_loaders.py shape", "the RCA of this block: does it name the script and say where it is", f"RCA names evidence/repro_loaders.py={'evidence/repro_loaders.py' in t}; says not in tree={'not in the tree' in t}", "evidence/repro_loaders.py" not in t, note="C2 git grep finds it; the unit attributes it to the RCA, which records it as out of tree")
for fid, q in (("01.17", "(BLOCKED.md departure A,"), ("01.18", "Carry 6 (BLOCKED.md departure B1,")):
    row(fid, q, "file BLOCKED.md anywhere in the tree", f"files={[p.name for p in root.rglob('BLOCKED.md')]}", not list(root.rglob("BLOCKED.md")), note="C2 only; a seat's branch-root file")
d = "dev/programme/designs/R10-CEILING-PROBE.md"
row("01.19", "the design is dev/programme/designs/ R10-CEILING-PROBE.md", "path existence", f"exists={(root/d).exists()}", not (root / d).exists(), note="C2 only; lives on an archive/design ref named in the roster")
from harness import FakeHass, FakeState
from homeassistant.util import dt as dt_util
now = dt_util.utcnow(); st = lambda v, u: FakeState(v, unit=u, last_updated=now)
base = {const.CONF_FLOW_METER_ENTITY: "sensor.flow", const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup", const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret"}
states = {"sensor.flow": st("15.0", "L/min"), "sensor.sup": st("35.0", "°C"), "sensor.ret": st("30.0", "°C"), "sensor.x": st("2.0", "kW")}
got = {}
for k in (const.CONF_POWER_ENTITY, const.CONF_COMPRESSOR_FREQ_SENSOR):
    cfg = {**base, k: "sensor.x"}; got[k] = flow_meter.read_heat_output_kw(inputs.InputReader(FakeHass(states), cfg), cfg)
row("01.20", "a power or frequency signal outranking the meter", "read_heat_output_kw beside each signal (learner level: h_suite PROBE fm_beside)", f"{got}", all(v is not None for v in got.values()), note="the suite's own comment below says they no longer outrank")

# facts the finder did not count
seam("01.M1", "_dhw_coil_wood_forecast", "sixth moved method in the same list")
clamp = ast.parse(inspect.getsource(dhw_planner.DhwPlanner._clamp_dhw_to_capacity).replace("\n    ", "\n").lstrip())
eps = [n.value for n in ast.walk(clamp) if isinstance(n, ast.Constant) and n.value == 1e-6]
floors = [ast.unparse(n) for n in ast.walk(clamp) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "max" and "capacity" in ast.unparse(n)]
for fid, q in (("01.M2", "The clamp's `1e-6` is the one floor kept"), ("01.M3", "_clamp_dhw_to_capacity THRESHOLD -- recorded, kept")):
    q2 = q if fid == "01.M2" else "THRESHOLD -- recorded, kept"
    row(fid, q2, "AST of _clamp_dhw_to_capacity: 1e-6 literals and max() on capacity", f"1e-6 literals={eps}; floors={floors}", not eps and not floors, "both", "the floor was removed; the check 'kept as a guard' tests a literal of its own")
sites = []
for p in C.glob("*.py"):
    sites += [(p.name, n.lineno) for n in ast.walk(ast.parse(p.read_text())) if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call) and getattr(n.exc.func, "id", getattr(n.exc.func, "attr", "")) in ("ServiceValidationError", "HomeAssistantError")]
row("01.M4", "Each of the 13 raise sites is driven", "AST count of ServiceValidationError/HomeAssistantError raises", f"raise sites={len(sites)}", len(sites) != 13, note="hit coverage in h_suite PROBE raise_sites")
row("01.M5", "The thirteenth site is the coordinator's", "same count", f"raise sites={len(sites)}", len(sites) != 13, note="ordinal of a stale count")
row("01.M6", "The outranked arm configures the pump's power meter", "labels of _FM_ARMS in the file", "no arm label names an outranking signal", not re.search(r'\("[^"]*outrank[^"]*",', "\n".join(raw)))
row("01.M7", "spending a stale, negative or outranked reading", "see 01.20", f"{got}", all(v is not None for v in got.values()))
(here / "rows01.tsv").write_text("".join("\t".join(str(x).replace("\t", " ") for x in r) + "\n" for r in rows))
for r in rows: print(r[0], r[6], r[2], r[5][:150])
core = [r for r in rows if "M" not in r[0]]
print("RESULT finder_facts_false", sum(r[6] == "false" for r in core), "of", len(core), "| extra_false", sum(r[6] == "false" for r in rows if "M" in r[0]))
