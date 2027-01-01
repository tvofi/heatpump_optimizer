"""Writes REPORT.md and REPORT.json from operation_read.txt (the official read) and out/*.txt (the harness outputs)."""
import json, re
H = "dev/audit/rounds/round13/D16/s1/"
SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
read = open(H + "operation_read.txt").read().splitlines()
tot = re.search(r"universe=(\d+) examined=(\d+) moved=(\d+) reached=(\d+)", read[-1])
U, X, MV, RC = map(int, tot.groups())
rows = [l.split("\t") for l in read if re.match(r"(write|hold) \S+:\d+ ", l)]
good = {r[0] for r in rows if len(r) > 2 and (r[2] == "moved" or r[2] == "reached")}
allc = list(dict.fromkeys(r[0] for r in rows))
assert len(allc) == U and len(good) == X, (len(allc), len(good))
left = {}
for c in allc:
    if c not in good:
        s, t = [x.strip() for x in c.split("|")]
        left.setdefault(s.replace("custom_components/heatpump_optimizer/", ""), []).append(t)
NOT = [f"{s} | {', '.join(t) if len(t) < 14 else 'all 14 states'}" for s, t in left.items()]


def out(n):
    return open(f"{H}out/{n}.txt").read()


def val(n, key):
    return re.search(rf"^RESULT {re.escape(key)}=(\S+)", out(n), re.M).group(1)


def ev(h, value, unit, kind="count"):
    f = h.split(".")[0]
    return dict(command=f"PYTHONPATH=tests/hastub python3 {H}{h}", harness_path=H + h, value=value, unit=unit, baseline_sha=SHA,
                machine="4-core Linux container, 15 GB", cpu_or_wall=kind, contention_note="count, not a timing; other harnesses of this seat ran beside it",
                tolerance="exact", load1=float(val(f, "load1")), thread_factor=float(val(f, "thread_factor")))


def num(s):
    return float(s)


PA = "custom_components/heatpump_optimizer/pump_arbiter.py"
F = [
 dict(id="D16-s1-01", step="D16.M2", severity="medium", stop_rule_class="bug", class_guess="N-mode-coupled-write",
  title="An idle step with no supply switch configured asks the pump to charge the tank",
  claim="On a plan-idle step, where no supply switch is configured and the mode left on the pump serves hot water, the arbiter writes the full configured tank set-point, so the pump's own thermostat charges a tank below it in an hour the plan booked 0 kW.",
  mechanism="_idle_row gates the tank only where supply_on(inp) is truthy (or a mode is written, or a block stands). With no switch configured supply_on is None, so the gate is skipped, although nothing then stops the pump: on a select with no heating-only mode the heating step before it had gated the tank, and the idle step opens it.",
  evidence=ev("idle_tank.py", num(val("idle_tank", "idle_asked_modbus_flow")), "min of 90 plan-idle min (Heat + DHW select); 60 on the five-mode select"),
  instrumented_symbol="heatpump_optimizer.pump_arbiter:_idle_row",
  perturbation=dict(change="_idle_row gates the tank also where supply_on is None and the mode read serves hot water (in memory, in the harness)", expected_direction="to_zero", observed_value=num(val("idle_tank", "perturbed_modbus_flow"))),
  metric_definition="Minutes of plan-idle steps on which the mode serves hot water and the written tank set-point is above the tank reading.",
  phenomenon_property="On a step the plan books at 0 kW in both schedules, no set-point the arbiter holds asks either circuit to start, whatever actuators the install has.",
  seam_rule="grep -n 'supply_on(' custom_components/heatpump_optimizer/*.py",
  null_control=dict(command=f"PYTHONPATH=tests/hastub python3 {H}idle_tank.py", value=num(val("idle_tank", "null_switch_on_modbus_flow")), note="a configured switch that reads on: 0 min; a tank at its set-point: 0 min"),
  proposed_fix_scope="_idle_row: treat an unconfigured supply switch as a pump that runs through the step. The module docstring's idle row and docs/configuration.md say the tank set-point is left as configured, so the row moves with it.",
  files=[PA], reproduction_steps=["Run idle_tank.py; read idle_asked_* and idle_opened_charge_after_heat_modbus_*"]),
 dict(id="D16-s1-02", step="D16.M2", severity="medium", stop_rule_class="bug", class_guess="N-unreleased-hold",
  title="A select with no combined mode is never handed back: the pump stays in hot water only",
  claim="Where the mode select offers Heating and hot water only but no Heating + DHW option, the baseline writes no mode, so after a hot-water step the house stays refused once the plan ends, goes stale or the cold-weather hot-water lease lapses.",
  mechanism="_mode_for(None) looks for the combined option only and returns None without it, so the last single duty stands; the same fallback serves a held disinfection cycle, which then never leaves Heating.",
  evidence=ev("single_duty.py", num(val("single_duty", "house_barred_stale")), "min of 180 after the plan went stale; also 180 of 180 past its end, 85 of 85 past the cold lease"),
  instrumented_symbol="heatpump_optimizer.pump_arbiter:_mode_for",
  perturbation=dict(change="_mode_for falls back to Heating for the baseline where the combined option is not offered (in memory)", expected_direction="to_zero", observed_value=num(val("single_duty", "perturbed_stale"))),
  metric_definition="Minutes the delivered mode refuses house heating after the arbiter has let the hot-water step go.",
  phenomenon_property="Every path that hands the pump back leaves the house able to heat on every set of options a select can offer, or says the install cannot be controlled.",
  seam_rule="grep -n 'MODE_HEAT_DHW' custom_components/heatpump_optimizer/*.py",
  null_control=dict(command=f"PYTHONPATH=tests/hastub python3 {H}single_duty.py", value=num(val("single_duty", "null_combined_stale")), note="the same run with Heating + DHW offered: 0 min in all three cases"),
  proposed_fix_scope="_mode_for's fallback for the baseline and for a held cycle; or refuse Control on such a select with a repair. How common such a select is was not measured.",
  files=[PA], reproduction_steps=["Run single_duty.py; read house_barred_* and disinfection_in_heating_only"]),
 dict(id="D16-s1-03", step="D16.M2", severity="medium", stop_rule_class="bug", class_guess="new",
  title="A space boost on a water set-point whose maximum is above 70 C leaves the plan's partial target",
  claim="With a space boost live over a partial step, a water set-point entity whose own maximum is above 70 C is held at the plan's partial target (45 C) instead of the top of its band, 10 K under a full-power step; at a maximum of 70 C the same boost writes 70 C.",
  mechanism="_boost_ceiling_c answers None above FLOW_HEAT_C_MAX, and _map_inputs reads that as no boost: level and ceiling both fall back to the plan step's. It resembles the known open D16-s1-03 (indoor unit); the seam and mechanism here are the water unit's ceiling rule.",
  evidence=ev("boost_top.py", num(val("boost_top", "boost_over_partial_max75")), "degC written under a boost at an entity maximum of 75", "n/a"),
  instrumented_symbol="heatpump_optimizer.pump_arbiter:_boost_ceiling_c",
  perturbation=dict(change="pump_arbiter.FLOW_HEAT_C_MAX = 90 (in memory)", expected_direction="up", observed_value=num(val("boost_top", "perturbed_over_partial_max75"))),
  metric_definition="The space water set-point delivered on a partial step with a space boost live, degC.",
  phenomenon_property="A live space boost writes a target no lower than a full-power plan step's, for every range a water set-point entity can state.",
  seam_rule="grep -n '_boost_ceiling_c\\|FLOW_HEAT_C_MAX' custom_components/heatpump_optimizer/*.py",
  null_control=dict(command=f"PYTHONPATH=tests/hastub python3 {H}boost_top.py", value=num(val("boost_top", "boost_over_partial_max70")), note="entity maximum 70: the boost writes the top"),
  proposed_fix_scope="_boost_ceiling_c / _map_inputs: above the offered maximum, map the boost to the band top under the heating ceiling. The function's docstring states the present fallback as intended.",
  files=[PA], reproduction_steps=["Run boost_top.py; compare boost_over_partial_max70 with _max71 and _max75"]),
 dict(id="D16-s1-04", step="D16.M1", severity="low", stop_rule_class="hygiene", class_guess="N-structure-blind",
  title="282 of the 1022 d16-writes cells can be witnessed by no run of product_reads.py",
  claim="product_reads.token_holds answers True for no pass state the launcher records in boost-partial, disinfection and upgrade, nor for a hold in unavailable, so those cells cannot count however they are driven; and writes the step tail makes under a live plan are filed as outside every pass.",
  mechanism="plan_state records the duty mode, the plan index and the coordinator's ordinal, not a boost, a held cycle or the store's origin; the pass is pump_arbiter.apply alone, while supply, frequency and curve writes run in the cycle's tail.",
  evidence=ev("ledger_ceiling.py", num(val("ledger_ceiling", "cells_no_run_can_witness")), "cells of 1022"),
  instrumented_symbol="tools/audit/product_reads.py:token_holds",
  perturbation=dict(change="token_holds answers True where it now answers None (in memory)", expected_direction="to_zero", observed_value=num(val("ledger_ceiling", "perturbed_cells_no_run_can_witness"))),
  metric_definition="Printed cells whose state token_holds confirms for none of the pass states launch() can record.",
  phenomenon_property="Every cell the enumerator prints is one a correct run can be graded on, or the enumerator does not print it.",
  seam_rule="python3 -I tools/audit/enumerate.py d16-writes --cells",
  proposed_fix_scope="Record the boost, the cycle hold and the store's origin per pass, and open a pass around the step tail; or cut the states from --cells.",
  files=["tools/audit/product_reads.py"]),
 dict(id="D16-s1-05", step="D16.M1", severity="low", stop_rule_class="bug", class_guess="N-structure-blind",
  title="product_reads.py records no hold of inputs.py or log_latch.py: harness imports both before the hook",
  claim="launch() imports tests/harness.py before it installs its import hook; that import loads heatpump_optimizer.inputs and log_latch, so their log_held is never patched and 42 hold cells read as never reached while the site runs.",
  mechanism="_Hook patches a module as it finishes executing; a module already in sys.modules is not executed again.",
  evidence=ev("recorder_order.py", num(val("recorder_order", "recorded_at_inputs")), f"holds recorded at inputs.py's site, of {val('recorder_order', 'calls_made_at_inputs')} made"),
  instrumented_symbol="tools/audit/product_reads.py:launch",
  perturbation=dict(change="launch() also patches modules already loaded when the hook goes in (a temp copy of tools/audit)", expected_direction="up", observed_value=num(val("recorder_order", "perturbed_recorded_at_inputs"))),
  metric_definition="log_held calls at inputs.py's hold site that the read's own record holds, over one run of ledger.py.",
  phenomenon_property="Every module in HOLD_MODULES is recorded, whatever the launcher imports first.",
  seam_rule="grep -n 'HOLD_MODULES\\|import harness\\|meta_path' tools/audit/product_reads.py",
  null_control=dict(command=f"PYTHONPATH=tests/hastub python3 {H}recorder_order.py", value=num(val("recorder_order", "null_recorded_at_store")), note="store.py, not loaded before the hook, is recorded"),
  proposed_fix_scope="Patch what sys.modules already holds after inserting the hook, or insert it before importing harness.",
  files=["tools/audit/product_reads.py"]),
]
for f in F:
    f["scope"] = "D16-s1"


def nf(claim, h, value):
    return dict(claim=claim, command=f"PYTHONPATH=tests/hastub python3 {H}{h}", value=value)


vm = {k: v for k, v in re.findall(r"^RESULT violations_(\w+)=(\d+ violations over \d+ cells)", out("value_matrix"), re.M)}
lc = {k: v for k, v in re.findall(r"^RESULT violations_(\w+)=(\d+ of \d+ runs)", out("lifecycle"), re.M)}
NF = [nf(f"state {s.replace('_', '-')}: the delivered command satisfies the brief's row on 3 set-point units x 3 selects x switch or none", "value_matrix.py", vm[s])
      for s in ("partial", "full", "min_cold_tank", "dhw_only", "both")]
NF.append(nf("a space boost over partial and over idle writes the water band top at an entity maximum of 60 C", "value_matrix.py", vm["boost_over_partial"]))
NF.append(nf("a water set-point does not fall as booked kW rises", "value_matrix.py", val("value_matrix", "water_not_monotone")))
NF += [nf(f"state {s.replace('_', ' ')}: no violation", "lifecycle.py " + H + "store_v12.0.0.json", lc[s]) for s in lc]
NF.append(nf("supply, compressor frequency, curve offset, MQTT displace and valve target equal the step's plan or action in six plan states", "writers.py", val("writers", "writer_violations") + " of 30"))
NF.append(nf("number set-points in degC and Fahrenheit and climate ones in degC, steps 0.1 to 5: every send is on the entity's step and range and within half a step of the plan", "units_grid.py", val("units_grid", "grid_violations") + " of 108"))
NF.append(nf("a cooling mode is returned to heating only on an install declared to have no cooling circuit", "units_grid.py", val("units_grid", "cooling_return_violations") + " of 6"))
NF.append(nf("persistent curve target is baseline plus the displace inside its band; the disinfection switch is released only where this integration turned it on; the space pump runs in heating steps", "slow_writers.py", val("slow_writers", "slow_writer_violations") + " of 21"))
NF.append(nf("known open D16-s1-02 still reproduces (tank 20 C, entity minimum 30)", "boost_top.py", val("boost_top", "known_open_02_gate_over_cold_tank") + " K over the tank"))
NF.append(nf("known open D16-s1-03: with the boost overlay cut into the action an indoor set-point is written max_temp, without it the plan's; the entity's own top is 30", "boost_top.py", f"{val('boost_top', 'known_open_03_indoor_overlay_True')} / {val('boost_top', 'known_open_03_indoor_overlay_False')} degC"))
NF.append(dict(claim="owed perturbations: P1 (selection one step late) and P2 (house-only step may heat the tank) turn the matrix red; the docstring alone moves nothing",
               command=f"PYTHONPATH=tests/hastub python3 {H}value_matrix.py --p1 | --p2 | --doc", value="violations in partial: " + " / ".join(re.search(r"violations_partial=(\d+)", out("value_matrix_" + a)).group(1) for a in ("p1", "p2", "doc"))))
NF.append(dict(claim="harness gap, not a defect: at 0 C outdoors with the switch off a frost hold switches the pump on in an idle step; writers.py uses 8 C", command=f"PYTHONPATH=tests/hastub python3 {H}writers.py", value="0 violations at 8 C"))
ENUM = "python3 -I tools/audit/enumerate.py d16-writes --cells"
base = (f"product_reads.py operation printed examined={X} moved={MV} reached={RC} (operation_read.txt). Only those cells are counted, by the round's ruling. "
        "The rest: 282 no run can witness (D16-s1-04), 42 the recorder is blind to (D16-s1-05), and sites that run outside pump_arbiter.apply; the first two overlap. "
        "survey.py asked 14 suite scripts for more witnesses and got one cell: tests/features.py and tests/features_plan.py passed the read's own 900 s limit and tests/setup_outcomes.py recorded no check, so those three are unsurveyed. ")
COV = [dict(step=s, enumerator=ENUM, universe=U, examined=X, not_reached=NOT, redispatched=[dict(item=c, state="not_reached")], evidence=base + e) for s, c, e in (
    ("D16.M1", "C1", "Every site is classed in REPORT.md, holds that gate no write included. The read names one unlisted call, coordinator.py:4574: weather.get_forecasts, a read the enumerator leaves out by READ_ONLY_DOMAINS, so no writer is missing."),
    ("D16.M2", "C2", "Beyond the ledger, value_matrix.py, lifecycle.py, writers.py, units_grid.py, slow_writers.py and boost_top.py drove all 14 states and graded the values; those cells stay not_reached. Met: D16-s1-02 and D16-s1-03 of the known list; D16-s1-04 of it is a release (M5/M6) and was not driven."))]
UNF = [dict(step=s, what=f"{U - X} of {U} cells have no witness product_reads.py accepts; listed by site in not_reached") for s in ("D16.M1", "D16.M2")]
UNF.append(dict(step="D16.M2", what="Not driven for value: whether a disinfection cycle is recorded complete only at its target, the hot-water circulation pump, climate set-points in Fahrenheit and water_heater ones"))
exp = "One helper counted the rows of dev/audit/rounds/round11/product-reads/operation.tsv (the seed ledger; none matched a printed cell, none was used). Known open findings were given in the task. No other earlier round, register or GitHub text was read."
hs = [H + x for x in ("idle_tank.py", "single_duty.py", "boost_top.py", "ledger_ceiling.py", "recorder_order.py", "value_matrix.py", "lifecycle.py", "writers.py", "units_grid.py", "slow_writers.py", "ledger.py", "make_ledger.py", "survey.py", "rig.py", "build_report.py")]
rep = dict(dimension="D16", baseline_sha=SHA, report_path=H + "REPORT.md", exposure=exp, coverage=COV, unfinished=UNF, findings=F, non_findings=NF, harnesses=hs, leads=[])
json.dump(rep, open(H + "REPORT.json", "w"), indent=1)
CLASS = [("Writers (10 sites)", "pump_arbiter.py:1497, 1899; inputs.py:856; pump_mode.py:384; coordinator.py:2488, 7755; heat_curve.py:287, 310; circulation.py:93. assistant_flow.py:141 is an AI task request, not a pump write"),
         ("Holds on a branch that withholds a write (6)", "pump_arbiter.py:547; coordinator.py:5235; heat_curve.py:451, 469, 603, 646"),
         ("Holds that decide a reading, a solve or the restore's bookkeeping (5)", "inputs.py:1272; coordinator.py:4743, 4759, 4801; off_restore.py:563"),
         ("Gates no write (52): a log latch only, set or cleared after the decision", "the other hold sites, in coordinator.py, disinfection.py, heat_curve.py, log_latch.py, off_restore.py, price_model.py, pump_arbiter.py, pump_mode.py, pv_forecast.py and store.py")]
md = [f"# D16-s1, round 13\n\nBaseline `{SHA}`. Scope: D16.M1 and D16.M2 over every cell of `{ENUM}`.\n",
      f"## Result\n\n{len(F)} findings, {len(NF)} non-findings. **{X} of {U} cells count as examined; {U - X} do not**, and both steps are reported unfinished.\n",
      "## Method\n\nThe real coordinator runs over `tests/harness.py`'s fake Home Assistant with a hand-built plan (`rig.py`). The oracle indexes the plan's arrays and reads the entities after the pass; it calls none of the arbiter's step selectors. The matrix is 3 set-point units x 3 mode selects x a supply switch or none.\n",
      "Finding ids restart at 01 this round. The known open list uses the same ids for other findings; the text says which is meant.\n", "## Findings\n"]
for f in F:
    e = f["evidence"]
    md.append(f"### {f['id']} ({f['severity']}, {f['stop_rule_class']}): {f['title']}\n\n{f['claim']}\n\n- Measured: **{e['value']}** {e['unit']}\n- Command: `{e['command']}`\n- Mechanism: {f['mechanism']}\n- Perturbation: {f['perturbation']['change']}: {f['perturbation']['observed_value']}\n"
              + (f"- Null control: {f['null_control']['value']} ({f['null_control']['note']})\n" if "null_control" in f else "") + f"- Property: {f['phenomenon_property']}\n- Seams: `{f['seam_rule']}`\n- Fix scope: {f['proposed_fix_scope']}\n")
md.append("## Non-findings\n\n| held | value | command |\n|---|---|---|")
md += [f"| {n['claim']} | {n['value']} | `{n['command'].replace('PYTHONPATH=tests/hastub python3 ' + H, '')}` |" for n in NF]
md.append("\n## The sites, classed (M1)\n\n| class | sites |\n|---|---|")
md += [f"| {a} | {b} |" for a, b in CLASS]
md.append("\n## Coverage\n\n" + base + "\n\nNot reached, by site:\n")
md += [f"- {x}" for x in NOT]
md.append("\n## Unfinished\n")
md += [f"- {u['step']}: {u['what']}" for u in UNF]
md.append(f"\n## Exposure\n\n{exp}\n\n## Harnesses\n")
md += [f"- `{x}`" for x in hs]
open(H + "REPORT.md", "w").write("\n".join(md) + "\n")
print("findings", len(F), "non_findings", len(NF), "examined", X, "of", U, "not_reached groups", len(NOT))
