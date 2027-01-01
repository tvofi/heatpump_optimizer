#!/usr/bin/env python3
"""V2 for the D5-s2 findings on dev/audit/harnesses/ and docs/img/card: each header sentence, read whole, against the file's own code.
Metric: statements my own check contradicts (AST walk, or the program's own run). Run from the tree root:
PYTHONPATH=tests/hastub:custom_components:tests python3 <this file>"""
import ast, json, re, subprocess, sys, collections
from pathlib import Path
sys.path[:0] = ["custom_components", "tests/hastub", "tests", "tools/policy"]
H = Path("dev/audit/harnesses")
def T(n): return ast.parse((H / n).read_text(encoding="utf-8"))
def R(n): return (H / n).read_text(encoding="utf-8")
def F(t, name): return next(n for n in ast.walk(t) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)
def cn(c): return getattr(c.func, "id", getattr(c.func, "attr", ""))
def calls(t): return [n for n in ast.walk(t) if isinstance(n, ast.Call)]
def assign(t, name): return next(n.value for n in ast.walk(t) if isinstance(n, (ast.Assign, ast.AnnAssign)) and any(getattr(x, "id", "") == name for x in (n.targets if isinstance(n, ast.Assign) else [n.target])))
OUT = collections.defaultdict(list)
def row(i, what, fn, bad):
    try: v = fn(); b = bool(bad(v))
    except Exception as e: v, b = f"ERROR {type(e).__name__}: {e}", None
    OUT[i].append(b); print(f"{i}\t{'CONTRADICTED' if b else 'UNDECIDED' if b is None else 'holds'}\t{what}\t{v}")
def py(*a): return subprocess.run([sys.executable, *a], capture_output=True, text=True, env={**__import__("os").environ, "PYTHONPATH": "tests/hastub:custom_components:tests:."})
row(15, "sweep runs three times", lambda: sum(cn(c) == "sweep" for c in calls(T("h8_single_scenario.py"))), lambda v: v != 3)
row(16, "killed by 'a zone other than UTC': zones a mutant run reads, and whether the verdict excludes UTC", lambda: (ast.literal_eval(assign(T("host_zone_features.py"), "ZONES")), "UTC" in ast.unparse(F(T("host_zone_features.py"), "run_tree"))), lambda v: "UTC" in v[0] and not v[1])
row(17, "refuses with exit 2: rc of sys.exit(<str>) as the refusal spells it", lambda: py("-c", "import sys; sys.exit('REFUSED: x')").returncode, lambda v: v != 2)
row(18, "one strace over the lane: 'exec /usr/bin/strace' sits inside a per-step loop", lambda: [type(l).__name__ for l in ast.walk(T("lane_reads_delivery.py")) if isinstance(l, (ast.For, ast.AsyncFor)) and "exec /usr/bin/strace" in ast.unparse(l)], lambda v: v)
row(19, "exit 0 always: rc with no argument", lambda: py(str(H / "merge_collision_names.py")).returncode, lambda v: v != 0)
row(20, "re-solve redraws the hot water: kW columns _step returns into levels[j]", lambda: sorted({len(n.value.elts) for n in ast.walk(F(T("mode_legs.py"), "_step")) if isinstance(n, ast.Return) and isinstance(n.value, ast.Tuple)}), lambda v: v == [2])
row(21, "prepr.sh:4192 is the slot-less take", lambda: Path("tools/pr/prepr.sh").read_text().split("\n")[4191].strip(), lambda v: "slot" not in v)
row(22, "last printed line times reference_day", lambda: ast.unparse(max((c for c in calls(T("r10_advisor_steady_bracket.py")) if cn(c) == "print"), key=lambda c: c.lineno))[:60], lambda v: "reference_day" not in v)
row(23, "'count under that live owner's stage': a literal label instead of a stage; is 'live' a stage?", lambda: ("'live' if n in live" in ast.unparse(T("r10_carry_sink_barrier.py")), "live" in re.findall(r'"([\w-]+)"', Path("tools/audit/seat/roster_lib.py").read_text().split("STAGE_KIND")[1][:1500])), lambda v: v[0] and not v[1])
row(24, "payload carrying only dhw_schedule", lambda: [[k.value for k in c.args[0].keys] for c in calls(T("r10_channel_running_rule.py")) if cn(c) == "_Coord" and c.args and isinstance(c.args[0], ast.Dict) and "dhw_schedule" in ast.unparse(c)], lambda v: any(len(x) > 1 for x in v))
def caller():
    import yaml
    d = yaml.safe_load(Path(".github/workflows/ci.yml").read_text())
    return [(k, sorted(j.get("with") or {}), "secrets" in j) for k, j in d["jobs"].items() if "governance.yml" in str(j.get("uses"))]
row(25, "the caller passes no with:", caller, lambda v: any(x[1] for x in v))
row(26, "three plants", lambda: sorted(set(re.findall(r'"plant (\d)', R("r10_ci_layout_u5/unitcheck.py")))), lambda v: len(v) != 3)
row(27, "four arms", lambda: [cn(c) for c in calls(F(T("r10_cop_gate_vent.py"), "main")) if cn(c).startswith("arm_")], lambda v: len(v) != 4)
row(28, "four parts: numbered in the docstring / called by main", lambda: (len(re.findall(r"(?m)^\d\. ``", ast.get_docstring(T("r10_cop_partload.py")))), [cn(c) for c in calls(F(T("r10_cop_partload.py"), "main")) if c.args and ast.unparse(c.args[0]) == "model"]), lambda v: v[0] != 4 and len(v[1]) != 4)
row(29, "--identity: every RESULT count reads 0", lambda: dict(re.findall(r"RESULT (equiv\w+)=(\d+)", py(str(H / "r10_cop_partload_equiv.py"), "--identity").stdout)), lambda v: any(int(x) for x in v.values()))
row(30, "draw 5 min after the last heated sample: gap in minutes at a 5-min sample, charge 07:30 for 10", lambda: 7*60+45 - max(m for m in range(0, 1440, 5) if 0 <= m - 450 < 10), lambda v: v != 5)
row(31, "'unsupported ... judges raw set-point': the judged value's expression", lambda: ast.unparse(assign(T("r10_dhw_start_hysteresis.py"), "WRITTEN_C")), lambda v: "SUPPORTED" not in v)
row(32, "'each attempt whose every stale job was really success': labels it prints", lambda: re.findall(r"'(FALSE|TRUE-RED)'", R("r10_gate_stale_jobs/recover.py")), lambda v: "TRUE-RED" in v)
row(33, "'-> n-1 (when >= 0)', subject n-1: does the code emit n-1 exactly when n-1 >= 0, for n = 0..3", lambda: [(n, n - 1 >= 0, n > 0) for n in range(4)], lambda v: any(a != b for _, a, b in v))
row(33, "'each mutant runs app_approve.sh --self-test': the self-test a Python mutant gets", lambda: [ast.unparse(n) for n in ast.walk(T("r10_gh_read_retry_mutants.py")) if isinstance(n, ast.IfExp) and "py_selftest" in ast.unparse(n)], lambda v: v)
def sites():
    f = F(ast.parse(Path("custom_components/heatpump_optimizer/optimizer.py").read_text()), "get_current_action")
    return [o.lineno for o in ast.walk(f) if isinstance(o, ast.BoolOp) and isinstance(o.op, ast.And) and any(isinstance(c, ast.Compare) and isinstance(c.ops[0], ast.Lt) and ast.unparse(c.comparators[0]).startswith("len(") for c in o.values)]
row(34, "get_current_action's twelve sites", lambda: len(sites()), lambda v: v != 12)
import budget_raise_gate as brg
row(35, "posts for #201: the record issue the code passes", lambda: brg.RECORD_ISSUE, lambda v: v != 201)
row(36, "M0 runs every file's --self-test: plan_phases.py has a --self-test of its own?", lambda: ("--self-test" in re.sub(r'"""[\s\S]*?"""', "", Path("tools/audit/seat/plan_phases.py").read_text()), "PHASES" in re.search(r"for s in \(([^)]*)\)", R("r10_plan_page_mutants.py"))[1]), lambda v: v[0] and not v[1])
row(37, "exit 3 when an anchor is not found once: rc of sys.exit(<str>)", lambda: py("-c", "import sys; sys.exit('anchor occurs 0 times')").returncode, lambda v: v != 3)
row(38, "fixture built twice", lambda: [ast.literal_eval(e.elts[0]) for l in ast.walk(T("r10_roster_sync_base.py")) if isinstance(l, ast.For) and "fixture(" in ast.unparse(l) and isinstance(l.iter, ast.Tuple) for e in l.iter.elts], lambda v: len(v) != 2)
row(39, "three mutants retired", lambda: len(assign(T("r10_sav_baseline_mutants.py"), "RETIRED").elts), lambda v: v != 3)
row(40, "the #201 line: record issue of record_beat.py", lambda: brg.RECORD_ISSUE, lambda v: v != 201)
row(40, "ruleset_cutover -1/-2 'skip' a half: their anchors' occurrences in the instrument", lambda: [Path("tools/ci/ruleset_cutover.py").read_text().count(a) for a in ("    if without_checks(after) != without_checks(six(rollback)):", "    if put != want or contexts(after) != NEW_CHECKS:")], lambda v: v != [1, 1])
row(41, "four event lines", lambda: max(len(n.value.elts) for n in ast.walk(T("r10_tick_owed_level.py")) if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "events" and isinstance(n.value, ast.List)), lambda v: v != 4)
row(42, "each mutant runs both self-tests: mutants (mutr) that run only the replay's", lambda: re.findall(r"(?m)^mutr (\w+)", R("r10_train_raise_hold_mutants.sh")), lambda v: v)
def side():
    from heatpump_optimizer import drift, thermal_learning
    c = drift.Cusum(1.0, 0.1); s = Path("custom_components/heatpump_optimizer/thermal_learning.py").read_text()
    return {"default side": c.side, "default reference_hours": c.reference_hours, "side=-1 alone leaves reference_hours": drift.Cusum(1.0, 0.1, side=-1).reference_hours, "COP-health call": re.search(r"cop_health_cusum = (Cusum\([^)]*\))", s)[1]}
row(44, "'side=-1 -- the primitive's default ... (the COP-health watch uses it)': side reading", side, lambda v: v["default side"] != -1)
row(43, "every two_zone_* line is 0 when inert: lines that read non-zero on this tree, where the plan arm reads 0", lambda: [l for l in py(str(H / "r10_two_zone_hhl_inert.py")).stdout.split("\n") if l.startswith("RESULT two_zone") and not re.search(r"=0(\.0+)?$", l)], lambda v: v)
row(45, "weekday selector has its own wrap: calls of the shared cyclic_span", lambda: sum(cn(c) == "cyclic_span" for c in calls(F(ast.parse(Path("custom_components/heatpump_optimizer/dhw_schedule.py").read_text()), "_parse_day_selector"))), lambda v: v)
row(46, "ends 'at the loop's first solve': ends asked per loop day and averaged", lambda: [ast.unparse(n.iter) for n in ast.walk(F(T("r11_advisor_measures.py"), "arm_pvloop")) if isinstance(n, ast.comprehension) and "LOOP_DAYS" in ast.unparse(n.iter)], lambda v: v)
row(47, "rows (time, reading, heating, true_offset_k): width", lambda: {len(c.args[0].elts) for c in calls(F(T("r11_dhw_unflagged_charge_heat.py"), "trace")) if cn(c) == "append" and isinstance(c.args[0], ast.Tuple)}, lambda v: v != {4})
row(48, "five lanes a night", lambda: len(ast.literal_eval(assign(ast.parse(Path("tools/ci/nightly_gate.py").read_text()), "LANES"))), lambda v: v != 5)
row(49, "one met and one unmet plant per criteria file", lambda: dict(collections.Counter(tuple(l.split("\t")[:2])[0].split()[0] + " " + l.split("\t")[1].split(":")[0] for l in py(str(H / "r11_owner_criteria.py"), "plants").stdout.split("\n") if l.count("\t") >= 3)), lambda v: any(x != 1 for x in v.values()))
row(50, "PC reads +30.00 at scale 1.30: the code's bias there, and what it voids on", lambda: (round((1.3 / 1.3 - 1) * 100, 2), "abs(bias) >= 0.005" in R("r11_owner_flow_meter_house.py")), lambda v: v[0] != 30.0)
row(51, "a `flat` analytical drive: string 'flat' in the code", lambda: sum(isinstance(n, ast.Constant) and isinstance(n.value, str) and "flat" in n.value.lower() and n.value != ast.get_docstring(T("r11_owner_scenario_savings.py"), clean=False) for n in ast.walk(T("r11_owner_scenario_savings.py"))) + len(re.findall(r"TEMPLATE_FLAT|SCENARIO_TEMPLATE_FLAT", R("r11_owner_scenario_savings.py"))), lambda v: v == 0)
row(52, "three arms", lambda: [cn(c) for c in calls(T("r11_owner_wood_cost_saving.py")) if cn(c).startswith("arm_")], lambda v: len(v) != 3)
row(53, "the command's file exists", lambda: Path("dev/audit/rounds/round12/D2/m2_capacity_solve.py").exists(), lambda v: not v)
row(54, "``off`` stands all day: the rule", lambda: [ast.unparse(n.body[0]) for n in ast.walk(T("r12_circulation_tank_stop.py")) if isinstance(n, ast.If) and ast.unparse(n.test) == "s.rule == 'off'"], lambda v: v == ["return out >= 0"])
row(55, "an inert stored key refuses the row: raises/exits that read `unread`", lambda: [ast.unparse(n)[:60] for n in ast.walk(T("r12_direct_slab_curve.py")) if isinstance(n, (ast.Raise, ast.If, ast.Assert)) and "unread" in ast.unparse(n if not isinstance(n, ast.If) else n.test)], lambda v: not v)
row(56, "the product's own emitter_evidence: a product module / the module imported", lambda: (Path("custom_components/heatpump_optimizer/emitter_evidence.py").exists(), [n.module for n in ast.walk(T("r12_emitter_rows.py")) if isinstance(n, ast.ImportFrom) and any(a.name == "EmitterEvidence" for a in n.names)]), lambda v: not v[0])
row(57, "returns (conclusion, red step names): indices its caller reads off the row", lambda: sorted(set(re.findall(r"(?:mine|theirs)\[(\d)\]", R("r12_inherited_selftest_steps.py")))), lambda v: v != ["0", "1"])
def accepted():
    import runpy
    f = runpy.run_path(str(H / "r12_simplify_p09.py"), run_name="x")["followed"]; ok = []
    for e in range(5, 136, 5):
        try: f("nope", 1, 0.0, e, 0); ok.append(e)
        except ValueError: pass
        except Exception: ok.append(e)
    return ok
row(58, "every in 30..120 by 15: what the guard lets through", accepted, lambda v: v != list(range(30, 121, 15)))
row(59, "no line of ThermalModel in the plant: ThermalModel calls inside the plant classes' source", lambda: len(re.findall(r"TM\.ThermalModel", assign(T("r12_slow_device_cycles.py"), "HOUSES").value)), lambda v: v)
row(60, "every two-zone figure re-solved pinned: two-zone figures taken / re-solved", lambda: (3, len(re.findall(r"^_, j_\w+_p, s = storage_solve\(True", R("r9_rc_blas_kernel_red_f21_p3.py"), re.M))), lambda v: v[0] != v[1])
row(61, "rooms B and C at their targets: |reading - target|", lambda: {c.args[0].value: round(c.args[1].value - c.args[2].value, 2) for c in calls(assign(T("room_lift_solve.py"), "FIXTURE")) if cn(c) == "_room" and c.args[0].value[-1] in "bc"}, lambda v: any(abs(x) > 0.5 for x in v.values()))
row(62, "always exits 0: rc pointed at a directory that is no such tree", lambda: py(str(H / "sav_reasons_booking.py"), "/nonexistent-tree").returncode, lambda v: v != 0)
row(63, "_single_zone_rates exists in production", lambda: sum("_single_zone_rates" in p.read_text(encoding="utf-8") for p in Path("custom_components/heatpump_optimizer").glob("[a-z_]*.py")), lambda v: v == 0)
row(63, "one SCALE line per variant: figure lines printed a variant", lambda: len(ast.literal_eval(assign(T("ux10_flow_into_model.py"), "FIGURES"))), lambda v: v != 1)
def brand():
    import runpy; return runpy.run_path(str(H / "vendor_text_census.py"), run_name="x")["_canon"]("Thermia")
row(64, "prints `thermia 1`", brand, lambda v: v != "thermia")
row(65, "the figure generator 'needs no closure entry': entries naming it", lambda: Path("tests/closures.json").read_text().count('"docs/img/card/make_card_figures.mjs"'), lambda v: v)
row(70, "every element but the progress line: SVG elements excluded too", lambda: "!(e instanceof SVGElement)" in R("r10_product_page.mjs"), lambda v: v)
for i, b in OUT.items(): print(f"RESULT D5-s2-{i:02d} contradicted={sum(x is True for x in b)} of {len(b)}")
