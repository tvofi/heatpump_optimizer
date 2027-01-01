"""Builds REPORT.json from the recorded outputs beside it (no measurement here).

Command: python3 dev/audit/rounds/round13/D9/s3/build_report.py
"""
import json
import re
from pathlib import Path

H = Path(__file__).resolve().parent
R = "dev/audit/rounds/round13/D9/s3/"
SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
RUN = "PYTHONPATH=tests/hastub python3 " + R
MACHINE = "4-core Linux microVM, x86_64, BLAS threads 1"
read = lambda n: (H / n).read_text()  # noqa: E731


def load(name):
    return float(re.findall(r"RESULT load1=([\d.]+)", read(name))[-1])


def ev(cmd, harness, value, unit, kind, note, tol, out, tf=1.0):
    return {"command": RUN + cmd, "harness_path": R + harness, "value": value, "unit": unit,
            "baseline_sha": SHA, "machine": MACHINE, "cpu_or_wall": kind, "contention_note": note,
            "tolerance": tol, "load1": load(out), "thread_factor": tf}


findings = [
 {"id": "D9-s3-01", "scope": "D9-s3", "step": "D9.M2",
  "title": "The stress gate samples no N-zone, valve-hold or coil plant, so a 2x solve confined to one passes",
  "severity": "medium",
  "claim": "None of the 55 scenarios of tests/stress.py's sweep has zone groups, a schedulable valve or a DHW wood coil, so a change that doubles every solve on such a plant (2.000x the evaluations and simulate steps on 7 of 7 plants measured) moves none of the gate's work counts.",
  "mechanism": "sweep_combinations() is the population of every per-solve channel (work, simulate, kernel, calls, CPU). build_case varies season, two_zone, dhw, tariff, pv, cycling, building and four valve/hybrid plants, but passes no zone_groups, no mixing_valve_write_entity (its smart_write row has none, so can_schedule_store is False) and no dhw_wood_coil_enabled. The solve seams those shapes add (_with_group_continuation, the _multi_start_minimize inside it, the valve-hold re-solve, the pin-release re-solves, _self_priced_descent) execute 0 times in the sweep.",
  "evidence": ev("shape_2x.py", "shape_2x.py", 0, "sweep scenarios with zone groups (of 55)", "count",
                 "counts are load-immune", "exact", "shape_2x.out", 1.0002),
  "instrumented_symbol": "optimizer:HeatPumpOptimizer.optimize",
  "perturbation": {"change": "shape_2x.py --add: append one zone plant to stress.sweep_combinations()",
                   "expected_direction": "up", "observed_value": "sampled 0 -> 1, flags 0 -> 1"},
  "metric_definition": "Sweep scenarios whose optimizer has the plant shape, read off model.params as build_case constructs it; and the gate's verdicts under a 2x confined to that shape.",
  "phenomenon_property": "Every solve seam that production runs on a supported plant shape is executed by at least one scenario of the sweep the stress gate judges.",
  "seam_rule": RUN + "seam_2x.py  (lists every d9-solves line with its hits in the sweep; hits=0 are the seams)",
  "null_control": {"command": RUN + "shape_2x.py", "value": "two_zone (31 sampled): 4 of 4 solved scenarios flagged",
                   "note": "the same injection on a shape the sweep does sample fires; seam_2x.py --factor 1 fires nothing"},
  "leave_one_out": {"cells": 7, "min": 2.0, "max": 2.0, "drop_most_favourable": 2.0},
  "reproduction_steps": ["run shape_2x.py", "run shape_2x.py --add", "run seam_2x.py --out ... for the per-seam table", "run blind_plants.py for the per-seam 2x on the unsampled plants"],
  "proposed_fix_scope": "Add scenarios (zone plant with hot water, valve-hold plant, coil plant, pins that release) to sweep_combinations() with their budget rows, and a check that every solve seam the enumerator prints inside optimizer.py is executed by some scenario or named as exempt.",
  "files": ["tests/stress.py", "tests/stress_budgets.json", "custom_components/heatpump_optimizer/optimizer.py"],
  "expected_golden_drift": [], "stop_rule_class": "bug", "class_guess": "I1"},
 {"id": "D9-s3-02", "scope": "D9-s3", "step": "D9.M2",
  "title": "A 2x solve cost on every tariff, PV or cycling plant passes all of the stress gate's CPU channels",
  "severity": "low",
  "claim": "When every solve of the 8 capacity-tariff scenarios costs 1.92x its CPU outside the counted seams, none of the gate's per-solve verdicts fires: the sweep sum reads 1.34x against 1.414x, the median 1.01x and no scenario exceeds its own 3.0x budget; PV and cycling read the same.",
  "mechanism": "tests/stress.py says a slowdown confined to fewer than half the covered scenarios 'stays with the per-scenario channels'. Those are the counts, which a dearer but equal number of calls does not move, and SCENARIO_BUDGET_FACTOR = 3.0, which a 2x does not reach. The sum sees a family only above 41% of the sweep's CPU; tariff, PV and cycling hold about a third each.",
  "evidence": ev("family_cpu_2x.py", "family_cpu_2x.py", 0, "gate verdicts fired (tariff family at 2x CPU)", "cpu",
                 "provisional: true; retaken with nothing else running, two workers; family_cpu_2x_contended.out is the earlier loaded run, same verdicts for these families", "verdict count exact; ratios +-8 %", "family_cpu_2x.out", 1.0),
  "instrumented_symbol": "optimizer:HeatPumpOptimizer.optimize",
  "perturbation": {"change": "family_cpu_2x.py --factor 4 (the same burn, past SCENARIO_BUDGET_FACTOR)",
                   "expected_direction": "up", "observed_value": "@4X@"},
  "metric_definition": "Gate verdicts (work, simulate, kernel, scenario budget, ceiling, median, sweep sum) that fire when each solve of a scenario family costs 2x its CPU, others unchanged.",
  "phenomenon_property": "A solve that costs DETECTION_TARGET (2x) on every scenario carrying one feature fails the gate, whichever feature it is.",
  "seam_rule": RUN + "family_cpu_2x.py  (channels[family]=0 are the seams)",
  "null_control": {"command": RUN + "family_cpu_2x.py", "value": "none: 0 fired at sweep_sum 1.021; all: 3 fired at 2.021",
                   "note": "unchanged tree is quiet and a whole-sweep 2x is caught in the same run"},
  "reproduction_steps": ["run family_cpu_2x.py", "run family_cpu_2x.py --factor 4"],
  "proposed_fix_scope": "Judge solve_cpu_median per feature family as well as over the whole sweep (the baseline rows are already captured beside the run); correct the comment above SWEEP_SOLVE_CPU_FACTOR.",
  "files": ["tests/stress.py"], "expected_golden_drift": [], "stop_rule_class": "bug", "class_guess": "I1"},
 {"id": "D9-s3-03", "scope": "D9-s3", "step": "D9.M2",
  "title": "release_speed.py refuses the DHW-only replay house, so its own --plant-check can never pass",
  "severity": "low",
  "claim": "tools/replay/release_speed.py exits 2 with 'no solve was seen' on tests/replay/synthetic-dhw-only.json although 48 solves completed and were timed, so --plant-check, which replays only that house, always exits 2.",
  "mechanism": "child() treats zero scipy evaluations as zero solves (`if not solves or not evals[0]`). A house without space heating plans hot water by the DHW planner alone: 48 optimize() calls, 0 L-BFGS-B evaluations. judge() would also divide by that zero. CI runs only --self-test, on synthetic rows, so nothing reports it. The comparison it withholds is not flat: on this house v11.3.5 to the baseline is 119590 -> 149364 simulate_dhw_step calls (+24.9%) and 92.3 -> 108.9 reference solves of CPU.",
  "evidence": ev("release_dhw_house.py", "release_dhw_house.py", 1, "exit status with 48 solves completed and 0 evaluations", "count",
                 "counts are load-immune", "exact", "release_dhw_house.out"),
  "instrumented_symbol": "tools/replay/release_speed.py:child",
  "perturbation": {"change": "release_dhw_house.py --meter-steps: let the tool's evaluation counter also count the solve's simulate_dhw_step calls",
                   "expected_direction": "to_zero", "observed_value": 0},
  "metric_definition": "Exit status of release_speed.child on synthetic-dhw-only.json, beside the optimize() calls completed in the same replay.",
  "phenomenon_property": "The release comparison measures every fixture under tests/replay whose replay completes a solve.",
  "seam_rule": "for f in tests/replay/*.json; do python3 tools/replay/release_speed.py HEAD HEAD --fixture $f; echo $f $?; done",
  "null_control": {"command": "python3 tools/replay/release_speed.py v12.0.0 HEAD --rounds 3", "value": "install-away.json: measured, 48312 evaluations per replay",
                   "note": "the house with space heating is measured by the same code"},
  "reproduction_steps": ["python3 tools/replay/release_speed.py --plant-check; echo $?  (prints 2)", "run release_dhw_house.py", "run release_dhw_house.py --meter-steps"],
  "proposed_fix_scope": "Refuse only on no solves; meter the work by simulate steps as well as evaluations, and skip the evaluation ratio where both sides are 0.",
  "files": ["tools/replay/release_speed.py"], "expected_golden_drift": [], "stop_rule_class": "bug", "class_guess": "new"},
 {"id": "D9-s3-04", "scope": "D9-s3", "step": "D9.M2",
  "title": "The gate's summer/1z/space/valve row is stale: the solve costs 2.7x its record, so an unchanged tree can fail",
  "severity": "low",
  "claim": "The unmodified baseline solves summer/1z/space/valve at 4.23x the reference solve against a recorded 1.54x and a 4.62x budget, and exceeded that budget in 3 of 9 rounds; since v7.0.0 its kernel CPU per simulate step grew 5.3x.",
  "mechanism": "The row dates from 2026-10-01 (3d844990df). Each merge is compared with its own parent, and the only comparison with the record is SCENARIO_BUDGET_FACTOR = 3.0, so growth since the record is reported only when it reaches the budget. The solve now sits at 92% of it, where clock noise decides. In the end-to-end run (gate_zone2x.out) the row failed and three re-solves confirmed it at median 5.6x, on a change that cannot touch this plant. What made the kernel dearer was not traced; intermediate trees are in valve_budget_history.out.",
  "evidence": ev("valve_drift.py", "valve_drift.py", 5.339, "kernel CPU per simulate step, baseline over v7.0.0", "cpu",
                 "provisional: true; taken with nothing else running; the trees are solved back to back", "range 3.67..5.80 over 9 paired rounds", "valve_drift.out", 1.0),
  "instrumented_symbol": "thermal_model:ThermalModel.simulate_trajectory_batch",
  "perturbation": {"change": "valve_drift.py 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 (compare the baseline with itself)",
                   "expected_direction": "down", "observed_value": 0.951},
  "metric_definition": "Median paired ratio of kernel CPU per simulate step-equivalent, baseline over v7.0.0, on one stress scenario; and rounds over the row's recorded budget.",
  "phenomenon_property": "Every recorded budget row leaves an unchanged tree clear of its own limit, and growth since the record is reported before it reaches that limit.",
  "seam_rule": RUN + "valve_budget.py  (ratio against recorded, per valve and wood row)",
  "null_control": {"command": RUN + "valve_drift.py", "value": "summer/1z/space, the same plant without the valve: per_step 1.21, solve CPU 1.17, over budget 0 of 9",
                   "note": "wood-two-tank reads 1.32 per step and valve-direct-slab 0.72 in the same run"},
  "reproduction_steps": ["run valve_drift.py", "run valve_drift.py 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "run valve_budget.py"],
  "proposed_fix_scope": "Find what made the throttled one-zone kernel dearer per step and pay it back, or re-record the row with the reason; print rows whose ratio has drifted from the record by more than the per-merge factor.",
  "files": ["tests/stress_budgets.json", "tests/stress.py", "custom_components/heatpump_optimizer/thermal_model.py"],
  "expected_golden_drift": [], "stop_rule_class": "hygiene", "class_guess": "R9-ROW-STALE"},
]

rel = {t: read(f"release_speed_{t}.out") for t in ("v12.0.0", "v11.3.5")}


def verdict(tag):
    m = re.search(r"new/old time over reference ([\d.]+) \(null up to ([\d.]+)\); evals ([\d.]+) "
                  r"\(null up to ([\d.]+)\) -> (\w+)", rel[tag])
    return m.groups() if m else None


four = re.search(r"channels\[tariff\]=(\d+).*?fired=(\S+)", read("family_cpu_4x.out"))
findings[1]["perturbation"]["observed_value"] = f"tariff 0 -> {four[1]} ({four[2]}); the unchanged arm of that run read 1 (one noisy scenario_budget line), so ceiling and sweep_sum are the move"

non = [
 {"claim": "A 2x of the whole solve is caught in every scenario the sweep has: the doubled `_solve` at optimizer.py:4554 is flagged by work_drift_compare on 55 of 55",
  "command": RUN + "seam_2x.py", "value": "flagged=55 covered=55 replanned=0 work=2.000"},
 {"claim": "The doubled `_solve_space_only` / `_optimize_with_dhw` branches (optimizer.py:4547) are caught wherever they run",
  "command": RUN + "seam_2x.py", "value": "space 19 of 19, DHW 36 of 36 flagged"},
 {"claim": "Repeating a call below `_solve` is not a hidden 2x: the shared objective memo serves the repeat, so the work moves little and there is nothing for the gate to see",
  "command": RUN + "seam_2x.py", "value": "work_max 1.000 to 1.089 at the hot-water seams run by the sweep; up to 1.962 at the space-only seams (7 of 19 flagged at the 1.80x factor)"},
 {"claim": "A dearer solve across the whole sweep, or across the two-zone, one-zone, valve or building families, is caught",
  "command": RUN + "family_cpu_2x.py", "value": "all=3, two_zone=2, one_zone=1, valve_or_hybrid=1, building=1 verdicts fired (provisional). valve, building and one_zone rest on single scenarios read against the recorded table, so they depend on the host"},
 {"claim": "The AST rewrite itself moves no count (null of the seam harness)",
  "command": RUN + "seam_2x.py --factor 1 --arms optimizer.py:5361", "value": "work 1.000, flagged 0, covered 55"},
 {"claim": "The real house runs `_self_priced_descent`, which the sweep never does, but repeating it costs nothing (memo): only a dearer body there would go unseen",
  "command": RUN + "replay_seams.py --double '_self_priced_descent <-|optimizer.py:1857'", "value": "25 hits in 16 cycles, work 1.000, evals 1.000"},
]
for tag in rel:
    v = verdict(tag)
    if v:
        non.append({"claim": f"The baseline is {'no' if v[4] == 'green' else 'measurably'} dearer than {tag} on the real replayed house, beyond the command's own null",
                    "command": f"python3 tools/replay/release_speed.py {tag} HEAD --rounds 3",
                    "value": f"time {v[0]} (null {v[1]}), evals {v[2]} (null {v[3]}), {v[4]}; time provisional"})
non.append({"claim": "The baseline spends the same work as v12.0.0 on the DHW-only house",
            "command": RUN + "release_dhw_house.py v12.0.0 v11.3.5",
            "value": "149364 steps on both; solve over reference 108.9 against 108.8"})

e2e = H / "gate_zone2x.txt"
if e2e.exists():
    findings[0]["mechanism"] += " " + e2e.read_text().strip()

report = {
 "dimension": "D9", "baseline_sha": SHA, "report_path": R + "REPORT.md", "exposure": "",
 "coverage": [{"step": "D9.M2", "enumerator": "python3 tools/audit/enumerate.py d9-solves",
               "universe": 34, "examined": 34, "not_reached": [],
               "redispatched": [{"item": "C1", "state": "examined"}],
               "evidence": "seam_2x.out (34 of 34 seams: 18 run and doubled in the sweep, 16 never run by it), blind_plants.out, shape_2x.out, replay_seams.out; both replayed houses against v12.0.0 and v11.3.5. D9-s1-01 and D9-s1-02 are M1 and were not re-measured here."}],
 "unfinished": [], "findings": findings, "non_findings": non,
 "harnesses": [R + n for n in ("seam_2x.py", "blind_plants.py", "shape_2x.py", "family_cpu_2x.py", "replay_seams.py", "release_dhw_house.py", "valve_budget.py", "valve_drift.py")],
 "leads": [{"owner_seat": "D9-s1", "file": "custom_components/heatpump_optimizer/coordinator.py", "symbol": "HeatPumpOptimizerCoordinator._solve_record",
            "what": "Budget B1: replaying install-away.json spends 338 s of solve CPU over 16 cycles (25 solves, 48312 evaluations, release_speed.py), about 21 s a cycle on this host; at the assumed F = 5 that is about 106 Pi seconds against the 60 s budget."}],
}
(H / "REPORT.json").write_text(json.dumps(report, indent=1) + "\n")
print("written", len(findings), "findings", len(non), "non-findings")
