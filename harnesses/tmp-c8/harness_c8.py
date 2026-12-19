#!/usr/bin/env python3
"""D5-k3-c8 harness: comment units in coordinator.py that the code they sit on contradicts (C1).

Run from the worktree root:  python3 <this> [path/to/coordinator.py] [--null]
Count key: one per unit whose stated fact an AST/source check of the code it names refutes.
Prints one line per check and `RESULT contradicted=<n>`. --null runs the same kinds of checks
on units that are true (counts, positions, numbers) and must print 0.
"""
import ast, re, sys
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith("--")]
path = Path(args[0] if args else "custom_components/heatpump_optimizer/coordinator.py")
pkg = Path("custom_components/heatpump_optimizer")
src = path.read_text()
tree = ast.parse(src)
lines = src.splitlines()


def node(name, cls=None):
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == name:
            return n
    raise KeyError(name)


def doc(name):
    return " ".join((ast.get_docstring(node(name)) or "").split())


def body(name):
    n = node(name)
    return "\n".join(lines[n.lineno - 1:n.end_lineno])


def check_restored():
    d = doc("_restored_stores")
    ret = [s for s in ast.walk(node("_restored_stores")) if isinstance(s, ast.Return)][0].value
    saves = sum(isinstance(s, ast.Await) for s in ast.walk(node("_async_save_restored")))
    return "_async_save_restored`` writes" in d and len(ret.elts) > saves, f"stores={len(ret.elts)} saves={saves}"


def check_forecast_arrays():
    fields = [s for s in node("ForecastArrays").body if isinstance(s, ast.AnnAssign)]
    return "seven series" in doc("ForecastArrays") and len(fields) != 7, f"fields={len(fields)}"


def check_open_meteo_position():
    return ("aligns by *position*" in doc("_apply_open_meteo")
            and "bisect_right(starts" in body("_weather_series")), "weather_series aligns by timestamp"


def check_forecast_property():
    calls = 0
    for f in pkg.glob("*.py"):
        calls += len(re.findall(r"_forecast_arrays\(\s*\)", f.read_text()))
    prop = re.search(r"def forecast\(self\)", src) is not None
    return "plain forecast property" in doc("_forecast_arrays") and calls == 0 and not prop, f"noarg_calls={calls} property={prop}"


def check_peak_guard_above():
    a, b = node("_async_setup_defrost_watch").lineno, node("_async_setup_peak_guard").lineno
    return "peak guard above" in doc("_async_setup_defrost_watch") and b > a, f"defrost@{a} peak_guard@{b}"


def check_three_things():
    raw = ast.get_docstring(node("async_simulate")) or ""
    bullets = len(re.findall(r"^\s*\* ", raw, re.M))
    return "Three things matter" in raw and bullets != 3, f"bullets={bullets}"


def check_tail_boost():
    n = node("_tail_freeze")
    code = "\n".join(lines[n.body[1].lineno - 1:n.end_lineno])
    return "boost line above this return" in doc("_tail_freeze") and "boost" not in code, "no boost in body"


def check_moments():
    b = body("_fold_solar_aperture")
    resets = re.findall(r'm\["(\w+)"\] = 0\.0', b)
    return "the moments" in b and len(resets) < 4, f"reset={resets}"


def check_lift_key():
    cop_law = (pkg / "cop_law.py").read_text()
    return '``(factor, "lift")``' in (ast.get_docstring(node("_watch_lift")) or "") and '"maplift"' in cop_law, "lift_curve can answer maplift"


def check_third_nameplate():
    d = doc("_fold_flow_lift")
    return "third of nameplate" in d and "power_floor_kw" in body("_fold_flow_lift") and "max_electrical_power" not in body("_fold_flow_lift"), "floor is draw_range.power_floor_kw"


def check_clip_below():
    return "clip below" in doc("_fold_internal_gains") and "clip" not in body("_fold_internal_gains").split('"""')[-1], "no clip in method"


def check_pins():
    d = doc("_dhw_probe_temperature")
    return "PINS the last good value" in d and "_open_loop_plan_value" in body("_seed_store"), "seed falls to the plan trajectory"


def check_unwind():
    return "snapshot/unwind" in body("_track_curve_comfort") and "nothing is unwound" in doc("SolveRecord"), "record: nothing unwound"


def check_dangling_header():
    for i, l in enumerate(lines):
        if "What-if simulator (item 21)" in l:
            nxt = next(x for x in lines[i + 1:] if x.strip())
            return nxt.lstrip().startswith("def "), "next line: " + nxt.strip()[:30]
    return False, "absent"


def null_checks():
    out = []
    ctx = [s for s in node("CoordinatorContext").body if isinstance(s, ast.AnnAssign)]
    out.append(("five_hubs", "five hubs" in (ast.get_docstring(node("CoordinatorContext")) or "") and len(ctx) != 5, f"fields={len(ctx)}"))
    keys = [k for k in ast.walk(node("_energy_totals_view")) if isinstance(k, ast.Dict)][0].keys
    out.append(("six_accumulators", "six" in doc("_energy_totals_view") and len(keys) != 6, f"keys={len(keys)}"))
    m = re.search(r"PLAN_STALE_INTERVALS = (\d+)", src); f = re.search(r"PLAN_STALE_FLOOR_MINUTES = ([\d.]+)", src)
    out.append(("stale_three_90", "three solve cycles (min 90 min)" in doc("_plan_is_stale") and (m.group(1), float(f.group(1))) != ("3", 90.0), f"{m.group(1)},{f.group(1)}"))
    return out


checks = [check_restored, check_forecast_arrays, check_open_meteo_position, check_forecast_property,
          check_peak_guard_above, check_three_things, check_tail_boost, check_moments, check_lift_key,
          check_third_nameplate, check_clip_below, check_pins, check_unwind, check_dangling_header]
rows = null_checks() if "--null" in sys.argv else [(c.__name__, *c()) for c in checks]
n = 0
for name, bad, note in rows:
    n += bool(bad)
    print(f"{'CONTRADICTED' if bad else 'ok':12} {name}: {note}")
print(f"RESULT contradicted={n}")
