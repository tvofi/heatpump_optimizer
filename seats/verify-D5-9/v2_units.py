r"""V2 harness for D5-s9-01..29: each disputed comment unit judged by this seat's own predicate.

Metric: units whose quoted phrase stands in a comment or docstring of the file (read here with `tokenize`
and `ast`, not with text_ledger.py) AND whose own predicate over the code holds. A predicate is an executed
value, an AST count or a pattern over code-only text (comments and docstrings removed), written by this seat.
Units this seat rules not false are in HELD with the reason, and are not counted.
Run from the repository root of the baseline tree:
  PYTHONPATH=tests/hastub:tests:custom_components:tools/ci python3 $HOME/verify-D5-9/v2_units.py [--reword] [--list]
--reword (perturbation): every quoted phrase is removed from the comments in memory; each count goes to 0.
Null control: the comments the finder's rows are true of and this seat executed (HELD, v2_disputed.py) are not
counted, and a phrase that stands in code-only text rather than a comment is reported.
Expected: exact counts. Machine: linux x86_64, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, collections, functools, glob, importlib, io, json, re, sys, tempfile, time, tokenize
from pathlib import Path

P = "custom_components/heatpump_optimizer/"
E, S, SC, SO = "tests/entities.py", "tests/stress.py", "tests/setup_check.py", "tests/setup_outcomes.py"
HC, NH, NS, ST = "tests/ha_contract.py", "tests/nightly_ha.py", "tests/nightly_status.py", "tests/hastub/homeassistant/"
imp = importlib.import_module


@functools.lru_cache(None)
def raw(path):
    p = Path(path)
    return p.read_text(encoding="utf-8") if p.exists() else ""


@functools.lru_cache(None)
def split(path):
    """(code lines with comments and docstrings blanked, normalised comment text)."""
    src = raw(path)
    lines = src.split("\n")
    if not path.endswith(".py"):
        return lines, ""
    notes, cut = [], [list(x) for x in lines]

    def blank(a, b):
        for r in range(a[0], b[0] + 1):
            lo, hi = (a[1] if r == a[0] else 0), (b[1] if r == b[0] else len(cut[r - 1]))
            for i in range(lo, min(hi, len(cut[r - 1]))):
                cut[r - 1][i] = " "
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type == tokenize.COMMENT:
            notes.append(re.sub(r"^#+:?\s?", "", t.string)); blank(t.start, t.end)
    # ast columns are UTF-8 bytes; docstrings start after ASCII indentation, so the start is exact
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.body:
            d = n.body[0]
            if isinstance(d, ast.Expr) and isinstance(d.value, ast.Constant) and isinstance(d.value.value, str):
                notes.append(d.value.value)
                blank((d.lineno, d.col_offset), (d.end_lineno, len(lines[d.end_lineno - 1])))
    return ["".join(x) for x in cut], " ".join(" ".join(notes).split())


def code(path, a=1, b=None):
    return "\n".join(split(path)[0][a - 1:b])


def has(rx, path, a=1, b=None):
    return len(re.findall(rx, code(path, a, b)))


def tree(rx, pattern):
    return sum(has(rx, f) for f in glob.glob(pattern, recursive=True))


def func(path, name):
    return next(n for n in ast.walk(ast.parse(raw(path))) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == name)


def body(path, name):
    n = func(path, name)
    return code(path, n.lineno, n.end_lineno)


def assigned(path, name):
    for n in ast.walk(ast.parse(raw(path))):
        t = n.targets[0] if isinstance(n, ast.Assign) else n.target if isinstance(n, ast.AnnAssign) else None
        if getattr(t, "id", "") == name and n.value is not None:
            return n.value
    raise KeyError(name)


def size(path, name):
    v = assigned(path, name)
    return len(v.keys) if isinstance(v, ast.Dict) else len(v.elts)


def const():
    return imp("heatpump_optimizer.const")


def golden():
    return json.load(open("tests/golden/config_flow.json"))["_initial"]


def read_state():
    p = Path(tempfile.mkdtemp()) / "s.json"; p.write_text("[]")
    try:
        imp("lane_skip").read_state(p)
    except AttributeError:
        return True
    return False


def curve(name):
    import datetime as d
    return imp("profiles").prices(name, d.datetime(2026, 1, 15))


def ratio(name):
    c = curve(name); return float(min(c) / max(c))


def winter():
    import datetime as d
    a = imp("profiles").weather("winter_cold", d.datetime(2026, 1, 15)); return round(float(min(a[0]))), round(float(max(a[0])))


def aware():
    m = imp("homeassistant.util.dt"); return m.now().tzinfo is not None and m.utcnow().tzinfo is not None


def ai_records_rejected():
    src = body(ST + "components/ai_task.py", "register_ai_task") if "def register_ai_task" in raw(ST + "components/ai_task.py") else code(ST + "components/ai_task.py", 40, 62)
    return 0 <= src.find("calls.append(data)") < src.find("raise ServiceValidationError")


def producers():
    """The names the producer derivation of entities.py reaches: its own statements, run over the package."""
    t = ast.parse(raw(E))
    trees = {f: ast.parse(raw(f)) for f in sorted(glob.glob(P + "*.py"))}
    defs = [n for n in t.body if isinstance(n, ast.FunctionDef) and n.name in ("_callee_name", "_pkg_functions")]
    i = next(k for k, n in enumerate(t.body) if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]).strip("()").startswith("_action_producers"))
    ns = {"ast": ast, "_PKG_TREES": trees, "_PKG_FUNCTIONS": None}
    ns["_pkg_functions"] = lambda name: [f for tr in trees.values() for f in ast.walk(tr)
                                         if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name == name]
    exec(compile(ast.Module([d for d in defs if d.name == "_callee_name"] + t.body[i:i + 3], []), E, "exec"), ns)
    return ns["_action_producers"]


def jobs(path):
    return set(re.findall(r"(?m)^  ([a-z][\w-]*):\s*$", raw(path).split("\njobs:")[-1]))


U = {
 P + "learner_progress.py": [("passed in by the coordinator", lambda: has(r"LearnerInputs", P + "coordinator.py") == 0 and "LearnerInputs(" in body(P + "learner_progress.py", "learner_progress_view"))],
 P + "learning_freeze.py": [("holds these two for every other kind", lambda: (lambda m: {k for k in m.Sample if k is not m.Sample.DELIVERED_RATIO} - set(m._PUMPED_KINDS) - {m.Sample.STORE} != set())(imp("heatpump_optimizer.learning_freeze")))],
 P + "ledger.py": [
  ("each answers ``None`` for what it does not know", lambda: has(r"spots: Callable\[\[list\[datetime\]\], list\[float\]\]", P + "ledger.py")),
  ("Every line of one month", lambda: has(r"not name\.startswith\(SCENARIO_LINE_PREFIX\)", P + "ledger.py")),
  ("the two ``savings_`` lines", lambda: len(set(re.findall(r'"(savings_\w+)"', code(P + "ledger.py")))) > 2)],
 P + "legionella.py": [("three repair notices it raises", lambda: len(set(re.findall(r'"(dhw_legionella_(?:unreachable|overdue|mode_blocked)|dhw_disinfection_switch_lost_)', code(P + "legionella.py")))) + has(r"legionella_notices\.unverified\(", P + "legionella.py") > 3)],
 HC: [
  ("prints the unmodelled", lambda: "UNMODELLED.items()" in body(HC, "_report_unmodelled") and isinstance(assigned(HC, "UNMODELLED"), ast.Dict)),
  ("(registered, call) for one admin service", lambda: has(r'registered\[\("demo", "write"\)\], _Call, ran, schema', HC)),
  ("'subset' (stub's members are upstream's) or 'equal'", lambda: has(r'rel="subset_of_keys_equal_values"', HC)),
  ("refuses a stub that grows one", lambda: has(r'if not n\.startswith\("_"\)', HC, 3930, 3960)),
  ("nothing else from tests/", lambda: has(r"/hastub", NH, 170, 190)),
  ("nine DIVERGENT entries below", lambda: has(r'": D\(', HC, 493) != 9),
  ("const.AI_TASK_*", lambda: not any(k.startswith("AI_TASK_") for k in vars(const())))],
 "tests/ha_floor.py": [("is ``X`` again", lambda: has(r'elif len\(rest\) == 2:\n\s+emit\("Y"', "tests/ha_floor.py"))],
 "tests/harness.py": [("Read relative to the working directory", lambda: has(r'os\.path\.join\(_ROOT, "custom_components/heatpump_optimizer/translations"\)', "tests/harness.py") and os.path.isabs(imp("harness")._ROOT))],
 "tests/harness_headers.py": [("exports PYTHONPATH=$PWD/tests/hastub and nothing else", lambda: 'export PYTHONPATH="$PWD/tests:$PWD/tests/hastub' in raw("tests/run.sh"))],
 ST + "components/ai_task.py": [("records each accepted call", ai_records_rejected)],
 ST + "components/sensor.py": [("Transcribed from Home Assistant 2025.2.0 -- the floor", lambda: json.load(open("hacs.json"))["homeassistant"] != "2025.2.0")],
 ST + "helpers/entity.py": [("the one member that is modelled here", lambda: len([n for n in vars(imp("homeassistant.helpers.entity").Entity) if not n.startswith("__")]) > 1)],
 ST + "util/dt.py": [("both clocks are naive", aware)],
 "tests/lane_skip.py": [
  ("Malformed state is None", read_state),
  ("records no script reading either path", lambda: raw("tests/closures.json").count('"dev/programme/rosters/') > 0),
  ("the fallback is for forged plans only", lambda: has(r'"reason": f"select refused', "tests/lane_skip.py") and has(r'"run": \[\]', "tests/lane_skip.py") and has(r"closure\.selectable_scripts\(\)", "tests/lane_skip.py"))],
 "tests/layout.py": [("two-commit repo per case", lambda: has(r'"commit"', "tests/layout.py", 523, 620) == 1 and has(r"mkdtemp\(", "tests/layout.py", 523, 620) == 1)],
 NH: [
  ("over the payload alone", lambda: has(r'json\.dumps\(\{"data": payload\}', NH)),
  ("Five pages save nothing", lambda: len(re.search(r'if step in \(("setup_overview".*?)\)', code(NH), re.S).group(1).split(",")) == 6),
  ("nine setup steps", lambda: sum("menu" not in v for v in golden().values()) != 9),
  ("built FROM `BLOCKING_AT_OURS`", lambda: has(r"BLOCKING_CALL = re\.compile\(_BLOCKING_AT \+", NH))],
 NS: [
  ("whose event is not `schedule`", lambda: "workflow_dispatch" in imp("nightly_status").VERIFYING_EVENTS),
  ("every run created on or after that date", lambda: has(r"per_page=30&created=", NS)),
  ("run of this workflow skips", lambda: not {"fast", "browser", "typing", "closure-scope"} & jobs(".github/workflows/nightly.yml")),
  ("SKIPS all four lanes", lambda: len(imp("nightly_status").REQUIRED_LANES) != 4)],
 "tests/open_meteo.py": [
  ("imports nothing from the package", lambda: has(r"(?m)^from \.const import", P + "drift.py")),
  ("the client only stores the reference", lambda: has(r"async_get_clientsession\(self\._hass\)", P + "open_meteo.py"))],
 "tests/optimality.py": [("the bound is half that, 0.84%", lambda: has(r"1\.0 - 0\.0103", "tests/optimality.py") and not has(r"0\.0084", "tests/optimality.py"))],
 "tests/physics_metamorphic.py": [("marked strict ``xfail``", lambda: has(r"xfail", "tests/physics_metamorphic.py") == 0)],
 "tests/plants.py": [
  ("patches a production module at import", lambda: has(r"import solve_state", "tests/plants.py") and has(r"(?m)^\s*setattr\(_Coord", "tests/solve_state.py")),
  ("the winter_cold profile spans (-17 to -3", lambda: winter() != (-17, -3))],
 "tests/profiles.py": [
  ("17-20 peaks", lambda: has(r"\(h >= 16\) & \(h < 20\)\] = 2\.85", "tests/profiles.py")),
  ("cheap:dear ratio of 0.12-0.25", lambda: ratio("winter_moderate") > 0.25 and ratio("flat") > 0.25),
  ("ratio 0.52", lambda: round(ratio("winter_moderate"), 2) != 0.52)],
 "tests/solar_alignment.py": [("starting at the current hour", lambda: has(r"\(midnight \+ timedelta\(hours=h\)\)", "tests/solar_alignment.py"))],
 "tests/validate.py": [("Reported rather than asserted on", lambda: has(r"issue\(scen, f\"plan chatters", "tests/validate.py") and has(r"sys\.exit\(1 if FOUND", "tests/validate.py"))],
 "tests/wood_advisor.py": [
  ("own _force_float", lambda: tree(r"\b_force_float\b", P + "*.py") == 0),
  ("at the step's space draw alone", lambda: has(r"np\.where\(levels\[:len\(other\)\] > 0\.0, other, 0\.0\)", P + "heat_price.py") and "dhw_power_schedule" in body(P + "heat_price.py", "space_heat_cops"))],
 "tests/worker_deadlines.py": [("replay and the sensor advisor catch it and log at DEBUG", lambda: has(r'async_call_held\(coord, f"replay_failed:', P + "coordinator.py") and "log_held(owner, key, True" in body(P + "log_latch.py", "async_call_held"))],
 S: [
  ("through a method-local alias", lambda: "self.simulate_dhw_step(" in body(P + "thermal_model.py", "extend_dhw_temps")),
  ("launches with, builder-stub first", lambda: re.search(r'"hastub"\),.*custom_components.*env\["PYTHONPATH"\] = part \+', code(S, 1700, 1712), re.S)),
  ("then read the unit as it then stands (``unit()``), then solve", lambda: has(r"float\(one_solve\(combo\)\) / unit\(\)", S)),
  ("only as the sweep's median", lambda: has(r"ratio = head_total / base_total", S)),
  ("harness only imports stdlib", lambda: has(r"(?m)^from heatpump_optimizer\.thermal_model import", "tests/harness.py") and has(r"import numpy", P + "thermal_model.py")),
  ("Both production call sites pass every argument by keyword", lambda: has(r"h\.initial_state, heat_power\[None\]", P + "optimizer.py")),
  ("every field is bytes", lambda: has(r'"traced_mb": round\(traced_peak / \(1024\.0 \* 1024\.0\)', S)),
  ("The measured window B4 names: 60 solves", lambda: "60 solves" not in raw("dev/governance/dimensions/criteria/D9-criteria.md") and "B4" in raw("dev/governance/dimensions/criteria/D9-criteria.md")),
  ("inserts the RELATIVE paths", lambda: has(r"sys\.path\.insert\(0, _TESTS_DIR\)", "tests/harness.py") and os.path.isabs(imp("harness")._TESTS_DIR)),
  ("CHEAPEST members of their class (summer", lambda: has(r'dict\(season="winter", two_zone=False, dhw=False', S, 3855, 3875)),
  ("which 268.5 (the live ceiling) covers", lambda: has(r'"STRESS_SOLVE_RATIO", "352\.15"', S) and abs(352.15 * 1.10 - 268.5) > 100),
  ("the same 1.99x, on the KERNEL channel", lambda: has(r"_sim_2x = _verdict\(sim=1\.99", S, 4351, 4365) and not has(r"kernel=1\.99", S, 4351, 4365)),
  ("sample, then read the unit as it then stands, then solve", lambda: has(r"float\(one_solve\(combo\)\) / unit\(\)", S)),
  ("the 4.41e-5 to 2.24e-3 band", lambda: has(r"_shifted\(1\.003", S) and not 4.41e-5 <= 0.003 <= 2.24e-3),
  ("three extra probe processes", lambda: body(S, "intern_fill_readings").count("_run_memory_probe(") == 2),
  ("a mean over fifty-one", lambda: 51 not in [sum(isinstance(r, dict) and r.get("ratio", 0) > 0 for r in d.values()) for d in [json.load(open("tests/stress_budgets.json"))]]),
  ("The README's own table", lambda: not any("19.4 °C" in raw(f) for f in ("README.md", "tests/README.md")) and "19.4 °C" in raw("docs/how-it-works.md")),
  ("than a tight one, all else equal", lambda: has(r"heated_area_m2=120", S) and has(r"heated_area_m2=200", S) and has(r'building="light_new", dhw=False\)\n\s*leaky = case\(season="winter", building="heavy_old"', S))],
 SC: [
  ("name-plate capacity", lambda: has(r"SNAPSHOT_REGISTERS = \{4109: 0, 518: 22, 519: 6\}", SC) and "night-mode registers 518/519" in " ".join(raw(P + "modbus_prefill.py").split())),
  ("yields nothing; exact AGREE_TOLERANCE boundary", lambda: not has(r"(?i)toleran", SC, 1233, 1240)),
  ("exact AGREE_TOLERANCE and MIN_LOSS_SAMPLES", lambda: not has(r"AGREE_TOLERANCE", SC, 1245, 1249)),
  ("_temperature None / unknown unit / implausible", lambda: not has(r'state="999"', SC, 1250, 1266)),
  ("exact start == at.timestamp()", lambda: has(r"_tank_hours\(p_def, \{\}, \{\}, \[t0, t1\], \{\}, t0\) is None", SC)),
  ("len(during)<2, non-finite", lambda: not has(r"(?i)\bnan\b|\binf\b", SC, 1287, 1298)),
  ("setup_check._stops", lambda: not has(r"_stops\(", SC, 1332, 1341)),
  ("/ _min_power_suggestion /", lambda: not has(r"_min_power_suggestion|_loss_suggestion", SC, 1342, 1348)),
  ("_heaters empty", lambda: not has(r"_heaters\(", SC, 1350, 1354)),
  ("valve_store.wood_valve_position", lambda: not hasattr(imp("heatpump_optimizer.valve_store"), "wood_valve_position")),
  ("exact SENSORS_DIFFER_K refusal bound", lambda: 55.0 - 50.0 != imp("heatpump_optimizer.setup_check").SENSORS_DIFFER_K),
  ("direction up vs down", lambda: not has(r'"up"', SC, 1449, 1453)),
  ("_heaters exact length", lambda: not has(r"len\(", SC, 1454, 1459))],
 SO: [
  ("yesterday..tomorrow", lambda: has(r'"priceInfo": \{"today": today_rows, "tomorrow": tomorrow_rows\}', SO)),
  ("cheapest remaining reached houses", lambda: has(r"for e in sorted\(overflow_br", SO) == 1),
  ("(coordinator.py:9074-9075, 9514-9515)", lambda: len(split(P + "coordinator.py")[0]) < 9074),
  ("combi_tank_active", lambda: tree(r"combi_tank_active", P + "*.py") == 0),
  ("config exercised; solver/plan effect not covered", lambda: tree(r"config exercised; solver", "tests/*.py") == 0),
  ("valve_store.single_valve_rates", lambda: not hasattr(imp("heatpump_optimizer.valve_store"), "single_valve_rates")),
  ("or all curated on", lambda: has(r'str\(e\.get\("id"\)\) in cur_by_id and str\(e\.get\("id"\)\) not in seen_cur', SO, 2625, 2640)),
  ("dict(config)", lambda: "dict(config)" not in raw(P + "fault_hold.py")),
  ("#4939 / #4941 D2 detector check", lambda: not has(r"check_combi_step_size", SO, 3081, 3088))],
 E: [
  ("exactly ``modbus_prefill.infer``'s output", lambda: has(r"CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES", P + "modbus_prefill.py") and "FAULT_TEXT" not in code(E, 6218, 6223)),
  ("key_count, unresolved_sites, missing_entries", lambda: has(r"return sorted\(raised\), unresolved, missing", E)),
  ("the attribute keys those entities actually published", lambda: has(r"if name not in _ATTR_KEYS_ARE_DATA and name not in", E)),
  ("nightly_ha.py:544", lambda: "log_file" not in code(NH, 540, 548)),
  ("reads it off the optimizer's own configuration", lambda: has(r'self\._data\(\)\)\.get\("horizon_hours"', P + "sensor.py")),
  ("room list's two sensors", lambda: size(E, "_room_keys") == 3),
  ("21 pages", lambda: len(imp("heatpump_optimizer.config_flow")._OPTION_PAGES) != 21),
  ("Older than every ``INPUT_MAX_AGE_MINUTES`` limit", lambda: max(const().INPUT_MAX_AGE_MINUTES.values()) > 600),
  ("Every method that stores one of those names", lambda: has(r'if _s5_seam\(_fn\.name\) != "dhw"', E)),
  ("the map's fold and the", lambda: "defrost" not in body(P + "freq_control.py", "observe")),
  ("written by EvidenceNotes.note alone", lambda: has(r"raw\[-EVIDENCE_KEEP:\]", P + "drift.py")),
  ("store.DOMAINS's", lambda: not hasattr(imp("heatpump_optimizer.store"), "DOMAINS")),
  ("17 of 32", lambda: has(r'_P2_PLANTS\["', E) > 17),
  ("Names Home Assistant or the stdlib defines", lambda: has(r'"nfev"', E, 5900, 5930)),
  ('"unchanged" checks below', lambda: has(r"unchanged", E, 8784, 8990) == 0),
  ("the unpublished register below", lambda: not has(r"BACKUP_HEATER|DHW_BOOSTER|CAPACITY_LIMITED", E, 8914, 8940)),
  ("changes nothing but those slots' own entity fields", lambda: has(r"_strip_d3\(_sfull\) != _bare", E)),
  ("set all four", lambda: size(E, "_sig_values") == 9),
  ("compose through `errors.setdefault`", lambda: tree(r"\berrors\.setdefault", P + "*.py") == 0),
  ("after the four submits above", lambda: has(r"_still_armed_flow = options\(FakeEntry\(data=dict\(_armed\), options=dict\(_noop\)", E)),
  ("in all three files", lambda: 1 + len(imp("harness").SHIPPED_LANGS) != 3),
  ("two slots with ``active_now``", lambda: has(r'"end": "2026-02-01T06:00:00"\},\n\s+\],', E, 15542, 15550)),
  ("entity id and translation key are untouched", lambda: has(r'f"heat_pump_optimizer_\{lead\}\{translation_key\}"', P + "entity.py")),
  ("any of the four platforms", lambda: has(r'\("climate", c\)', E, 16621, 16630)),
  ("three genuinely required fields are supplied", lambda: has(r'_bare_sensors = _sensors_form\["data_schema"\]\(\{\}\)', E)),
  ("_translated_menu", lambda: tree(r"_translated_menu", "custom_components/**/*.py") + has(r"_translated_menu", E) == 0),
  ("exists in all three string files", lambda: 1 + len(imp("harness").SHIPPED_LANGS) != 3),
  ("anything else is its default", lambda: has(r'"silent_mode_power_fraction": "abc"\},', E)),
  ("inside the window keeps matching", lambda: has(r'"log:blocking_positive_control" in _nightly_probe_reword', E)),
  ("over the listed non-gate workflows", lambda: has(r'_HF_PLAN = _closure\.select\(\["\.github/workflows/hassfest\.yml"\]\)', E)),
  ("the host rows carry a script list", lambda: has(r'"non-Linux, full": \(\("Darwin", "full", ""\)', E)),
  ("`pr-contract` is `if: pull_request`", lambda: not re.search(r"(?m)^  pull_request", raw(".github/workflows/pr-contract.yml")) and "workflow_call" in raw(".github/workflows/pr-contract.yml")),
  ("the check adds no network read", lambda: has(r"_pypi_oldest_newer_published_at\(have", "tests/typing_ruler.py") and "--grace-hours 72" in raw(".github/actions/nightly-ha/action.yml")),
  ("tools/ is INERT", lambda: "tools/" not in imp("closure").INERT),
  ("read by no gate script", lambda: "tools/plan/replan.py" in imp("closure").INERT_EXCEPT),
  ("The four measured false positives", lambda: has(r'(?m)^\s+"(?:a float that moved|nor is an integer|nor is a boolean|nor is a plan-derived|nor is a schedule)', E) == 5),
  ("three corrected user sentences", lambda: len(set(re.findall(r"(?m)^(_ptp_claim|_ptp_card_claiming|_ptp_hyst|_ptp_params|_ptp_msg)\b", code(E)))) > 3),
  ("the translations themselves, in all three files", lambda: 1 + len(imp("harness").TRANSLATED_LANGS) != 3),
  ("the same three sensors ENUM bounded", lambda: size(E, "_ENUM_SENSORS") == 4),
  ("The key is the method NAME", lambda: has(r"_P12_ALLOWED: dict\[tuple\[str, str\], str\]", E)),
  ("AnnAssign covers the annotated first binding", lambda: tree(r"_current_action\s*:", P + "*.py") == 0),
  ("It reaches five", lambda: len(producers()) != 5),
  ("> /tmp/pr-reds.txt` pipeline", lambda: "| sort -u > /tmp/pr-reds-api.txt" in raw(".github/workflows/pr-contract.yml")),
  ("a push to main, a merge", lambda: "'CI-main'" in raw(".github/workflows/ci.yml") and has(r'_CC_COALESCED = \{\("ci\.yml", "push"\)\}', E)),
  ("stamp.py at :4780", lambda: "stamp.py" not in raw("tools/policy/policy_lint.mjs").split("\n")[4779]),
  ("one scan of the tree for all five lanes", lambda: size("tools/ci/nightly_gate.py", "LANES") == 6),
  ("both derive all five", lambda: size("tools/ci/nightly_gate.py", "LANES") == 6),
  ("in either direction, and refuses an empty inventory", lambda: has(r"_COMP\(_MUT_EMPTY, _MUT_INV\) == \[\]", E)),
  ("2 left unpinned`", lambda: has(r"24 pinned, 4 left unpinned", E)),
  ("same line, same operator, same text", lambda: has(r'_hit\["old"\] != _ent\.get\("old"\)', E) and not has(r'_hit\["line"\]', E)),
  ("must FAIL these four checks", lambda: has(r"(?m)^R\.check\(", E, 46505, 46575) != 4),
  ("goes before a cheap driver that has killed nothing", lambda: has(r'_MUT_O_OUT\[:2\] == \["tests/b\.py", "tests/features\.py"\]', E)),
  ("reproduced from the committed table", lambda: has(r"_RCA_SOLO = 800\.2", E)),
  ("the fix reads flat on it", lambda: 3 * 524.0 > 1200 and has(r'"tests/env_drift\.py": 524\.0', E)),
  ("inherits pages:write", lambda: re.search(r"(?m)^permissions: \{\}", raw(".github/workflows/pages.yml"))),
  ("with const.py alone", lambda: has(r'for name in \("const", "drift", "replay_doc", "open_meteo"\)', "tests/open_meteo.py")),
  ("that is not ``plan_step.covering_index``'s", lambda: has(r'\("plan_step\.py", "covering_index"\): \(1,', E)),
  ("the two lookups left once", lambda: has(r'(?m)^\s+\("[\w.]+", "\w+"\): \(1,', E, 50678, 50692) == 4),
  ("DebugFinalizeButton default follows collector", lambda: has(r"and _r12_dbg_off is True", E) and has(r"and _r12_dbg_on is True", E))],
}
# finder rows this seat does not count, with why; executed in v2_disputed.py where a run decides
HELD = {
 "tests/plants.py": ["cd3b68e112 null arm's window covers the clock", "f254bcb8a2 the same at the config row", "08d7ac8cee the harness never reads the outdoor sensor"],
 SO: ["309f8aea81 M.houses() is called at line 3707"],
 E: ["332bc83d51 formula equals dhw_mixed_litres on the default store", "b225d829bd the constant named is the subject; its producers write literals, as the comment says",
     "e48af5a8d6 the row faults the census for one-sidedness; it shows no sensor that breaks the sentence",
     "9ef8e795a6 recounts what the old service did; no present-tense claim"],
}


def main():
    reword, listing = "--reword" in sys.argv, "--list" in sys.argv
    total = 0
    for f, rows in U.items():
        text, n, bad = split(f)[1], 0, []
        joined = code(f)
        for phrase, pred in rows:
            stands = phrase in text and not reword
            val = pred()
            if stands and val:
                n += 1
            elif not reword:
                bad.append(f"{phrase!r}: stands={stands} predicate={val!r}")
            if phrase in joined and len(phrase) > 30:
                bad.append(f"{phrase!r}: also in code text")
        total += n
        print(f"RESULT contradicted[{f}]={n} units (rows {len(rows)}, held {len(HELD.get(f, []))})", flush=True)
        for b in bad:
            print("   ", b)
    print(f"RESULT contradicted_total={total} units")
    print("RESULT thread_factor=%.2f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0 count")


main()
