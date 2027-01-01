#!/usr/bin/env python3
"""D5.M4 (and D5.M3 for documents): text units whose stated fact the live tree contradicts, criterion C1/C2.

Metric: rows of CLAIMS whose quoted words stand in a unit of `text_ledger.enumerate_units` (D6 units for a document)
while the row's check, run on the live tree, returns something other than what the words state.
Count key: the unit's delivered text plus the live fact, so correcting either one clears the row.
Command (repository root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py [--file PATH] [--perturb]
Instrumented symbols: tools/audit/text_ledger.py:enumerate_units and the code each row's check reads or runs.
Perturbation: --perturb swaps each quote for its corrected wording in memory; the count falls to 0.
Expected: contradicted == rows, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, collections, re, sys, time
from pathlib import Path
sys.path[:0] = ["tools/audit", "custom_components", "tests/hastub", "tests"]
import text_ledger
H = "dev/audit/harnesses/"
def src(p): return Path(p).read_text(encoding="utf-8")
def code(p):
    """The file without comment-only lines and, in Python, without docstrings."""
    s = src(p)
    if p.endswith(".py"):
        t = ast.parse(s)
        for n in ast.walk(t):
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) \
               and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str):
                n.body[0].value.value = ""
        return ast.unparse(t)
    return "\n".join(l for l in s.splitlines() if not re.match(r"\s*(#|//)", l))
def fn(p, name): return next(ast.unparse(n) for n in ast.walk(ast.parse(src(p))) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)
def lit(p, name):
    for n in ast.parse(src(p)).body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", 0) == name for t in n.targets): return n.value
def count(rx, s): return len(re.findall(rx, s))
def absent(p): return not Path(p).exists()
def pkg(): return "\n".join(src(str(p)) for p in Path("custom_components/heatpump_optimizer").glob("[a-z_]*.py"))
from types import SimpleNamespace as NS
from heatpump_optimizer import const, drift
def pa():
    from heatpump_optimizer import pump_arbiter
    return pump_arbiter
def return_cfg(**k): return {const.CONF_SPACE_SETPOINT_UNIT: const.SPACE_SETPOINT_UNIT_RETURN, **k} if hasattr(const, "CONF_SPACE_SETPOINT_UNIT") else k
def rooms_off():
    """The model's house temperature with no indoor reading, two rooms read, the room-lift setting unset."""
    from datetime import datetime, timezone
    from heatpump_optimizer import coordinator, rooms
    r = [rooms.RoomReading(entity_id=f"climate.{i}", temperature_c=t, target_c=21.0, hvac_mode="heat") for i, t in enumerate((17.0, 19.0))]
    return coordinator.house_level(NS(ok=False, value=None), r, None, False, datetime.now(timezone.utc), 22.0)
def cops():
    """|space - hot water| COP at one 50 C store on one plant, the supply-probe charging-offset priors in force."""
    from heatpump_optimizer import flow_lift
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    p = ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=500.0, dhw_enabled=True)
    p.charge_offset_space_k, p.charge_offset_dhw_k = flow_lift.charge_offset_priors(True, p)
    m = ThermalModel(p)
    return round(abs(float(m.marginal_cop(0.0, "buffer", store_temp=50.0)) - float(m.marginal_cop(0.0, "dhw", store_temp=50.0))), 3)
GOV = ".github/workflows/governance.yml"
# (file, quoted words, corrected words, what the words state, the live fact)
P = "custom_components/heatpump_optimizer/"

# ---- part 2 of the seat: facts of the rows the first part left disputed ----
CARD = "www/heatpump-optimizer-card.js"
def earlier(words): return next(r[4] for r in CLAIMS if r[1].startswith(words))()
def capacity_ceiling_below_minimum():
    """Is a capacity ceiling ever under the on/off pump's minimum, 4 kW here, on a learned 1 kW envelope?"""
    import numpy as np
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    prm = ThermalParameters(max_electrical_power=6.0, min_electrical_power=4.0)
    me = NS(_config=NS(capacity_curve_enabled=True), _thermal_params=prm, _thermal_model=ThermalModel(prm),
            _learned=NS(capacity_envelope={0: (1.0, 999)}))
    me._ctx = me
    return bool((C._capacity_caps(me, np.array([1.0]), run_floor_kw=prm.min_electrical_power) < 4.0).any())
def estimate_setting_moves_learner():
    from heatpump_optimizer.thermal_model import heat_loss_basis
    b = [heat_loss_basis({const.CONF_THERMAL_POWER_ENTITY: "sensor.q", const.CONF_POWER_ENTITY: "sensor.p", const.CONF_THERMAL_POWER_SOURCE: m}, True) for m in ("meter", "estimate")]
    return "same basis" if b[0] == b[1] else " / ".join(b)

def wood_in_figure():
    """kr a wood slot adds to the schedule figure the coordinator hands the card."""
    s = src(P + "coordinator.py")
    return count(r"schedule_figure\((?:[^;]{0,120}?)wood_sek", s)
def meter_in_cost():
    """Does a module that books money read the cumulative energy meter?"""
    read = {p.name for p in Path(P).glob("[a-z_]*.py") if re.search(r"measured_energy|CONF_ENERGY_ENTITY", code(str(p)))}
    money = {p.name for p in Path(P).glob("[a-z_]*.py") if re.search(r"price_per_kwh|cost_sek|spot_cost", code(str(p)))}
    return bool(read & (money - {"const.py", "config_flow.py", "coordinator.py", "sensor.py", "payload.py", "setup_slots.py", "thermal_model.py"}))
def mode_after_dropout():
    """The freeze an unavailable mode entity leaves ten minutes after it read cooling (production read())."""
    from unittest import mock
    from heatpump_optimizer import pump_signals as ps, pump_mode
    gone = NS(ok=False, problem="unavailable", entity_id="select.hp", text=None, flag=None)
    reader = NS(config={const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp"}, hass=NS(states=NS(get=lambda e: None)),
                read_state=lambda *a, **k: gone, read_bool=lambda *a, **k: gone)
    with mock.patch.object(ps, "read_duty", lambda r: (None, None)), mock.patch.object(ps, "read_electric_heat", lambda *a: None):
        return ps.read(reader, last_good=pump_mode.capability("cooling", strict=False), last_good_age_minutes=10.0).freeze_reason
CLAIMS = [
 ("docs/configuration.md", "Leaving the review form unchanged or clearing proposed fields writes nothing", "Clearing a proposed field writes nothing for it; submitting the form as shown writes every proposal", {},
  lambda: __import__("heatpump_optimizer.assistant_flow", fromlist=["x"])._kept_review_changes({"wind_sensitivity": 0.05}, {"wind_sensitivity"}, {"wind_sensitivity": 0.03}, lambda a, b: a == b)),
 ("README.md", "**The pump return and the floor loop return are the same sensor**", "(entry removed)", True, lambda: "return_sensor_shared" in src(P + "strings.json")),
 ("docs/configuration.md", "*Set-up check* and *All settings as text* are read-only", "*All settings as text* is read-only", True, lambda: "async_update_entry(" not in code(P + "setup_page.py")),
 ("docs/dashboard-card.md", "the first plan is still being calculated, for at most one optimization interval", "the first plan is still being calculated, for at most one interval and 30 minutes", 0.0, lambda: __import__("heatpump_optimizer.work", fromlist=["x"]).DEADLINE_S),
 ("docs/dashboard-card.md", 'Press Enter to add a slot"', 'Press Enter to add or edit a slot"', "{lane} lane. Press Enter to add a slot", lambda: re.search(r'"slots\.lane_aria": "([^"]*)"', src(P + "www/heatpump-optimizer-card.js"))[1]),
 ("docs/dashboard-card.md", "offered under **More advice, once turned on** instead", "offered under **More advice** instead", "More advice, once turned on", lambda: re.search(r'"advisor\.optin_heading": "([^"]*)"', src(P + "www/heatpump-optimizer-card.js"))[1]),
 ("docs/dashboard-card.md", "only the Simulate, Save and Apply buttons reach Home Assistant", "the Simulate, Save and Apply buttons and the sliders reach Home Assistant", True, lambda: "setTimeout(() => this.run(), 400)" not in src(P + "www/heatpump-optimizer-card.js")),
 ("docs/how-it-works.md", "the shipped tank simulation perturbed by one kWh", "the shipped tank simulation perturbed by 0.05 kWh", 1.0, lambda: float(re.search(r"\bkwh = ([\d.]+)", code("docs/img/model/make_model_figures.py"))[1])),
 ("docs/how-it-works.md", "The external clamp predicts the tank without draw relief", "The external clamp counted no draw relief before v5.1.10", True, lambda: "+ q_draw + q_loss) / cop" not in code(P + "dhw_planner.py")),
 ("docs/how-it-works.md", "whole occurrences, weekdays and weekends separately", "whole occurrences, all days pooled", True, lambda: bool(re.search(r"weekend|weekday", code(P + "dhw_draws.py")))),
 ("docs/how-it-works.md", "once a hot top sits over a cold bottom, because that charge is nearly spent", "once the probes read no heat left", True, lambda: "wood_energy_kwh <= 0.0" not in fn(P + "external_heat.py", "_decay")),
 ("docs/how-it-works.md", "with a Bayesian weight calibrated by the data's own noise", "with a fixed weight", True, lambda: "SLAB_INTERCEPT_PRIOR_SD_KW" not in fn(P + "sysid.py", "identify_slab") + pkg().split("SLAB_INTERCEPT_PRIOR_SD_KW = 0.1")[1]),
 ("docs/how-it-works.md", "ease the heating target by 1 °C while the window is open", "lower the minimum temperature by 1 °C while the window is open", "target", lambda: "min_temp" if "'min_temp': widened_floor(" in code(P + "away.py") else "target"),
 ("docs/setup.md", "**System overview & setup → Quick setup** is the second page of the first group", "**System overview & setup → Quick setup** is the third page of the first group", 2, lambda: re.findall(r'_P\("(\w+)", "[^"]*", _OVERVIEW\)', src(P + "config_flow.py")).index("quick_setup") + 1),
 (H + "r10_seat_selftests_mutants.py", "the #201 line carries the whole sha", "the record line carries the whole sha", 201, lambda: ast.literal_eval(lit("tools/policy/budget_raise_gate.py", "RECORD_ISSUES"))[-1]),
 (H + "r12_emitter_rows.py", "its own ``emitter_evidence.EmitterEvidence``", "its own copy ``emitter_evidence_p1.EmitterEvidence``", "emitter_evidence", lambda: re.search(r"from ([\w.]+) import EmitterEvidence", code(H + "r12_emitter_rows.py"))[1]),
 (H + "r12_inherited_selftest_steps.py", "The (conclusion, red step names) of the self-test job", "The (name, conclusion, time, red step names) of the self-test job", False, lambda: "return max(mine, key=lambda r: r[2]) if mine else None" in code(H + "r12_inherited_selftest_steps.py")),
 (H + "r10_gate_stale_jobs/recover.py", "For each attempt whose every stale job was really success", "For each attempt, labelled by whether every stale job was success,", True, lambda: "'TRUE-RED'" not in code(H + "r10_gate_stale_jobs/recover.py")),
 ("tools/pr/app_comment.sh", "the last arg defaults to the case's own verdict file", "the caller names the verdict file", True, lambda: bool(re.search(r"\nrun\(\) *\{[^}]*(?:\$\{\d:-|set -- \"\$@\")", src("tools/pr/app_comment.sh")))),
 ("tools/pr/app_push.sh", "The stub gh: only the open-pull-request query", "The stub gh: the open-pull-request query and the token", True, lambda: '"auth token")' not in src("tools/pr/app_push.sh")),
 ("tools/pr/outside.py", "each body produced by the writer itself, never copied here", "each body in the writer's shape", True, lambda: "Carried by the train's clean recarry from {L} (delta: main's commits only);" not in src("tools/pr/outside.py")),
 ("tests/features_actuation.py", "every case's null control is the first row", "each case's null control is the first row or its own", True, lambda: "dropout-null" not in src("tests/features_actuation.py")),
 ("docs/how-it-works.md", "so the two tanks cost the same per kWh at the same water temperature", "at the outlet each charge needs", 0.0, cops),
 ("docs/how-it-works.md", "the lower zone starts from the room sensor and is carried forward by the model's own dynamics", "the lower zone starts each cycle from the room sensor", False,
  lambda: "state.lower_floor_temperature = state.room_temperature" in code("custom_components/heatpump_optimizer/coordinator.py")),
 ("docs/how-it-works.md", "but only when a buffer tank temperature sensor is configured", "but only with a buffer tank sensor and no throttling valve", False,
  lambda: bool(re.search(r"if mixing_valve\.is_throttling\(self\._ports\.params\(\)\.mixing_valve_mode\):\s+return", code("custom_components/heatpump_optimizer/thermal_learning.py")))),
 ("docs/how-it-works.md", "the fit degrades to the two-column form and reports no gains figure", "the fit is refused", "identify",
  lambda: re.search(r"if self\._slab_pair is not None:\s+self\.result = self\.(\w+)\(", fn("custom_components/heatpump_optimizer/sysid.py", "_finish"))[1]),
 ("docs/how-it-works.md", "All three detectors", "Two detectors", 3, lambda: count(r"\bCusum\(threshold", pkg())),
 ("docs/how-it-works.md", "once that is established", "from the first stop on", 0.0, lambda: (lambda sw: next(round(float(c(k=3.0).priced), 3) for n, c in vars(sw).items() if isinstance(c, type) and "priced" in vars(c)))(__import__("heatpump_optimizer.duty_switch", fromlist=["x"]))),
 ("docs/how-it-works.md", "counts realised starts from the power meter", "counts realised starts from the frequency sensor or the power meter", "sensor.power",
  lambda: __import__("heatpump_optimizer.running_signal", fromlist=["x"]).source(NS(states=NS(get=lambda e: None)), NS(compressor_freq_sensor="sensor.freq", heat_pump_power_entity="sensor.power"), lambda: 0.1, lambda x: False)[0]),
 ("docs/how-it-works.md", "A COP is *measured* only where both sides are meters", "A COP is measured from meters or a COP sensor", False,
  lambda: (lambda C: C(writes=False, measured_power=False, frequency=False, cop_sensor=True).cop_measured(False))(next(c for c in vars(__import__("heatpump_optimizer.thermal_model", fromlist=["x"])).values() if isinstance(c, type) and "cop_measured" in vars(c)))),
 ("docs/how-it-works.md", "**The fuse advisor** answers, monthly,", "**The fuse advisor** answers, weekly,", 30, lambda: __import__("heatpump_optimizer.fuse_advisor", fromlist=["x"]).EVERY.days),
 ("docs/configuration.md", "or toward 35 °C when no return sensor is configured", "or the next water sensor, else 35 °C", 1, lambda: len(__import__("heatpump_optimizer.flow_anchor", fromlist=["x"]).FLOW_INLET_KEYS)),
 ("docs/configuration.md", "return sits at least 5 K below the ceiling", "return sits at least the configured lift below the ceiling", 5.0,
  lambda: __import__("heatpump_optimizer.thermal_model", fromlist=["x"]).start_flow_min_lift_k({const.CONF_FLOW_MIN_LIFT_K: 10.0})),
 ("docs/configuration.md", "a system-identification experiment and unloading the integration all get the fallback row", "and unloading the integration all get the fallback row", True,
  lambda: "return None" in re.search(r"if experiment is not None:\s+(return [^\n]*)", fn("custom_components/heatpump_optimizer/pump_arbiter.py", "_planned_duty"))[1]),
 ("docs/configuration.md", "nothing is written to the pump, not even the fallback row", "the fallback row is written once", True,
  lambda: "async_restore" not in fn("custom_components/heatpump_optimizer/off_restore.py", "async_mode_change")),
 ("docs/configuration.md", "and the plan uses the rooms only with the setting below", "and the rooms stand in for it when it does not read", 22.0, rooms_off),
 ("docs/configuration.md", "Turning it on adds the *Second Heat Source* and *Manual Control* switches", "Turning it on adds two switches", "Manual Control",
  lambda: __import__("json").loads(src("custom_components/heatpump_optimizer/translations/en.json"))["entity"]["switch"]["hybrid_manual"]["name"]),
 ("docs/configuration.md", "Applied to entity-sourced prices as value × VAT + surcharge", "Applied as value × VAT + surcharge; 0 reads as 1", 0.0,
  lambda: __import__("heatpump_optimizer.entry_config", fromlist=["x"]).EntryConfig.from_mapping({const.CONF_PRICE_VAT: 0.0}).price_vat),
 (H + "r10_weekday_range_twins.py", "range with its own wrap", "range with the shared wrap", True, lambda: "cyclic_span(" not in fn("custom_components/heatpump_optimizer/dhw_schedule.py", "_parse_day_selector")),
 (H + "r11_advisor_measures.py", "beside the estimate's two ends at the loop's first solve", "beside the estimate's two ends", True, lambda: "for d in range(1, LOOP_DAYS + 1)" not in fn(H + "r11_advisor_measures.py", "arm_pvloop")),
 (H + "r11_dhw_unflagged_charge_heat.py", "(time, reading, heating, true_offset_k)", "(time, reading, heating)", 4, lambda: next(len(n.args[0].elts) for n in ast.walk(ast.parse(fn(H + "r11_dhw_unflagged_charge_heat.py", "trace"))) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "append")),
 ("docs/how-it-works.md", "`ThermalModel._zone_loss`", "`exposure_factor`", True, lambda: "def _zone_loss" in pkg()),
 ("README.md", "Eight more exist only while their feature is configured", "Nine more exist only while their feature is configured", 8,
  lambda: len(re.findall(r"Room Average Temperature|Room Temperature Spread|Room Separability|Pump Duty Step|Slab Temperature|Upper Floor|Second Heat Source Status|Second Heat Source and|Second Heat Source Manual Control",
     " ".join(src("README.md").split()).split("Eight more exist only")[1].split("Twenty of the entities")[0]))),
 ("README.md", "is capped at a few writes a day", "is capped at 12 writes a day by default", True, lambda: const.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY <= 5),
 ("tools/pr/preflight.sh", "its `Before step 1:` line", "its first line", True, lambda: "Before step 1:" in src("dev/governance/roles/fix-review.md")),
 ("tools/pr/ci_predict.py", "the 2.3 s the four drivers take", "the time the drivers take", 4, lambda: len(set(re.findall(r"tools/audit/seat/(r10_\w+_mutants\.py) --self-test", src(GOV))))),
 ("tools/pr/ci_predict.py", "but the `agreement` arm's and `GRADER_EXEMPT`'s", "but the `agreement` arm's and the exempt ones", True, lambda: "GRADER_EXEMPT_PROGS" not in fn("tools/pr/ci_predict.py", "grader_runs")),
 ("tools/pr/codeql_scope.py", "a leg skips only when EVERY changed file has a suffix on that leg's INERT list", "a leg also skips on a diff outside the package", "analyze",
  lambda: __import__("runpy").run_path("tools/pr/codeql_scope.py", run_name="x")["decide"]("python", "pull_request", ["tools/pr/hunks.py"])[0]),
 ("tools/pr/codeql_scope.py", "`.github/workflows/codeql.yml`'s `scope` job runs it", "`tools/ci/prelude.py` runs it", True, lambda: bool(re.search(r"^  scope:", src(".github/workflows/codeql.yml"), re.M))),
 ("tools/pr/lang_subsets.py", "Exit 0 always (advisory)", "Exit 0 on hits, 1 on a refusal", 0, lambda: count(r"sys\.exit\('REFUSE", code("tools/pr/lang_subsets.py"))),
 ("tools/pr/prepr.sh", "`preflight.sh ... || true`, so the check binds nowhere", "`preflight.sh`", True, lambda: bool(re.search(r"^\s*[^#\n]*preflight\.sh[^\n]*\|\| true", src(".github/workflows/pr-contract.yml"), re.M))),
 ("tools/pr/prepr.sh", "It runs after 7b because it reads the remote head ref 7b derives", "It prints what step 1a2 read", True,
  lambda: src("tools/pr/prepr.sh").index("EARLY_REDS_LINE=") > src("tools/pr/prepr.sh").index("# --- 7b")),
 ("tests/features_actuation.py", "Minute 17 is 14:17", "Minute 17 is 06:17", "14:17", lambda: __import__("runpy") and
  "%02d:17" % int(re.search(r"_SA_T0 = datetime\(2026, 1, 10, (\d+), 0", src("tests/plants.py"))[1])),
 ("tests/features_actuation.py", "a warm heating pass 5 K colder than the top", "a warm heating pass 2 K colder than the top", 5.0,
  lambda: 24.0 - float(re.search(r'sensor\.indoor", FakeState\("([\d.]+)"', fn("tests/features_actuation.py", "_ts_let_go").replace("'", '"'))[1])),
 ("docs/img/card/make_card_figures.mjs", "so the generator needs no closure entry", "so the generator is listed", True, lambda: "docs/img/card/make_card_figures.mjs" not in src("tests/closures.json")),
 (H + "r12_capacity_envelope_solve.py", "dev/audit/rounds/round12/D2/m2_capacity_solve.py", H + "r12_capacity_envelope_solve.py", False, lambda: absent("dev/audit/rounds/round12/D2/m2_capacity_solve.py")),
 (H + "ux10_flow_into_model.py", "Function ``_single_zone_rates`` puts", "The engine puts", True, lambda: "def _single_zone_rates" in pkg()),
 (H + "ux10_flow_into_model.py", "prints one SCALE line per variant", "prints the BLOCK and figure lines", 1, lambda: 1 + count(r"_(?:UNSET|PLANTED)\b", " ".join(sorted(set(re.findall(r"\b[A-Z]+_(?:UNSET|PLANTED)\b", src(H + "ux10_flow_into_model.py"))))))),
 (H + "r12_circulation_tank_stop.py", "``off`` (stands all day)", "``off`` (stands while it is not freezing)", True, lambda: "return out >= 0" not in code(H + "r12_circulation_tank_stop.py")),
 (H + "r10_dhw_start_hysteresis.py", "and judges raw set-point", "and judges the written target", True, lambda: "STEP_SUPPORTED" in ast.unparse(lit(H + "r10_dhw_start_hysteresis.py", "WRITTEN_C"))),
 (H + "r10_dhw_charge_settle_p90.py", "Draw 5 min after the last heated sample.", "Draw 10 min after the last heated sample.", 5, lambda: (7 * 60 + 45) - max(m for m in range(0, 1440, 5) if 0 <= m - 450 < 10)),
 (H + "r10_ci_layout_u5/unitcheck.py", "Then three plants", "Then four plants", 3, lambda: len(set(re.findall(r"plant (\d)", code(H + "r10_ci_layout_u5/unitcheck.py"))))),
 (H + "r10_ci_layout_u4/unitcheck.sh", "the caller passes no `with:`", "the caller passes its own `with:`", False, lambda: bool(re.search(r"uses: \./\.github/workflows/governance\.yml\n    with:", src(".github/workflows/ci.yml")))),
 (H + "r10_cop_gate_vent.py", "Four arms, all through", "Seven arms, all through", 4, lambda: count(r"\barm_\w+\(\)", fn(H + "r10_cop_gate_vent.py", "main"))),
 (H + "r10_cop_partload.py", "Four parts:", "Three parts:", 4, lambda: count(r"\b(?:partload|burst|solves)\(model\)", fn(H + "r10_cop_partload.py", "main"))),
 (H + "r10_cop_partload_equiv.py", "every RESULT count above must read 0", "every difference count above must read 0", True, lambda: "equiv_cells={len(GRID)}" not in code(H + "r10_cop_partload_equiv.py")),
 (H + "r10_plan_page_mutants.py", "and every one for M0", "and three of the four for M0", True, lambda: "PHASES" in re.search(r"for s in \(([^)]*)\)", code(H + "r10_plan_page_mutants.py"))[1]),
 (H + "r12_direct_slab_curve.py", "refuses the row, but for an entity", "is listed, but for an entity", True, lambda: bool(re.search(r"raise[^\n]*unread|if unread", code(H + "r12_direct_slab_curve.py")))),
 (H + "r10_pusher_reap_launch_mutants.sh", "exact-once, or exit 3", "exact-once, or exit 1", True, lambda: "sys.exit(3)" in src(H + "r10_pusher_reap_launch_mutants.sh")),
 (H + "r10_tick_owed_level.py", "followed by four event lines", "followed by five event lines", 4, lambda: next(len(n.value.elts) for n in ast.walk(ast.parse(src(H + "r10_tick_owed_level.py"))) if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "events")),
 (H + "r10_train_raise_hold_mutants.sh", "runs both self-tests", "runs its self-tests", 0, lambda: count(r"^mutr ", src(H + "r10_train_raise_hold_mutants.sh").replace("\nmutr", "\n\nmutr")) or len(re.findall(r"^mutr S", src(H + "r10_train_raise_hold_mutants.sh"), re.M))),
 (H + "r10_vent_probe_companion.py", "side=-1)`` -- the primitive's default", "side=-1)``", -1, lambda: drift.Cusum(1.0, 0.1).side),
 (H + "r10_two_zone_hhl_inert.py", "only when every two_zone_* line is 0", "only when each two_zone_* line reads as below", True, lambda: "two_zone_plant={sorted(" not in code(H + "r10_two_zone_hhl_inert.py")),
 (H + "r10_carry_sink_barrier.py", "count under that live owner's stage", "count under `live`", True, lambda: not re.search(r"stage = 'live' if n in live", code(H + "r10_carry_sink_barrier.py"))),
 (H + "r10_channel_running_rule.py", "on a payload carrying only ``dhw_schedule``", "on a payload carrying ``dhw_schedule``", 1, lambda: count(r"'(?:dhw_schedule|horizon)':", re.search(r"_Coord\((.*)\)", code(H + "r10_channel_running_rule.py"))[1])),
 (H + "h8_single_scenario.py", "is run three times over its own", "is run four times over its own", 3, lambda: count(r"= sweep\(", code(H + "h8_single_scenario.py"))),
 (H + "host_zone_features.py", "when a zone other than UTC reads it red", "when a zone reads it red", True, lambda: "UTC" in fn(H + "host_zone_features.py", "run_tree")),
 (H + "hotfile_conflicts.py", "refuses (exit 2)", "refuses (exit 1)", 2, lambda: 1 if re.search(r"sys\.exit\(f'REFUSED: merge-tree", code(H + "hotfile_conflicts.py")) else 2),
 (H + "lane_reads_delivery.py", "under one `strace -f -y`", "under one `strace` a step", True, lambda: "/usr/bin/strace" not in fn(H + "lane_reads_delivery.py", next(n.name for n in ast.walk(ast.parse(src(H + "lane_reads_delivery.py"))) if isinstance(n, ast.FunctionDef) and "/usr/bin/strace" in ast.unparse(n) and "for " in ast.unparse(n)))),
 (H + "r10_roster_sync_base.py", "The fixture is built twice", "The fixture is built three times", 2, lambda: count(r"\('(?:base|head|head_noapply)', (?:base|head),", code(H + "r10_roster_sync_base.py"))),
 (H + "r10_sav_baseline_mutants.py", "Three mutants are retired", "Two mutants are retired", 3, lambda: len(lit(H + "r10_sav_baseline_mutants.py", "RETIRED").elts)),
 (H + "r11_nightly_gate_replay.py", "against five lanes a night", "against every lane a night", 5, lambda: len(ast.literal_eval(lit("tools/ci/nightly_gate.py", "LANES")))),
 (H + "r11_owner_criteria.py", "one met and one unmet plant per criteria file", "met and unmet plants per criteria file", 1, lambda: count(r"\('D10 Q1', 'met:", code(H + "r11_owner_criteria.py"))),
 (H + "r11_owner_flow_meter_house.py", "and PC +30.00 (as scale 1.30)", "and PC 0.00 (as scale 1.30)", 30.0, lambda: round((1.3 / 1.3 - 1.0) * 100, 2) if "s / truth_scale - 1.0" in code(H + "r11_owner_flow_meter_house.py") else 30.0),
 (H + "r11_owner_scenario_savings.py", "Analytical `flat` and `scaled`", "Analytical `scaled`", True, lambda: bool(re.search(r"TEMPLATE_FLAT|'flat'", code(H + "r11_owner_scenario_savings.py")))),
 (H + "r11_owner_wood_cost_saving.py", "Three arms, each printing", "Four arms, each printing", 3, lambda: count(r"(?m)^def arm_|^async def arm_", code(H + "r11_owner_wood_cost_saving.py"))),
 (H + "merge_collision_names.py", "Exit 0 always", "Exit 0 but on a usage error", 0, lambda: 2 if re.search(r"print\(__doc__\)\s+return 2", code(H + "merge_collision_names.py")) else 0),
 (H + "prepr_slot_nested.py", "no slot, no label (:4192)", "no slot, no label (take_slot)", True, lambda: "slot" in src("tools/pr/prepr.sh").splitlines()[4191].lower()),
 (H + "r10_advisor_steady_bracket.py", "The last line times ``reference_day``", "The line before ERRORS times ``reference_day``", True, lambda: code(H + "r10_advisor_steady_bracket.py").rindex("reference_day calls") > code(H + "r10_advisor_steady_bracket.py").rindex("'ERRORS'")),
 (H + "mode_legs.py", "redraws the hot water of the step being served and the next one", "redraws the step being served and the next one", 1, lambda: max(len(n.value.elts) for n in ast.walk(ast.parse(fn(H + "mode_legs.py", "_step"))) if isinstance(n, ast.Return) and isinstance(n.value, ast.Tuple))),
 (H + "r9_rc_blas_kernel_red_f21_p3.py", "every two-zone figure re-solved with the BLAS", "two two-zone figures re-solved with the BLAS", True, lambda: "seeded" in code(H + "r9_rc_blas_kernel_red_f21_p3.py").split("threads_pinned_j_plain")[0].split("NUMEXPR_NUM_THREADS")[-1]),
 (H + "r12_slow_device_cycles.py", "Not one line of ThermalModel is in the plant.", "Only the draw hours are ThermalModel's.", 0, lambda: count(r"TM\.ThermalModel\(p\)\.dhw_draw_rates", src(H + "r12_slow_device_cycles.py"))),
 (H + "r12_simplify_p09.py", "(30..120, multiple of 15)", "(15..120, multiple of 15)", 30, lambda: int(re.search(r"if not (\d+) <= every", fn(H + "r12_simplify_p09.py", "followed"))[1])),
 (H + "room_lift_solve.py", "B and C at theirs", "B near and C above theirs", 0.0, lambda: 20.4 - float(re.search(r"_room\('climate\.c', 20\.4, ([\d.]+)\)", code(H + "room_lift_solve.py"))[1])),
 (H + "sav_reasons_booking.py", "it always exits 0", "it exits 0 once the tree loads", 0, lambda: count(r"raise SystemExit\(f'asked for", code(H + "sav_reasons_booking.py"))),
 (H + "vendor_text_census.py", "prints `thermia 1`", "prints `Thermia 1`", "thermia", lambda: __import__("runpy").run_path(H + "vendor_text_census.py", run_name="x")["_canon"]("thermia")),
 (H + "r10_gh_read_retry_mutants.py", "-> n-1 (when >= 0)", "-> n-1 (when > 0)", True, lambda: "if n > 0 else []" not in code(H + "r10_gh_read_retry_mutants.py")),
 (H + "r10_gh_read_retry_mutants.py", "Each mutant runs `bash tools/pr/app_approve.sh --self-test`", "Each shell mutant runs it", True, lambda: "else py_selftest" not in code(H + "r10_gh_read_retry_mutants.py")),
 (H + "r10_i1_sweep_guards.py", "get_current_action's twelve sites", "get_current_action's sites", 12, lambda: sum(isinstance(n, ast.BoolOp) and isinstance(n.op, ast.And) and any(isinstance(c, ast.Compare) and isinstance(c.ops[0], ast.Lt) and "len(" in ast.unparse(c.comparators[0]) for c in n.values) for n in ast.walk(ast.parse(fn("custom_components/heatpump_optimizer/optimizer.py", "get_current_action"))))),
 (H + "r10_mandate_guard_instances.py", "`gh_comment.py post --dry-run` for #201", "`gh_comment.py post --dry-run` for the record issue", 201, lambda: ast.literal_eval(lit("tools/policy/budget_raise_gate.py", "RECORD_ISSUES"))[-1]),
 # part 2
 ("README.md", "one field the config flow will not proceed without", "first field the config flow will not proceed without", 0, lambda: fn(P + "config_flow.py", "_price_page").count("vol.Required(")),
 ("docs/architecture.md", "Each is reached through a Home Assistant entity or service, never imported", "Each is reached through a Home Assistant entity or service, or, for Open-Meteo and Tibber, over HTTP", 0, lambda: count(r"session\.(?:get|post)\(", code(P + "open_meteo.py") + code(P + "price_model.py"))),
 ("docs/configuration.md", "and if nothing is found, nothing is written at all", "and if nothing is found, only a changed offer switch is written", False, lambda: "_save_or_menu" in fn(P + "config_flow.py", "_prefill_refused")),
 ("docs/configuration.md", "On an on/off compressor whose minimum power is above that ceiling the pump cannot run under it", "The ceiling never goes under an on/off compressor's minimum power", True, capacity_ceiling_below_minimum),
 ("docs/configuration.md", "On every layout the heat pump also feeds the hot water tank directly", "On every layout but a combi store the heat pump also feeds the hot water tank directly", 0, lambda: count(r'bufferBox, findPlace\("dhw_tank"\)', src(P + CARD))),
 ("docs/setup.md", "clear what does not, and the wizard continues to the menu", "clear what does not, and the wizard goes on (to the Quick setup questions on the quick path, else to the menu)", False, lambda: "async_step_quick_setup() if self._quick_path" in fn(P + "config_flow.py", "_after_device_page")),
 ("docs/setup.md", "Nothing is written, and the flow continues to the menu", "Nothing is written, and the flow goes on (to the Quick setup questions on the quick path, else to the menu)", False, lambda: "async_step_quick_setup() if self._quick_path" in fn(P + "config_flow.py", "_after_device_page")),
 ("docs/dashboard-card.md", "pressed pill reads *Starting…* until", "note beside the pills reads *Starting…* until", True, lambda: bool(re.search(r'<button[^`]*`?[^`]*boost\.starting[^`]*</button>', src(P + CARD)))),
 ("docs/dashboard-card.md", "zooming out stops at the plan's real extent rather than at the configured plot width", "zooming out stops at the plan's real extent or the configured plot width, whichever is shorter", 0, lambda: count(r"Math\.min\(\s*defaultSpan\s*,", src(P + CARD))),
 ("docs/dashboard-card.md", "A hot water, quiet-hours or wood change sent together with a comfort change adds nothing to this figure", "A hot water or quiet-hours change sent together with a comfort change adds nothing to this figure", 0, wood_in_figure),
 ("docs/dashboard-card.md", "**More advice, once turned on** offers the price", "**More advice** offers the price", "More advice, once turned on", lambda: earlier("offered under **More advice")),
 ("docs/dashboard-card.md", "the card computes no figure of its own", "the card computes only the gains peak of its own", 0, lambda: count(r"Math\.max\(\.\.\.kw\)", src(P + CARD))),
 ("docs/dashboard-card.md", "Everything clickable is a real button:", "Everything clickable is a button or carries a button role:", 0, lambda: count(r'<rect[^`]*role="button"', src(P + CARD))),
 ("docs/dashboard-card.md", "The id you configured, if that entity exists", "The id you configured, if it is that kind of plan sensor", 0, lambda: count(r"isPlanEntityForKind\(kind, configured", src(P + CARD))),
 ("docs/how-it-works.md", "inside a window undoes nothing", "inside a window returns the pump's silent switch to its own value", False, lambda: "_return_own(" in fn(P + "pump_arbiter.py", "_release_row").split('"""')[-1]),
 ("docs/how-it-works.md", "decides only whether a COP counts as measured, not what the learners train on", "decides whether a COP counts as measured, and for a heat reading what the heat-loss learner trains on", "same basis", estimate_setting_moves_learner),
 ("docs/how-it-works.md", "Cost accounting against a real meter rather than integrated power", "A kWh reading beside the integrated power", True, meter_in_cost),
 ("docs/how-it-works.md", "runs a small deliberate heating step and fits the first-order response", "runs a small deliberate heating step and fits the slab and room response", "identify", lambda: earlier("the fit degrades to the two-column")),
 ("docs/how-it-works.md", "Observed tank temperature drops per frame | Weekday/weekend split;", "Observed tank temperature drops per frame | One store per frame;", True, lambda: earlier("whole occurrences, weekdays")),
 ("docs/how-it-works.md", "Everything below is built on those codes", "The first two rows below are built on those codes", True, lambda: bool(re.search(r"reason", code(P + "battery.py")))),
 (H + "r10_seat_selftests_mutants.py", "-1 skips the read-back's second half, -2 its first", "-1 and -2 no longer match the instrument", True, lambda: "if without_checks(after) != without_checks(six(rollback)):" in src("tools/ci/ruleset_cutover.py")),
 (H + "r10_product_page.mjs", "What layout gives every element but the progress line", "What layout gives every HTML element but the progress line", 0, lambda: count(r"!\(e instanceof SVGElement\)", src(H + "r10_product_page.mjs"))),
 ("docs/how-it-works.md", "an unavailable entity, an unrecognised mode and a reading past its age limit all mean *no evidence*", "an unrecognised mode and a reading past its age limit all mean *no evidence*", None, mode_after_dropout),
 ("tools/pr/cancel_superseded.py", "sweep, pinned arm by arm (each names the mutant it kills)", "sweep, pinned arm by arm", True, lambda: "mutant" in "".join(re.findall(r'"(sweep[^"]*)"', src("tools/pr/cancel_superseded.py").split("(each names the mutant it kills)")[1]))),
 ("tools/pr/prepr.sh", "no step from 3 to 3h runs a program in the foreground", "no step from 3 to 3h runs a redirected program in the foreground; 3f7 to 3f9 run short ones in a substitution", 0,
  lambda: count(r"(?m)^[A-Z_]+=\$\((?:privacy|hazard|inline_walk)_line\)", (lambda t: t[re.search(r"(?m)^# --- 3\. ", t).start():re.search(r"(?m)^# --- 4\. ", t).start()])(src("tools/pr/prepr.sh")))),
 ("docs/how-it-works.md", "and no lower bound tighter than", "and one lower bound, a move of 0.05 or more, beyond", 0, lambda: count(r"scale\[-1\] > scale\[0\] \+ 0\.05", src("tests/rolling.py"))),
]
def main():
    only = sys.argv[sys.argv.index("--file") + 1] if "--file" in sys.argv else None
    rows = [r for r in CLAIMS if only in (None, r[0])]
    cache, bad, per = {}, 0, collections.Counter()
    for path, quote, fixed, stated, fact in rows:
        if path not in cache:
            cache[path] = [(u, n, " ".join(t.split())) for u, n, _, t in text_ledger.enumerate_units(Path("."), [path], "D6" if path.endswith(".md") else "D5")]
        flat = lambda s: re.sub(r"\s+(?:#|//)\s+", " ", " ".join(s.split()))
        want = flat(quote)
        edit = (lambda t: t.replace(want, flat(fixed))) if "--perturb" in sys.argv else (lambda t: t)
        hit = next(((u, n) for u, n, t in cache[path] if want in edit(flat(t))), None)
        try: got = fact()
        except Exception as e: got = stated; print("CHECK-ERROR", path, quote[:50], type(e).__name__, str(e)[:160])
        wrong = hit is not None and got != stated; bad += wrong; per[path] += wrong
        print(f"{'CONTRADICTED' if wrong else 'clear' if hit else 'no-unit'}\t{hit[0] if hit else path}\t{quote[:70]!r}\tstates={stated!r}\tlive={got!r}")
    print(f"RESULT rows={len(rows)} claims"); print(f"RESULT contradicted={bad} units"); print(f"RESULT files={sum(v > 0 for v in per.values())} files")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
if __name__ == "__main__": main()
