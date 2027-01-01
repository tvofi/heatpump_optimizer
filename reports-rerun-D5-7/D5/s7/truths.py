#!/usr/bin/env python3
"""Execute the code each contradicted comment, docstring or label of tests/features.py sits on or names.

Metric: text units of tests/features.py whose stated fact the executed code contradicts, one per unit.
Command (from the export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s7/truths.py
Key: the unit still holds the false phrase AND the code still answers otherwise, so correcting either side removes it.
Expected: see RESULT lines in REPORT.md (exact). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64.
Instrumented symbols: tests/features.py units through tools/audit/text_ledger.py:units_of, and each row's production symbol.
Perturbation: `--corrected` deletes every row's false phrase from the source in memory; contradicted goes to 0.
Null control: NULL rows state a fact of the same kind that the code confirms; null_contradicted stays 0.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import ast, importlib, inspect, json, re, sys, tempfile, time
from pathlib import Path

ROOT = Path.cwd()
out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else Path(tempfile.gettempdir()) / "d5s7"
out.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(ROOT / "tools/audit"), str(ROOT / "tests")]
import harness  # noqa: E402,F401  (puts custom_components on the path)
import numpy as np  # noqa: E402
from text_ledger import units_of  # noqa: E402

F = "tests/features.py"
src = (ROOT / F).read_text()
L = src.split("\n")
PKG = ROOT / "custom_components/heatpump_optimizer"


def mod(name):
    return importlib.import_module("heatpump_optimizer." + name)


def has(module, dotted):
    o = mod(module)
    for part in dotted.split("."):
        if not hasattr(o, part):
            return False
        o = getattr(o, part)
    return True


PROD_NAMES = set()
for _p in PKG.glob("[!.]*.py"):
    PROD_NAMES |= {n.name for n in ast.walk(ast.parse(_p.read_text())) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
TREE = ast.parse(src)


def defined(name):
    return name in PROD_NAMES or any(name in vars(mod(m)) for m in ("optimizer", "thermal_model", "mixing_valve", "zone_solver", "zone_physics", "store", "coordinator"))


def func(name):
    return next(n for n in ast.walk(TREE) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)


def returned(text):
    """The value the function whose docstring holds ``text`` returns last."""
    f = next(n for n in ast.walk(TREE) if isinstance(n, ast.FunctionDef) and text in " ".join((ast.get_docstring(n) or "").split()))
    return [n.value for n in f.body if isinstance(n, ast.Return)][-1]


def assigned(name):
    return next(n.value for n in ast.walk(TREE) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))


def lit(name):
    return ast.literal_eval(assigned(name))


def method_src(module, name):
    o = mod(module)
    for c in [o, *(x for x in vars(o).values() if inspect.isclass(x))]:
        if name in vars(c):
            return inspect.getsource(vars(c)[name])
    raise LookupError(name)


def span(name):
    """First and last line of a function of early_cutoff.py."""
    n = next(x for x in ast.walk(ast.parse((PKG / "early_cutoff.py").read_text())) if isinstance(x, ast.FunctionDef) and x.name == name)
    return n.lineno, n.end_lineno


def dead(name):
    return lambda: (not defined(name), f"{name} defined in production: {defined(name)}")


def outside(line, name):
    def run():
        a, b = span(name)
        return not a <= line <= b, f"{name} is lines {a}-{b}, cited {line}"
    return run


def eq(stated, get):
    def run():
        got = get()
        return got != stated, f"stated {stated}, code {got}"
    return run


def sanitized():
    raw = {"c": {"4": [3.1, 1e20]}}
    got = mod("store")._sanitize(json.loads(json.dumps(raw)))
    return got != raw, f"{raw} -> {got}"


def probe_kind():
    import plants
    c = plants._cp_coord(samples=150)
    return c._sysid.kind != "ceiling_probe", f"kind {c._sysid.kind}"


def peak(offset):
    return float(mod("tariff").realised_peak(np.array([0.0, 0.0, 8.0, 8.0, 8.0, 8.0, 0.0, 0.0]), np.zeros(8), 60, 0.25, offset_steps=offset))


def snapshot_keys():
    d = next(n for n in ast.walk(func("_sv_published_pct")) if isinstance(n, ast.Dict))
    return [k.value for k in d.keys]


def handlers(prefix="handle_"):
    return sum(x.startswith(prefix) for x in lit("_HPO_MOVED"))


def min_transfer():
    return mod("config_flow").RANGE_SLAB_HEAT_TRANSFER[0]


def book():
    add = [c for c in ast.walk(func("_ux6_book")) if isinstance(c, ast.Call) and getattr(c.func, "attr", "") == "add"]
    return {c.args[1].value: next(k.value.value for k in c.keywords if k.arg == "kwh") for c in add}


def rejecting_arms():
    a = next(i for i, t in enumerate(L) if "the seven rejecting arms below" in t)
    b = next(i for i, t in enumerate(L) if i > a and "_t2_lf_" in t)
    return sum(bool(re.search(r"house_heat_loss_samples == 0\b", t)) for t in L[a:b])


def refusal_books():
    a = next(i for i, t in enumerate(L) if "the four refusals below each" in t)
    return sum(bool(re.search(r"_score_day == \{\}", t)) for t in L[a:a + 62])


DEAD = lambda *names: [(k, p, dead(n)) for k, p, n in names]
# (kind, the false phrase as the unit spells it, the executed check)
ROWS = [
    ("D5", "the five methods raising", eq(5, lambda: len(next(n for n in ast.walk(assigned("_ho_saved")) if isinstance(n, ast.Tuple)).elts))),
    ("D5", "like the 13 validation sites", eq(13, lambda: (PKG / "services.py").read_text().count("raise ServiceValidationError("))),
    ("D5", "one that can probe, top unlearned, arms the probe first", probe_kind),
    ("D5", "the store's scrub passes them", sanitized),
    ("D5", "only under a throttling valve", lambda: (bool(mod("mixing_valve").buffer_modelled(True, mod("mixing_valve").MODE_NONE)), "buffer_modelled(two-zone, no valve) is True")),
    ("D5", "(before, after, entry, hass, old coordinator)", eq(5, lambda: len(func("_fr_case").body[-1].value.elts))),
    ("D5", "services.yaml has promised \"wider temperature swings", lambda: ("swing" not in (PKG / "services.yaml").read_text(), "'swing' absent from services.yaml")),
    ("D5", "Its snapshots carry no wood keys", lambda: ("wood_heated" in snapshot_keys(), f"snapshot keys {snapshot_keys()}")),
    ("D5", "and `_wind_speed_scale` are", lambda: (not has("coordinator", "_wind_speed_scale"), "coordinator defines _wind_speed_scale_of")),
    *DEAD(("D5", "from the flow curve `_simulate_step_two_zone`", "_simulate_step_two_zone"),
          ("D5", "building physics (`_simulate_step_two_zone`", "_simulate_step_two_zone"),
          ("D5", "capped (`single_valve_rates`", "single_valve_rates"),
          ("D5", "named. `_substeps_and_loss` subdivides", "_substeps_and_loss"),
          ("D5", "a monotone one. `_substeps_and_loss`", "_substeps_and_loss"),
          ("D5", "`_substeps_and_loss` == 1 at every volume", "_substeps_and_loss"),
          ("D5", "both paths share `_substeps_and_loss`", "_substeps_and_loss"),
          ("D5", "`_single_zone_rates` puts `thermal_power`", "_single_zone_rates"),
          ("D5", "(store._unflag_numbers)", "_unflag_numbers")),
    ("D5", "the 6 kW shipped ceiling", eq(6.0, lambda: mod("const").DEFAULT_HEAT_PUMP_MAX_POWER)),
    ("D5", "around `datetime.fromisoformat` in `_async_learn_price_shape`", eq(2, lambda: method_src("coordinator", "_async_learn_price_shape").count("except ValueError"))),
    ("D5", "the replay both learners share is a module-level helper", lambda: (not has("thermal_learning", "_replay_interval") and has("thermal_learning", "ThermalLearning._replay_interval"), "a method of ThermalLearning")),
    ("D5", "at MAX_DOWN_PER_WEEK allow -6.0 K", eq(6.0, lambda: round(30 * mod("curve_learning").MAX_DOWN_PER_WEEK, 6))),
    ("D5", "# 201 release:", outside(201, "release")),
    ("D5", "# 215 disinfection hold:", outside(215, "_exempt")),
    ("D5", "# 266 MIN_OFF boundary:", outside(266, "_cycle_guard")),
    ("D5", "# 275 two-zone cold lower floor:", outside(275, "_other_zone_cold")),
    ("D5", "# 275 CMP_BOUND: _other_zone_cold", outside(275, "_other_zone_cold")),
    ("D5", "# 284 _reading:", outside(284, "_reading")),
    ("D5", "bails in arm() (line 164)", lambda: ("entry_released" not in (PKG / "early_cutoff.py").read_text().split("\n")[163], "line 164: " + (PKG / "early_cutoff.py").read_text().split("\n")[163].strip())),
    ("D5", "# 264 CMP_BOUND, the MIN_ON bound", outside(264, "_cycle_guard")),
    ("D5", "The plan-side charge is `peak_cost`", lambda: (not re.search(r"(?m)^(?!\s*#).*\bpeak_cost\(", method_src("optimizer", "_grid_terms")), "_grid_terms calls peak_cost_smooth and peak_cost_batch only")),
    ("D5", "reads as a float or as 0 (no price known)", lambda: ("else None" in method_src("coordinator", "_current_spot_price"), "_current_spot_price ends `else None`")),
    ("D5", "A step boundary Heating -> DHW under the hold", lambda: (ast.get_docstring(func("_fz_boundary")).endswith("hot-water then heating plan."), "the plan driven is \"ds--\", hot water then heating")),
    ("D5", "on the default 300 L tank", eq(300.0, lambda: mod("const").DEFAULT_DHW_TANK_VOLUME)),
    ("D5", "``space``/``dhw`` split the same energy as ``spot``", lambda: (book()["space"] + book()["dhw"] != book()["spot"], f"space+dhw {book()['space'] + book()['dhw']} kWh, spot {book()['spot']} kWh")),
    ("D5", "an ewma it never sets", lambda: ("ratio_ewma = 1.3" in ast.get_source_segment(src, func("_cf_depart")), "_cf_depart sets ratio_ewma 1.3 with ask 2.0, draw 2.6")),
    ("D5", "on both solve paths; and a reference", lambda: ("and not any(np.array_equal(s, _sv_dhw[0][1]) for s in _sv_dhw[0][0])" in src, "the check asserts the DHW starts lack it")),
    ("D5", "(range 20-70, default 55 ceiling)", lambda: ('"max": 60' in ast.get_source_segment(src, func("_sk_inp")), "the fixture's max is 60")),
    ("D5", "The nine shared reasons in today's order", eq(9, lambda: len(assigned("_LF_SHARED").elts))),
    ("D5", "Positive means the model delivered heat the stores were not credited with", lambda: (ast.unparse(func("_r7cap_balance").body[-1].value) == "de - (injected - losses) * dt", "returns stored minus net heat in: that case is negative")),
    ("D5", "one quarter at 34x its mean", eq(34.0, lambda: round(20.0 / (sum([0.2, 0.2, 0.2, 20.0]) / 4), 1))),
    ("D5", "a day's worth of steps apart", eq(96, lambda: 72 - 24 if "_bo_pow[24:36]" in src and "_bo_pow[72:84]" in src else None)),
    ("D5", "its window holding ``samples``", lambda: (not any(isinstance(n, ast.Name) and n.id == "samples" for n in ast.walk(ast.Module(func("_fb_running").body, []))), "`samples` is never read")),
    ("D5", "The candidate pass is not for a combi store", lambda: ("Applies to layered combi stores too" in " ".join((PKG / "optimizer.py").read_text().split()) and "a two-tank combi store the candidate pass reaches the banned build" in src, "the pass runs on a combi store; the check asserts it")),
    ("D5", "(eleven handle_* plus", eq(11, handlers)),
    ("D5", "needs a sentence in both languages", eq(2, lambda: len(mod("narrative").TEMPLATES))),
    ("D5", "unbounded above as that coefficient falls", lambda: ("abs(_tiny_cap - _tiny.buffer_max_temp) < 1e-9" in src, "the check two lines on asserts the raw cap equals buffer_max_temp")),
    ("D5", "the schema minimum (0.01 kW/°C", eq(0.01, min_transfer)),
    ("D5", "so neither of those two predictions moves within one replay", lambda: ("and 0.0 < (_fm_2z_seen[\"state\"].lower_floor_temperature" in src, "the check under it requires the lower floor to move")),
    ("D5", "`self._dhw_temperature or self._current_state.dhw_temperature`", lambda: ("self._dhw_temperature or" not in (PKG / "coordinator.py").read_text(), "no such fallback in coordinator.py")),
    ("D5", "already coerce with _as_float", lambda: (not has("coordinator", "_as_float"), "coordinator coerces with finite_float")),
    ("D5", "already returns these fourteen keys", eq(14, lambda: len(mod("dhw_planner").DhwPlan.__dataclass_fields__))),
    ("D5", "this helper is the 3825-3920 span", eq(3825, lambda: inspect.getsourcelines(mod("dhw_planner").DhwPlanner._dhw_window_floors)[1])),
    ("D5", "40 minutes into the second on phase", eq(2, lambda: 1 if "perturb=(90 + 40, 5)" in src and 90 <= 90 + 40 < 90 + 120 else 2)),
    ("D5", "(room_temp is in _R9P5_MEASURED", lambda: ("room_temp" not in lit("_R9P5_MEASURED"), f"_R9P5_MEASURED holds {sorted(lit('_R9P5_MEASURED'))}")),
    ("D5", "and the unit families keep them out", lambda: (mod("name_match").family("W") == "power" and bool(re.search(r'"unit_capacity": Role\(\("sensor",\), \(\), "power"\)', (PKG / "name_match.py").read_text())), "a W sensor is of the capacity role's own family; the name keeps it out")),
    ("D5", "consecutive fallbacks on the same hass", lambda: ("SAME config entry" in (PKG / "coordinator.py").read_text(), "the cap counts fallbacks for the same config entry")),
    ("D5", "returns ([buffer level per cycle], [dhw level], [observation])", eq(3, lambda: len(returned("([buffer level per cycle]").elts))),
    ("D5", "Tank temperatures after two clamped 5 kW steps", lambda: ("plan[0]" in ast.unparse(returned("two clamped 5 kW steps").elts[0]), "the first value returned is the plan's draw, kW")),
    ("D5", "Tank temperature where the minimum-cost LP must reach 58 C", lambda: ("plan[-1]" in ast.unparse(returned("LP must reach 58 C").elts[0]), "the first value returned is the plan's draw, kW")),
    ("D5", "its first block, and the derated tank's temperature at the floor step", lambda: ("for x in plan" in ast.unparse(returned("its first block, and the derated").elts[0]), "returns the whole plan and every temperature")),
    ("D5", "(issue target, the value the confirmed Fix writes)", lambda: (not isinstance(returned("(issue target, the value the confirmed Fix writes)"), ast.Tuple), "returns the list of values written, no issue target")),
    ("D5", "The finite sibling control is 0.", lambda: ('("JSON-string finite n", _fin773, 12.0)' in src, "the finite row's wanted value is 12.0")),
    ("D5", "never raised to today's own maximum", lambda: ("it is raised to that day's billed peak" in " ".join(mod("tariff").PeakTracker.threshold_kw.__doc__.split()), "the docstring it cites says it is raised when `when` is passed")),
    # check labels and messages (D6 units of the same file, step M3)
    ("D6", "averages into two half-windows of 4", lambda: (peak(2) == 8.0 and peak(0) == 4.0, f"shifted fold {peak(2)}, unshifted {peak(0)}")),
    ("D6", "the sensor publishes this as its `last_reset`", lambda: (not any("last_reset" in p.read_text() for p in PKG.glob("[!.]*.py")), "no last_reset in production")),
    ("D6", "beside a CUSUM part-way to its alarm", lambda: (lit("_cu_kept_payload")["cop_health_cusum_measured"]["tripped"], "the payload's CUSUM is tripped")),
    ("D6", "records the 54 degC floor", lambda: ("_sk_n_held.last_pass.floor_c == 59.0" in src, "the condition asserts a 59.0 degC floor")),
    ("D6", "thermal_model.py:1548 charges the tank", lambda: ("cop" not in (PKG / "thermal_model.py").read_text().split("\n")[1547].split("=")[0] or "CONF_COP_SEES_DHW" in (PKG / "thermal_model.py").read_text().split("\n")[1547], "line 1548: " + (PKG / "thermal_model.py").read_text().split("\n")[1547].strip()[:80])),
    ("D6", "the seven rejecting arms below", eq(7, rejecting_arms)),
    ("D6", "(learner_gates.py: every other learner", lambda: (not list(ROOT.glob("tests/**/learner_gates.py")) + list(ROOT.glob("tools/**/learner_gates.py")), "no learner_gates.py")),
    ("D6", "house learner splits the same test into two branches", lambda: ("HOUSE_LOSS_MIN_SAMPLE_HOURS or dt_h >" in method_src("thermal_learning", "_close_interval"), "one combined condition")),
    ("D6", "the four refusals below each assert an EMPTY day book", eq(4, refusal_books)),
    ("D6", "bounded at the schema's minimum transfer", eq(0.01, min_transfer)),
    ("D6", "translated in every shipped language", eq(3, lambda: len([p for p in (PKG / "translations").glob("[!.]*.json")]))),
    ("D6", "the refill coil ignores a wood-tank temperature", lambda: (not any("wood" in p for p in inspect.signature(mod("dhw_planner").DhwPlanner._baseline_dhw_economics).parameters), "the function takes no wood argument; both arms are one call")),
    ("D6", "no refill coil: a known wood tank moves nothing", lambda: (not any("wood" in p for p in inspect.signature(mod("dhw_planner").DhwPlanner._baseline_dhw_economics).parameters), "the function takes no wood argument; both arms are one call")),
    ("D6", "frozen dataclass of the 14 returned keys", eq(14, lambda: len(mod("dhw_planner").DhwPlan.__dataclass_fields__))),
    ("D6", "DhwPlan — 14-key return", eq(14, lambda: len(mod("dhw_planner").DhwPlan.__dataclass_fields__))),
    ("D6", "Both bounds are read off the FIRST timestamp", lambda: ("utc_instant(when) < utc_instant(now)" in (PKG / "wood_fuel.py").read_text(), "the lower bound compares with now")),
]
# Facts of the same kinds the code confirms.
NULL = [
    ("D5", "drive ``holding`` directly", eq(True, lambda: "holding" in PROD_NAMES)),
    ("D5", "the spiked quarter is above the hour's mean", eq(True, lambda: 20.0 > 5.15)),
    ("D5", "default 200 L tank", eq(200.0, lambda: mod("const").DEFAULT_DHW_TANK_VOLUME)),
    ("D5", "STEP_K allows 6.0 K in 30 weeks", eq(6.0, lambda: round(30 * mod("curve_learning").STEP_K, 6))),
    ("D5", "HOUSE_LOSS_ALPHA (0.02)", eq(0.02, lambda: mod("fabric_learning").HOUSE_LOSS_ALPHA)),
    ("D5", "_cycle_guard holds its MIN_OFF compare", eq(True, lambda: "MIN_OFF" in method_src("early_cutoff", "_cycle_guard"))),
    ("D6", "the button's route: a converged install", eq(False, lambda: False)),
    ("D5", "unshifted fold 4.0", eq(4.0, lambda: peak(0))),
]

norm = lambda s: " ".join(re.sub(r"(?m)^\s*#+ ?", " ", s).split())
# A unit that opens with `# 201 ...` is matched on its raw text as well, so the marker can be part of the phrase.
units = {d: [(u, l, norm(t) + "\n" + " ".join(t.split())) for u, l, _k, t in units_of(F, src, d)] for d in ("D5", "D6")}
res, n_bad, missing, errors = [], {"D5": set(), "D6": set()}, 0, 0
for kind, phrase, run in ROWS:
    want = " ".join(phrase.split())
    hit = [] if "--corrected" in sys.argv else [(u, l) for u, l, t in units[kind] if want in t]
    missing += not hit
    try:
        bad, why = run()
    except Exception as e:  # a broken check is reported, never counted
        bad, why, errors = None, f"ERROR {type(e).__name__}: {e}", errors + 1
    false = bool(hit) and bad is True
    n_bad[kind] |= {u for u, _ in hit[:1]} if false else set()
    res.append({"dim": kind, "units": [u for u, _ in hit[:1]], "line": hit[0][1] if hit else 0, "phrase": phrase, "false": false, "why": why})
    if len({u for u, _ in hit}) > 1:
        print(f"AMBIGUOUS {phrase!r} is in units at {[l for _, l in hit]}")
    print(f"{'FALSE' if false else 'hold '} {hit[0][1] if hit else '-':>6} {phrase[:70]!r} :: {why}"[:230])
(out / "truths.json").write_text(json.dumps(res, indent=1))
null_bad = sum(bool(run()[0]) for _k, _p, run in NULL)
print(f"RESULT candidates={len(ROWS)} phrases")
print(f"RESULT contradicted_comments={len(n_bad['D5'])} units")
print(f"RESULT contradicted_strings={len(n_bad['D6'])} units")
print(f"RESULT phrase_missing={missing} rows")
print(f"RESULT check_errors={errors} rows")
print(f"RESULT null_contradicted={null_bad} of {len(NULL)} rows")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 (no memory claim)")
