#!/usr/bin/env python3
"""Write REPORT.json and REPORT.md from the harnesses' own logs. Usage: build_report.py LOGDIR BRIEF"""
import json, re, sys
from pathlib import Path

HERE, LOG, BRIEF = Path(__file__).parent, Path(sys.argv[1]), Path(sys.argv[2])
B, S = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "dev/audit/rounds/round13/D5/s7"
R = lambda f: dict(re.findall(r"^RESULT ([\w-]+)=(\S+)", (LOG / f).read_text(), re.M))
tr, ba, le, su = R("truths.log"), R("battery.log"), R("ledger.log"), R("suite.log")
co, pe, sp, ns = R("truths_corrected.log"), R("suite_pert.log"), R("split.log"), R("ledger_nosuite.log")
chk, pl = R("check_m4.log"), R("check_m3.log")
truths = json.loads((LOG / "truths.json").read_text())
ENUM = f"python3 tools/audit/text_ledger.py {{}} --seat D5-s7 --repo $REPO --ref {B}"
PP = "PYTHONPATH=tests/hastub python3 "
MACH = "4-core Linux x86_64 cloud container, CPython 3.14.7"

text = BRIEF.read_text()
items = json.JSONDecoder().raw_decode(text[text.index('[{"id":"C1"'):])[0]
mine = {i["id"] for i in items if i["item"].startswith("tests/features.py:")} | {"C365", "C366"}
redis = lambda step: [{"item": i["id"], "state": "examined" if i["id"] in mine else "not_reached"} for i in items if i["step"] == step]


def ev(value, unit):
    return {"command": PP + f"{S}/truths.py", "harness_path": f"{S}/truths.py", "value": value, "unit": unit, "baseline_sha": B,
            "machine": MACH, "cpu_or_wall": "count", "contention_note": "a count; contention cannot move it", "tolerance": "exact",
            "load1": float(tr["load1"]), "thread_factor": float(tr["thread_factor"])}


def finding(n, step, title, claim, mech, value, unit, prop, dim, symbol, fix):
    return {"id": f"D5-s7-{n:02d}", "scope": "D5-s7", "step": step, "title": title, "severity": "low", "claim": claim, "mechanism": mech,
            "evidence": ev(value, unit), "instrumented_symbol": symbol,
            "perturbation": {"change": "truths.py --corrected: delete each row's false phrase from the source in memory", "expected_direction": "to_zero",
                             "observed_value": int(co["contradicted_comments" if dim == "D5" else "contradicted_strings"])},
            "metric_definition": "text units of tests/features.py whose stated fact the executed code contradicts, one per unit",
            "phenomenon_property": prop, "seam_rule": PP + f"{S}/truths.py",
            "null_control": {"command": PP + f"{S}/truths.py", "value": int(tr["null_contradicted"]), "note": "8 facts of the same kinds that the code confirms"},
            "reproduction_steps": ["from the export root, run the command", "read each FALSE line: the unit's line, its phrase, what the code answers"],
            "proposed_fix_scope": fix, "files": ["tests/features.py"], "expected_golden_drift": [], "stop_rule_class": "hygiene", "class_guess": "N-comment-style"}


n5, n6 = int(tr["contradicted_comments"]), int(tr["contradicted_strings"])
findings = [
    finding(1, "D5.M4", f"tests/features.py: {n5} comment and docstring units contradict the code (C1, C2)",
            f"{n5} of the {ba['units']} comment and docstring units of tests/features.py state a count, constant, name, location, direction or return value the code they sit on or name does not have.",
            "Code moved or changed and its comment did not: functions renamed (_simulate_step_two_zone, _substeps_and_loss), early_cutoff.py line numbers, counts of handlers and keys, docstrings listing other return values.",
            n5, "units", "Each comment or docstring of tests/features.py is true of the code it sits on, and each name or line it cites is there (C1, C2).", "D5",
            "tests/features.py units via tools/audit/text_ledger.py:units_of; each row's production symbol, e.g. heatpump_optimizer.store:_sanitize",
            "Correct or delete the false phrase in each listed unit; cite functions by name, never by line number. No executable line changes."),
    finding(2, "D5.M3", f"tests/features.py: {n6} check labels or messages state what the check or the code contradicts",
            f"{n6} R.check labels, messages or section titles of tests/features.py state a value or behaviour that the condition beside them or the production code contradicts.",
            "A passing check prints its label as the fact it proved, so a false label reads as verified; two (38310, 38374) compare one call with itself, since _baseline_dhw_economics takes no wood argument.",
            n6, "units", "Each R.check label and message states what its condition tests and what production does.", "D6",
            "tests/features.py labels via text_ledger.py:units_of; e.g. heatpump_optimizer.tariff:realised_peak, dhw_planner:DhwPlanner._baseline_dhw_economics",
            "Reword each label or message to what its condition tests; give the two refill-coil checks an arm that differs, or delete them."),
]
NF = [
    ("The suite passes at the baseline commit, but for one check that needs a .git the archive copy lacks (line 43316)", PP + f"{S}/suite_trace.py", f"checks_run={su['checks_run']} checks_failed={su['checks_failed']}"),
    ("known open D5-s7-01 still reproduces: _seed_store (2109, 2240) and q_slab_to_lower (29551) name nothing, and sentences run over 40 words", PP + f"{S}/battery.py --list", f"3 dead names; c5_units={ba['c5_units']} of {ba['units']}; with --split {sp['c5_units']}"),
    ("Check labels and messages: every other string inside a check belongs to one that ran and passed", PP + f"{S}/ledger.py --in DIR", f"true={le['m3_true']} false={le.get('m3_false')} unverifiable={le.get('m3_unverifiable', 0)} no-claim={le['m3_no-claim']}"),
    ("Seven old method names (_learn_measured_cop, _fold_internal_gains, _track_curve_comfort, _async_load_thermal_learning, _close_fabric_interval, _reanchor_heat_loss, _async_learn_interval) are not dead: tests/harness.py maps each to its new method", PP + f"{S}/battery.py --list", "none of the seven listed"),
    ("The six REV_* names near line 99707 resolve: dev/audit/harnesses/r11_honest_starts_runs_mutants.json, which the block cites, defines them", PP + f"{S}/battery.py --list", "none of the six listed"),
    ("The other names and paths battery.py lists are out-of-tree probes the unit says it cites, upstream Home Assistant symbols, or formula letters", PP + f"{S}/battery.py --list", f"c2_name_units={ba['c2_name_units']} c2_path_units={ba['c2_path_units']}, 3 kept as dead"),
    ("Facts of the same kinds, stated correctly, are not flagged", PP + f"{S}/truths.py", f"null_contradicted={tr['null_contradicted']} of 8"),
    ("The planted comment is refused as unrowed, so the M4 ledger skips no unit", ENUM.format("check --dim D5 LEDGER_M4.tsv --plant"), f"unrowed={chk['unrowed']} malformed={chk['malformed']} plant_refused={chk['plant_refused']}"),
]
cov = [
    {"step": "D5.M1", "enumerator": ENUM.format("outline"), "universe": 0, "examined": 0, "not_reached": [], "redispatched": redis("D5.M1"),
     "evidence": "The cell is tests/features.py; the enumerator prints nothing for it (exit 0). Every handed-over item concerns documents other seats hold."},
    {"step": "D5.M2", "enumerator": ENUM.format("outline"), "universe": 0, "examined": 0, "not_reached": [], "redispatched": redis("D5.M2"),
     "evidence": "As D5.M1: no document, heading or link row in the cell."},
    {"step": "D5.M3", "enumerator": ENUM.format("units --dim D6"), "universe": 9238, "examined": 9238, "not_reached": [], "redispatched": redis("D5.M3"),
     "evidence": f"The cell holds no document, so the universe is its string units. LEDGER_M3.tsv rows all: check labels and messages against the executed suite, the rest no-claim. rows={pl['rows']} unrowed={pl['unrowed']}. Handed-over items name documents or docstrings of files outside the cell."},
    {"step": "D5.M4", "enumerator": ENUM.format("units --dim D5"), "universe": 4452, "examined": 4452, "not_reached": [], "redispatched": redis("D5.M4"),
     "evidence": f"LEDGER_M4.tsv: true={le['m4_true']} false={le['m4_false']} unverifiable={le['m4_unverifiable']} no-claim={le['m4_no-claim']}. Each unit was read beside its code by a helper, its names and paths resolved and its sentences measured by battery.py. 'true' adds that the next check in its code ran and passed; it does not prove every clause. Known open D5-s7-01 met (C5, three dead names)."},
]
unfinished = [
    {"step": "D5.M4", "what": f"{le['m4_unverifiable']} units rowed unverifiable: history, past measurements or outside facts that nothing in the tree confirms."},
    {"step": "D5.M4", "what": "C3 (restatement) and C4 (history share) were judged by helpers' reading only, with no executed check, so neither gives a finding. Issue and pull-request numbers were not resolved: the seat reads no GitHub."},
    {"step": "D5.M4", "what": "A second, blind reading of six ranges (5,406 lines) found 5 contradicted units the first had missed, beside 4 both found; the first alone had found 1. Four of the 5 are docstrings misstating a return value, so every docstring's return shape was then swept, which added 1 more. Other kinds of miss were not swept: more false units of the kinds listed likely remain among those rowed true."},
    {"step": "D5.M4", "what": "Handed-over items naming files other than tests/features.py were not measured; they lie outside the cell. An item that names no file is counted there too, though its part inside tests/features.py is done."},
    {"step": "D5.M3", "what": "Handed-over items on docs/ and on docstrings of other files were not measured; they lie outside the cell."},
    {"step": "D5.M1", "what": "Handed-over items on reader paths through docs/ were not measured; the cell holds no document."},
]
P = "custom_components/heatpump_optimizer/"
X = "The audit export differs from the baseline commit here, so a seat measuring the export measures this edit: "
leads = [
    ("unknown", P + "defrost.py", "line 351", X + "`if f00 == f10 == f01 == f11:` has lost its fourth term. It fails 4 features.py checks (derate, humidity bucket)."),
    ("unknown", P + "comfort_band.py", "line 157", X + "the Finnish text swaps {tap} and {needed}."),
    ("unknown", P + "dhw_draws.py", "line 80", X + "the reset `self._open_charge_kwh = 0.0` is gone."),
    ("unknown", P + "silent_mode.py", "line 84", X + "the day is taken from start_time.weekday(), not step.weekday()."),
    ("unknown", P + "tank_memory.py", "line 233", X + "the assumed level is params.dhw_min_temp, not store.store_temp_for_tap(params.dhw_min_temp)."),
    ("unknown", P + "thermal_model.py", "ThermalParameters.__post_init__", "Its comment says the set_thermal_parameters service calls clamp() again after attribute writes; a grep of the package finds clamp() called only from __post_init__."),
    ("unknown", "tests/features.py", "_de_state_wood (38302), _de_coil_70 (38365)", "Test gap: both refill-coil checks compare _baseline_dhw_economics with itself. It takes no wood argument and the wood state built for it is never passed, so neither can fail."),
]
rep = {"dimension": "D5", "baseline_sha": B, "report_path": f"{S}/REPORT.md",
       "exposure": "Comments of tests/features.py cite earlier finding ids, and the task's list of known open D5 findings (titles only). Most of those titles name tests/features.py without the site, so a unit here may already be counted in D5-k1-34..37, D5-k2-3..20, D5-k3-123..178 or as the one false count of D5-s7-01.",
       "coverage": cov, "unfinished": unfinished, "findings": findings,
       "non_findings": [dict(zip(("claim", "command", "value"), x)) for x in NF],
       "harnesses": [f"{S}/{h}" for h in ("suite_trace.py", "battery.py", "truths.py", "ledger.py")],
       "leads": [dict(zip(("owner_seat", "file", "symbol", "what"), x)) for x in leads]}
(HERE / "REPORT.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n")

md = [f"# D5-s7, round 13: tests/features.py\n\nBaseline `{B}`. Cell: `tests/features.py` (105,150 lines), steps M1 to M4.\n",
      "## The export is not the baseline\n\nFive production files of the export differ from the baseline commit, one behavioural edit each (see Leads). "
      "`tests/features.py` is identical. The suite was therefore run on a `git archive` of the commit. "
      "The other harnesses ran in the export; none of their checks reads the five edited lines.\n",
      "## Method\n\n1. `suite_trace.py` runs the suite once and records each check, its outcome and the lines reached.\n"
      "2. `battery.py` resolves names and paths and measures sentence length for every comment unit.\n"
      "3. Forty helpers read the whole file beside the code and returned candidate contradictions. The seat judged each candidate and dropped those the code did not contradict.\n"
      "4. `truths.py` executes one check per surviving candidate.\n5. `ledger.py` rows every unit: `LEDGER_M4.tsv` and `LEDGER_M3.tsv`.\n\n"
      "To repeat: run 1 to 3 with `--out DIR` (the suite into `DIR/suite`), then `ledger.py --in DIR`.\n"]
md.append("## Findings\n")
for f, dim in zip(findings, ("D5", "D6")):
    md.append(f"### {f['id']} ({f['severity']}, {f['stop_rule_class']}): {f['title']}\n\n{f['claim']}\n\n{f['mechanism']}\n\n"
              f"Corrected phrases: {f['perturbation']['observed_value']}. Null control: {f['null_control']['value']} of 8.\n\n| line | phrase | what the code says |\n|---|---|---|")
    md += [f"| {t['line']} | {t['phrase'].replace('|', '/')} | {t['why'].replace('|', '/')[:160]} |" for t in sorted(truths, key=lambda t: t["line"]) if t["false"] and t["dim"] == dim]
    md.append("")
md.append("## Coverage\n\n| step | universe | examined | evidence |\n|---|---|---|---|")
md += [f"| {c['step']} | {c['universe']} | {c['examined']} | {c['evidence']} |" for c in cov]
md.append("\n## Non-findings\n")
md += [f"- {a}: `{c}`" for a, _b, c in NF]
md.append("\n## Unfinished\n")
md += [f"- {u['step']}: {u['what']}" for u in unfinished]
md.append("\n## Leads\n")
md += [f"- {a}, `{b}`, {c}: {d}" for a, b, c, d in leads]
md.append(f"\n## Harness numbers\n\n- Suite: {su['checks_run']} checks, {su['checks_failed']} failed, {su['wall_s']} s (provisional, thread_factor {su['thread_factor']}, load1 {su['load1']}).\n"
          f"- Suite perturbed (`plan_slots` returns nothing): {pe.get('checks_failed')} failed in {pe.get('checks_run')} checks, then exit {pe.get('exit_code')}. The unperturbed run's figures are the line above.\n"
          f"- Ledger without the suite's record: m4_true={ns.get('m4_true', 0)}.\n\n## Exposure\n\n{rep['exposure']}\n")
(HERE / "REPORT.md").write_text("\n".join(md))
print("findings", len(findings), "non_findings", len(NF))
