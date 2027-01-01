"""Builds REPORT.json and REPORT.md of seat D0-s3 from results/ (no measurement of its own).
Command: python3 dev/audit/rounds/round13/D0/s3/build_report.py"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "results")
REL = "dev/audit/rounds/round13/D0/s3"; SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
rd = lambda f: [json.loads(l) for l in open(os.path.join(RES, f))] if os.path.exists(os.path.join(RES, f)) else []
txt = lambda f: open(os.path.join(RES, f)).read()
val = lambda f, k: float(re.search(rf"RESULT {k}=(-?[\d.]+)", txt(f))[1])
grid = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d0-grid"], capture_output=True, text=True, check=True).stdout.split()
inst = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d15-installs"], capture_output=True, text=True, check=True).stdout.strip().split("\n")
race, dec, loops = rd("race.jsonl"), rd("decomp.jsonl"), rd("loop.jsonl")
mine = [c for c in grid if c.split("/")[0] in ("summer_typical", "summer_negative", "shoulder", "flat")]
rc = {r["cell"] for r in race if "error" not in r}; dc = {r["cell"] for r in dec if "error" not in r}
gaps = txt("gap_cells.txt").split(); lc = {r["cell"] for r in loops if "error" not in r}
plain = {l.split("\t")[0] for l in txt("regret_oracle_plain.txt").split("\n") if "\tC_real=" in l}
orc = {r["cell"] for r in rd("oracle.jsonl") if "error" not in r} | plain
def groups(missing):
    """Cells not reached, by the enumerator's own plane (horizon, plant, topology, hot water)."""
    g = {}
    for c in missing:
        p = c.split("/"); g.setdefault("/".join(["*", "*"] + p[2:]), []).append(c)
    return [f"{k} ({len(v)} cells)" if len(v) > 1 else v[0] for k, v in sorted(g.items())]
def agg(rows, arm):
    v = [(r["arms"]["prod"]["realised"], r["arms"][arm]["realised"], r["cell"].split("/")[2 if r["cell"].startswith("coord") else 0]) for r in rows if "error" not in r and arm in r["arms"]]
    return len(v), sum(a for a, _, _ in v), sum(a - b for a, b, _ in v), sum(a - b for a, b, p in v if p == "flat")
say = lambda f, arm: "{} loops, production {:.1f} SEK, challenger saves {:+.2f} SEK, of it {:+.2f} in flat-price cells".format(*agg(rd(f), arm))
m6miss = [c for c in gaps if c not in lc]; m8miss = [c for c in grid if c not in orc]
two = {r["cell"] for r in rd("loop_2day_all.jsonl") if "error" not in r}; err = {r["cell"] for r in rd("loop_err.jsonl") if "error" not in r}
c10 = all(c in two and c in err for c in gaps)
st = lambda ok: "examined" if ok else "not_reached"
E_GRID = "python3 tools/audit/enumerate.py d0-grid"
ORA = subprocess.run([sys.executable, os.path.join(HERE, "oracle_sum.py")], capture_output=True, text=True).stdout
cov = [
 dict(step="D0.M4", enumerator=E_GRID + " | grep -E '^(summer_typical|summer_negative|shoulder|flat)/'", universe=len(mine), examined=sum(c in rc for c in mine), not_reached=groups([c for c in mine if c not in rc]),
      redispatched=[dict(item="C14", state=st(all(c in rc for c in mine)))], evidence="race.py, results/race.jsonl and race_summary.txt; the 24 coordinator captures (6 configurations x 4 prices) are raced beside the grid. Met the known-open D0-s3-02, which does not reproduce (non_findings)."),
 dict(step="D0.M5", enumerator=E_GRID + " | grep -E '^(summer_typical|summer_negative|shoulder|flat)/'", universe=len(mine), examined=sum(c in rc for c in mine), not_reached=groups([c for c in mine if c not in rc]),
      redispatched=[dict(item="C15", state=st(all(c in rc for c in mine)))], evidence="Every priced cell's null is the flat cell sharing its other five levels, raced by the same harness: 300 flat cells, 11 gaps, sum 3.13, max 0.55 %."),
 dict(step="D0.M6", enumerator=f"python3 {REL}/summarise.py gaps", universe=len(gaps), examined=len(gaps) - len(m6miss), not_reached=m6miss,
      redispatched=[dict(item=f"C{i}", state=st(f"coord/{c}" in lc)) for i, c in enumerate(("coord_two_zone/summer_negative", "coord_minimal/shoulder", "coord_dhw/shoulder", "coord_minimal/summer_negative", "coord_dhw/summer_negative", "coord_all_features/summer_typical", "coord_all_features/summer_negative", "coord_dhw/flat", "coord_all_features/flat"), 1)]
      + [dict(item="C10", state=st(c10)), dict(item="C11", state="examined"), dict(item="C16", state=st(not m6miss))],
      evidence="loop.py: results/loop.jsonl (24 h and 6 h cells and coordinators re-plan at 30 min, 48 h cells at 2 h), loop_2day.jsonl, loop_2day_all.jsonl, loop_err.jsonl. Money is scored on the executed day itself, not through the captured objective, so the valve-target limit C10 names does not enter. C11: the winning plan was executed for one interval on each of the 5 coordinator cells that show a gap now; 0 of 5 differ from production."),
 dict(step="D0.M7", enumerator=E_GRID, universe=len(grid), examined=sum(c in dc for c in grid), not_reached=groups([c for c in grid if c not in dc]),
      redispatched=[dict(item="C17", state=st(all(c in dc for c in grid)))], evidence="decomp.py, results/decomp.jsonl and decomp_summary.txt; the iteration and the single-step moves run on the cells that plan hot water, the terminal credit on all. D0-s3-01."),
 dict(step="D0.M8", enumerator=f"{E_GRID}; python3 tools/audit/enumerate.py d15-installs", universe=len(grid) + len(inst), examined=sum(c in orc for c in grid), not_reached=groups(m8miss) + inst,
      redispatched=[dict(item="C12", state="not_reached"), dict(item="C13", state="not_reached"), dict(item="C18", state=st(not m8miss))],
      evidence="regret_oracle.py grid --plane all on its 480 plain-plant cells (results/regret_oracle_plain.txt); oracle.py on the 1,920 cells of the plants it prints NO-READ for, with the same candidates and an admission rule that also holds the buffer and wood tanks. 214 of its 48 h rows were run by five helper boxes with this seat's code at 62c7c9bf5a8b (`measured_by` in results/oracle.jsonl); 121 further helper rows repeat cells this seat ran, and all agree exactly. |C_real - C_model| is 0 on the plain cells; for the other plants it was not measured, since with the forecast realised it is 0 by construction. The install-day needs the install's own hpo-debug bundle, which is not in the tree: regret_oracle.py installs reads 0 of 1."),
]
unfinished = [dict(step="D0.M8", what="C12, C13: the oracle for install-1 2026-10-14; `regret_oracle.py installs` prints 'not read: no --bundle for install-1' because the household's bundle is not tracked. Needs the bundle file, not more time.")]
if m8miss: unfinished.append(dict(step="D0.M8", what=f"The same-information oracle on {len(m8miss)} grid cells: " + "; ".join(groups(m8miss))))
if m6miss: unfinished.append(dict(step="D0.M6", what=f"Closed loops on {len(m6miss)} gap cells"))
if not c10: unfinished.append(dict(step="D0.M6", what=f"C10: 2-day loops done on {sum(c in two for c in gaps)} and 1.25 plant-error loops on {sum(c in err for c in gaps)} of {len(gaps)} closed-loop cells"))
s = lambda k: val("minrun.txt", k)
real = {k: float(re.search(rf"RESULT realised_{k}=(-?[\d.]+)", txt("loop_dhw_summary.txt"))[1]) for k in ("priced_r30", "flat_r30", "priced_r120", "flat_r120")}
cmd = f"PYTHONPATH=tests/hastub python3 {REL}/minrun.py"
finding = dict(id="D0-s3-01", scope="D0-s3", step="D0.M7", title="Hot-water repair stages leave redundant charging steps in the plan, some at the peak price", severity="low",
 claim=f"On the 29 priced price-by-weather cells at single-zone/dhw/plain/24h whose plan holds its requirement, moving single charging steps lowers the hot-water bill by {s('surplus_sek'):.2f} SEK/day ({s('surplus_share'):.1f} %) at an objective no higher and a tank held to the same tolerance; at flat prices the same moves save 0.",
 mechanism="The last stages of `_build_dhw_requirements` each add charge for a shortfall in turn: `_repair_dhw_floor` places a run-floor block, then `hold_to_the_hour` inside `ship_charges` adds a block at the missed step, and nothing afterwards takes back a step the later block made unnecessary. At winter_extreme/winter_mild the plan keeps 0.6 kW at step 68 (17:00, the peak price) beside the step 67 block that already holds the window. Re-planning every 30 min hides most of it.",
 evidence=dict(command=cmd, harness_path=f"{REL}/minrun.py", value=s("surplus_sek"), unit="SEK/day summed over 29 cells", baseline_sha=SHA, machine="4-core Linux cloud container, Python 3.14, OPENBLAS_CORETYPE=Haswell", cpu_or_wall="n/a",
               contention_note="Other runs of this seat shared the box; the number is a bill, not a timing", tolerance="+-3 %", load1=s("load1"), thread_factor=s("thread_factor")),
 instrumented_symbol="custom_components/heatpump_optimizer/dhw_planner.py:ship_charges",
 perturbation=dict(change=f"`{cmd} --prune`: where ship_charges returns, take back, dearest first, each charging step whose removal leaves no step further under its requirement", expected_direction="down", observed_value=val("minrun_prune.txt", "surplus_sek")),
 metric_definition="Hot-water bill of the shipped 24 h plan minus that of the same plan after admitted single-step moves, SEK/day",
 phenomenon_property="Every charging step of the shipped hot-water plan is needed: removing it alone puts some later step further under the plan's own requirement. Seams: each stage that adds charge after another stage has.",
 seam_rule="grep -nE '_plan_dhw_cheapest_first\\(|_apply_dhw_min_run\\(|_repair_dhw_floor|ship_charges\\(|hold_to_the_hour\\(|_apply_dhw_pins\\(' custom_components/heatpump_optimizer/dhw_planner.py custom_components/heatpump_optimizer/dhw_charges.py",
 null_control=dict(command=cmd, value=s("surplus_flat"), note=f"4 flat cells. Closed loop, one day, 14 priced and 2 flat cells (loop.py, arm `moved`): saves {real['priced_r30']:.2f} SEK of a 161 SEK bill at a 30 min re-plan and {real['priced_r120']:.2f} SEK at 2 h; flat {real['flat_r30']:.2f} and {real['flat_r120']:.2f}"),
 leave_one_out=dict(cells=29, min=s("surplus_min"), max=s("surplus_max"), drop_most_favourable=s("surplus_drop_best")),
 reproduction_steps=[cmd, cmd + " --prune", f"PYTHONPATH=tests/hastub python3 {REL}/loop.py --cells {REL}/results/dhw_loop_cells.txt --arms prod,moved --out <file>", f"python3 {REL}/dhwsum.py"],
 proposed_fix_scope="One pass after the last stage that adds charge, dearest step first, dropping a step whose removal leaves the requirement held to the planner's tolerance; whole charges where runs are planned.",
 files=["custom_components/heatpump_optimizer/dhw_planner.py", "custom_components/heatpump_optimizer/dhw_charges.py"], expected_golden_drift=["hot-water fixtures under tests/golden/, direction down in dhw_heating_cost"],
 stop_rule_class="bug", class_guess="new")
it = [r for r in dec if abs(r.get("iter_gain", 0)) > 1e-4]; ran = [r for r in dec if r.get("move") == "ran"]; br = [r for r in ran if r["breach"][0] > 0]
fl = lambda h, k: sum(r[k]["min_room"] < r[k]["floor"] - .05 for r in dec if r["cell"].endswith(h))
L = lambda *a: f"PYTHONPATH=tests/hastub python3 {REL}/loop.py " + " ".join(a)
nf = [
 dict(claim="The space solver is within 0.1 % of the best feasible challenger on all but 64 of 1,224 cells (59 grid, 5 coordinator)", command=f"PYTHONPATH=tests/hastub python3 {REL}/race.py", value="gap sum 13.56 objective units; 3 cells above 20 % (summer_negative/summer_cool/two-zone at 48 h), 1.8-2.0 units each, where the cheapest-hours starts at 0.5x-1.5x the shipped energy reach a basin production's starts miss. Cut to one start, the harness's gap on 20 cells goes 0.005 -> 0.349"),
 dict(claim="Those plan gaps are not realised: re-planning reaches the same money", command=L(f"--cells {REL}/results/gap_cells.txt"), value=say("loop.jsonl", "aug") + ". The three largest plan gaps over 2 days at 30 min: +0.00, +0.01, -0.01 SEK"),
 dict(claim="Nor on a house 25 % leakier than the model", command=L(f"--cells {REL}/results/gap_cells.txt", "--replan 120 --plant-error 1.25 --arms prod,aug"), value=say("loop_err.jsonl", "aug")),
 dict(claim="Nor over 2-day loops", command=L(f"--cells {REL}/results/gap_cells.txt", "--days 2 --replan 120 --arms prod,aug"), value=say("loop_2day_all.jsonl", "aug") if two else "not run"),
 dict(claim="known open D0-s3-02 does not reproduce in these cells: the all-off plan never beats the shipped one", command=f"PYTHONPATH=tests/hastub python3 {REL}/race.py", value="0 of 1,224 cells; `_lower_bound_start` is in the start set at the baseline"),
 dict(claim="One hot-water/space pass is enough", command=f"PYTHONPATH=tests/hastub python3 {REL}/decomp.py", value=f"repeating `_co_optimize` to its fixed point moves {len(it)} of {len(ran)} cells that plan hot water; in closed loop: " + say("loop_iter.jsonl", "iter")),
 dict(claim="The terminal credit does what its docstring says", command=f"PYTHONPATH=tests/hastub python3 {REL}/decomp.py", value=f"cells whose room ends up under its floor without -> with the credit: 24 h {fl('/24h', 'noterm')} -> {fl('/24h', 'term')}, 48 h {fl('/48h', 'noterm')} -> {fl('/48h', 'term')}, 6 h {fl('/6h', 'noterm')} -> {fl('/6h', 'term')} of 800 each; the coldest zone ends 0.97 K warmer at 24 h"),
 dict(claim="A plan that misses its own hot-water requirement still holds the delivery floor", command=f"PYTHONPATH=tests/hastub python3 {REL}/decomp.py", value=f"{len(br)} of {len(ran)} plans carry a priced shortfall (`dhw_breach_cost` > 0); the lowest in-window tank over all of them is {min(r['window_min'][0] for r in ran):.2f} degC against a 45 degC floor and 0.05 K tolerance"),
 dict(claim="Suspect refuted for D0-s3-01: raising weak steps to the run floor is not the main cause", command=cmd + " --no-raise", value=f"share of the hot-water bill {s('surplus_share'):.2f} % -> {val('minrun_noraise.txt', 'surplus_share'):.2f} % with no step raised by `_apply_dhw_min_run`"),
 dict(claim="Same-information regret is small and zero at flat prices", command=f"python3 -I tools/audit/regret_oracle.py grid --plane all --cells <plain cells>; PYTHONPATH=tests/hastub python3 {REL}/oracle.py; python3 {REL}/oracle_sum.py", value="; ".join(re.sub(r"\s+", " ", l) for l in ORA.split("\n") if l.startswith(("plant ", "price flat")))[:900]),
]
harn = [f"{REL}/{f}" for f in ("race.py", "loop.py", "decomp.py", "minrun.py", "oracle.py")]
rep = dict(dimension="D0", baseline_sha=SHA, report_path=f"{REL}/REPORT.md",
 exposure="dev/audit/rounds/round11/D0/s3/d0s3_lib.py (builders, copied and repaired) and dev/audit/config/bugclasses.json (class ids) name earlier findings by id; no earlier report was opened.",
 coverage=cov, unfinished=unfinished, findings=[finding], non_findings=nf, harnesses=harn, leads=[])
json.dump(rep, open(os.path.join(HERE, "REPORT.json"), "w"), indent=1)
md = ["# D0-s3, round 13: price optimality", "", f"Baseline `{SHA}`. One finding, {len(nf)} non-findings.", "", "## Method", "",
 "Every cell is solved by production's `HeatPumpOptimizer.optimize`, its calls captured at `_multi_start_minimize` and `_commit_runs`.", "",
 "- `race.py` (M4, M5) descends from structured, all-off and differential-evolution starts on the captured objective, commits each result as production does, and keeps only plans no further outside the comfort bounds.",
 "- `loop.py` (M6) follows the plan on the plant for one or two days. `realised` is the executed bill plus the refill price of heat the arm ends short of production.",
 "- `decomp.py` (M7) repeats the hot-water/space pass, moves single hot-water steps and switches the terminal credit off.",
 "- `minrun.py` is the finding's harness.", "- `tools/audit/regret_oracle.py` and `oracle.py` (M8) price the executed day against the cheapest admitted rearrangement of it. Five helper boxes ran 214 of the 1,920 `oracle.py` cells on the orchestrator's instruction; the 121 cells run on both sides agree exactly.", "",
 "The round 11 builder library did not run at this baseline: its patch lacked `free_batch`, and `optimize()` then publishes its fallback plan. The copy here passes it and refuses a solve with no captured call.", "", "## Finding", "", f"### D0-s3-01 ({finding['severity']}): {finding['title']}", "", finding["claim"], "", finding["mechanism"], "",
 "| arm | surplus, SEK/day over 29 priced cells |", "|---|---|", f"| production | {s('surplus_sek'):.2f} |", f"| `--prune` (perturbation) | {val('minrun_prune.txt', 'surplus_sek'):.2f} |", f"| flat null (4 cells) | {s('surplus_flat'):.2f} |", f"| production, best cell dropped | {s('surplus_drop_best'):.2f} |", "",
 finding["null_control"]["note"] + ". The saving falls on days in `shoulder` weather; of the seven priced `winter_mild` days none saves at 30 min and one at 2 h (0.22 SEK), because the redundant step lies past the next re-plan, which does not plan it. That bound is why the severity is low.", "", "Fix scope: " + finding["proposed_fix_scope"], "", "## Coverage", "", "| step | universe | examined | not reached |", "|---|---|---|---|"]
md += [f"| {c['step']} | {c['universe']} | {c['examined']} | {'; '.join(c['not_reached']) or 'none'} |" for c in cov]
md += ["", "Redispatched: " + ", ".join(f"{x['item']} {x['state']}" for c in cov for x in c["redispatched"]) + ".", "", "## Non-findings", ""] + [f"- {n['claim']}: {n['value']} (`{n['command']}`)" for n in nf]
md += ["", "## Unfinished", ""] + [f"- {u['step']}: {u['what']}" for u in unfinished] + ["", "## Harnesses", ""] + [f"- `{h}`" for h in harn] + ["", "`summarise.py`, `decomp_sum.py`, `dhwsum.py` and `oracle_sum.py` print the tables from `results/`; `d0s3_lib.py` holds the builders.", "", "## Exposure", "", rep["exposure"], ""]
open(os.path.join(HERE, "REPORT.md"), "w").write("\n".join(md))
for c in cov: print(c["step"], c["universe"], c["examined"], len(c["not_reached"]), [x["item"] + ":" + x["state"] for x in c["redispatched"]])
