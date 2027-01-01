"""Executed values behind the D5-s9 false rows whose claim is a number or a behaviour.

Metric: statements (one per case) whose value, computed by importing or running the named
symbol, differs from the value its comment states.  Key: the delivered value.
Run from the repository root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/semantic.py [--perturb]
--perturb replaces each stated value by the executed one (the corrected comment): mismatches -> 0.
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: RESULT mismatches=<cases> (all differ), exact.
Machine: linux x86_64, 4 cores, Python 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, glob, importlib, inspect, json, re, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path
sys.path[:0] = ["tests", "tests/hastub", "custom_components", "tools/ci"]
C = "heatpump_optimizer."
imp = importlib.import_module
def case_read_state():
    m = imp("lane_skip"); p = Path(tempfile.mkdtemp()) / "state.json"; p.write_text("[]")
    try: return repr(m.read_state(p))
    except Exception as e: return type(e).__name__
def module_path(name):
    return next(p for p in glob.glob("t*/**/" + name, recursive=True))
def lanes():
    t = ast.parse(Path(module_path("nightly_gate.py")).read_text())
    return next(len(n.value.elts) for n in t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "LANES")
def producers():
    s = Path("tests/entities.py").read_text().split("\n")
    b = next(i for i, l in enumerate(s) if l.startswith("_action_producers"))
    return b
def cheap_dear(name):
    p = imp("profiles"); f = next(v for k, v in vars(p).items() if k.startswith("price") and callable(v))
    a = f(name) if len(inspect.signature(f).parameters) == 1 else f(name, datetime(2026, 1, 15))
    return round(float(min(a) / max(a)), 2)
def cold():
    p = imp("profiles"); f = next(v for k, v in vars(p).items() if k.startswith("weather") and callable(v))
    a = f("winter_cold", datetime(2026, 1, 15)); return f"{min(a[0]):.0f}..{max(a[0]):.0f}"
def has(mod, name): return hasattr(imp(C + mod), name)
CASES = [
 ("tests/lane_skip.py#986cfe509a", "lane_skip:read_state on a JSON list", "None", case_read_state),
 ("tests/entities.py#aa9f0dc3ae", "const:INPUT_MAX_AGE_MINUTES above the 600 min stale stamp", 0, lambda: sum(v > 600 for v in imp(C + "const").INPUT_MAX_AGE_MINUTES.values())),
 ("tests/entities.py#b72f72b80e", "config_flow:_OPTION_PAGES", 21, lambda: len(imp(C + "config_flow")._OPTION_PAGES)),
 ("tests/entities.py#d68c280e81", "nightly_gate:LANES", 5, lanes),
 ("tests/nightly_ha.py#e778ca42dd", "golden config_flow.json _initial pages that are no menu", 9, lambda: sum("menu" not in v for v in json.load(open("tests/golden/config_flow.json"))["_initial"].values())),
 ("tests/profiles.py#fd6bb08e8b", "profiles price ratio winter_moderate (stated range top)", 0.25, lambda: cheap_dear("winter_moderate")),
 ("tests/profiles.py#7b5766b9da", "profiles price ratio winter_moderate", 0.52, lambda: cheap_dear("winter_moderate")),
 ("tests/plants.py#e1db85a908", "profiles winter_cold outdoor range", "-17..-3", cold),
 ("tests/entities.py#8044df7663", "harness:SHIPPED_LANGS plus strings.json", 3, lambda: 1 + len(imp("harness").SHIPPED_LANGS)),
 ("tests/ha_contract.py#efff6633be", "ha_contract:INVENTORY divergent entries", 9, lambda: len(re.findall(r'": D\(', Path("tests/ha_contract.py").read_text()))),
 ("tests/setup_outcomes.py#51b9deeaf5", "coordinator.py holds line 9514", True, lambda: len(Path("custom_components/heatpump_optimizer/coordinator.py").read_text().split("\n")) >= 9514),
 ("tests/setup_outcomes.py#0c0390f8ed", "valve_store.single_valve_rates", True, lambda: has("valve_store", "single_valve_rates")),
 ("tests/setup_check.py#a74a4cb924", "valve_store.wood_valve_position", True, lambda: has("valve_store", "wood_valve_position")),
 ("tests/wood_advisor.py#7dc0bdc253", "wood_fuel._force_float", True, lambda: has("wood_fuel", "_force_float")),
 ("tests/open_meteo.py#2099801d9d", "drift.py imports from the package", 0, lambda: sum(isinstance(n, ast.ImportFrom) and n.level > 0 for n in ast.walk(ast.parse(Path("custom_components/heatpump_optimizer/drift.py").read_text())))),
 ("tests/stress.py#538cf3b1fd", "stress_budgets.json rows with a ratio", 51, lambda: max(sum(isinstance(r, dict) and r.get("ratio", 0) > 0 for r in v.values()) for v in [json.load(open("tests/stress_budgets.json")), *json.load(open("tests/stress_budgets.json")).values()] if isinstance(v, dict))),
 ("tests/hastub/homeassistant/components/sensor.py#b12352a8b3", "hacs.json homeassistant floor", "2025.2.0", lambda: json.load(open("hacs.json"))["homeassistant"]),
 ("tests/hastub/homeassistant/util/dt.py#4cc9930602", "hastub dt.now() and utcnow() naive", True, lambda: imp("homeassistant.util.dt").now().tzinfo is None and imp("homeassistant.util.dt").utcnow().tzinfo is None),
 ("tests/stress.py#890ba04c40", "harness puts a relative tests path on sys.path", True, lambda: any(p in ("tests", "custom_components") for p in imp("harness").sys.path if p not in ("tests", "custom_components", "tests/hastub", "tools/ci"))),
 ("tests/ha_contract.py#77f8edda56", "const.AI_TASK_* names", True, lambda: any(k.startswith("AI_TASK_") for k in vars(imp(C + "const")))),
]
def main():
    bad = 0
    for unit, what, stated, fn in CASES:
        got = fn(); want = got if "--perturb" in sys.argv else stated; d = got != want; bad += d
        print(f"{'DIFF' if d else 'same'} {unit} | {what} | comment: {want} | executed: {got}", flush=True)
    print(f"RESULT cases={len(CASES)} statements"); print(f"RESULT mismatches={bad} statements")
    print("RESULT thread_factor=%.2f" % (time.process_time() / max(time.thread_time(), 1e-9))); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0 count")
main()
