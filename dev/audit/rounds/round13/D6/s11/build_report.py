"""Writes REPORT.json and REPORT.md of D6-s11 from LEDGER.tsv and the evidence files (no measurement of its own)."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = "dev/audit/rounds/round13/D6/s11/"
SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; C = "custom_components/heatpump_optimizer/"
rows = [l.rstrip("\n").split("\t") for l in open(H + "/LEDGER.tsv", encoding="utf8")][1:]
text = {l.split("\t")[0]: l.rstrip("\n").split("\t")[3] for l in open(H + "/evidence/units.txt", encoding="utf8")}
by = {r[0]: r for r in rows}
open_ = [r[0] for r in rows if r[5] == "unverifiable"]
n = lambda v: sum(r[5] == v for r in rows)
fr = lambda f: [r for r in rows if r[5] == "false" and r[0].startswith(C + f + "#")]
run = open(H + "/evidence/probes_baseline.txt", encoding="utf8").read()
load = float(re.search(r"load1=([\d.]+)", run)[1]); tf = float(re.search(r"thread_factor=([\d.]+)", run)[1])
PC = "PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 " + R + "probes.py"
ENUM = "python3 tools/audit/text_ledger.py units --dim D6 --seat D6-s11 --repo $REPO --ref " + SHA
CHECK = "python3 tools/audit/text_ledger.py check --dim D6 " + R + "LEDGER.tsv --plant --seat D6-s11 --repo $REPO --ref " + SHA
val = lambda g: int(re.search(rf"RESULT {g}_contradicted=(\d+)", run)[1])


def finding(i, step, title, sev, claim, group, unit, symbol, pert, prop, rule, cls, files, fix, stop="hygiene", repro=()):
    return {"id": f"D6-s11-{i:02d}", "scope": "D6-s11", "step": step, "title": title, "severity": sev, "claim": claim,
            "evidence": {"command": PC, "harness_path": R + "probes.py", "value": val(group), "unit": unit, "baseline_sha": SHA, "machine": "cloud container, linux x86_64, 4 cpu",
                         "cpu_or_wall": "count", "contention_note": "a count; no timing", "tolerance": "0", "load1": load, "thread_factor": tf},
            "instrumented_symbol": symbol, "perturbation": {"change": pert, "expected_direction": "to_zero", "observed_value": 0},
            "metric_definition": "sentences of the file whose claim the driven production code contradicts, one probe per claim", "phenomenon_property": prop, "seam_rule": rule,
            "stop_rule_class": stop, "class_guess": cls, "files": files, "proposed_fix_scope": fix, "reproduction_steps": list(repro)}


PERT = PC + " --perturb patches the named production behaviour in memory (or sets the input the sentence describes), so the sentence holds"
nbf = fr("translations/nb.json")
F = [
 finding(1, "D6.M2", "wood_fuel.py: the wood advice gives the opposite reason for lighting and for skipping", "medium",
  "night_advice says 'cheap night and a low tank' for the night hour where the pump's heat costs most, and 'expensive next day and a full tank' when the next day is cheaper than wood.",
  "wood", "published reasons contradicted by the prices they were chosen on", "wood_fuel:night_advice", PERT + ": a flat night, and a dear next day",
  "the reason text published with an advice names the price condition the advice was chosen on", "grep -n '\"reason\": \"' " + C + "wood_fuel.py", "I5", [C + "wood_fuel.py"],
  "Correct the two reason strings in night_advice (or the selection, if the texts state the intent); keep the sensor attribute's key.", "bug",
  ("prices 0.5 all night and 3.0 at 20:00, wood 0.3 per kWh, tank 10 %: lights at 20:00, reason 'cheap night and a low tank'", "today 3.0, tomorrow 0.2, tank 90 %: action skip, reason 'expensive next day and a full tank'; with the prices swapped no advice is given")),
 finding(2, "D6.M2", "sensor.py: the total energy and total cost sensors name two attributes they never publish", "low",
  "The period text on all six lifetime accumulators says this_month_kwh / this_month_cost carry the current month; TotalEnergySensor and TotalCostSensor publish neither.",
  "sensor", "text on accumulators contradicted by their own attributes", "sensor:_AccumulatingSensor.extra_state_attributes", PERT + ": _ledger_line set on the two totals",
  "an attribute text names only attributes the same entity publishes", "grep -n '_ledger_line' " + C + "sensor.py", "I5", [C + "sensor.py"],
  "Publish the month on the totals, or name the attributes only where _ledger_line is set.", "bug"),
 finding(3, "D6.M2", "store.py: an unread store is said to stay blocked until a restart; any later read lifts it", "low",
  "_unread_text says nothing is saved over the stored file until a restart reads it; the next successful async_load, such as an entry reload's, clears the block and saves resume.",
  "store", "text contradicted by a save after a second read", "store:QuarantiningStore.async_load", PERT + ": the second read fails too",
  "the log text on a refused save names the event that lifts the refusal", "grep -n '_UNREAD' " + C + "store.py", "I5", [C + "store.py"],
  "Say 'until it is read again (a reload or a restart)'. Resembles D6-s11-12, which names the stored-field reasons, not this message."),
 finding(4, "D6.M2", f"nb.json: {val('nb')} statements in {len(nbf)} units that production contradicts when driven", "low",
  f"{val('nb')} statements of nb.json ({len(nbf)} ledger units with repeats and variants) do not hold: retries, combi store limits, the radiator share's 0 and 1, the wood credit, on/off detection, off and holiday windows, a 'permanent' band violation, the causes named for repeated solve failures, surplus heating against export, what repeated element use means and others.",
  "nb", "distinct statements of nb.json contradicted by driven production code", "disinfection:DisinfectionSwitch.turn_on, emitters:upper_heat_share, pump_arbiter:desired, dhw_charges:place_legionella_step and the others probes.py names", PERT,
  "a sentence of nb.json states what production does on every install level it is shown for", CHECK + "  (rows with verdict false)", "I5", [C + "translations/nb.json"],
  "Correct the Norwegian sentences, and the same sentences in en.json, strings.json and the other languages, from which all but one (the name of the Duty under way sensor) are translated. Resembles D6-s11-14 (fifty-four further statements of this file), whose list this seat did not see.",
  repro=("solve_failures notice: four runs without prices count 0 failures, four with a lost weather feed 0, four with a raising solver 4 and the notice", "solar_pv: flat import price 1.0; surplus heated with is 21.78 kWh at compensation 0, 7.29 at 1.0 and 0.00 at 3.0", "immersion feedback: element runs only in disinfection cycles every 3 days book 5 runs and a 2 K margin; every 7 days 3 runs and no margin"))]
short = lambda u: u.replace(C, "")
NF = [
 {"claim": "Every unit of the seat has one well-formed ledger row, and a planted sentence is refused (D6.M3)", "command": CHECK, "value": "rc 0, unrowed=0 orphan=0 malformed=0 plant_refused=1"},
 {"claim": "nb.json 'høyst seks tideler av en grad per uke' (learned heat curve) holds", "command": PC, "value": "check.curve_creeps_over_six_tenths: largest fall in any 7 days 0.600 K"},
 {"claim": "known open D6-s11-12 still reproduces", "command": PC, "value": "known.unreadable_day_counts_warn: stored ['bad', 2], loaded [0, 0], 0 warnings; the reasons now stand in store_schema.py"},
 {"claim": "The off-window sentence also fails on a whole solve", "command": PC, "value": "solve.solve_plans_a_cycle_between_off_windows: one step tagged legionella with no free stretch over 15 minutes"},
 {"claim": "nb.json on the comfort weight at 5, 10 and 20 holds", "command": "PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 " + R + "decide.py", "value": "mean drift falls at each step in all six cells; floor heating at 0 C: 0.338/0.195/0.118 K"},
 {"claim": "nb.json on the priced floor holds", "command": "PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 " + R + "decide.py", "value": "prices times 1 to 1000: no planned step under the daytime floor"},
 {"claim": "Every label key of nb.json exists in production, with en.json's figures and placeholders", "command": "PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 " + R + "ledger.py " + R + "evidence/units.txt", "value": "label_mismatch=0"},
 {"claim": "The production line each confirmed claim rests on is in the named file", "command": "PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 " + R + "ledger.py " + R + "evidence/units.txt", "value": f"anchor_gone=0, true={n('true')}"}]
task = open(os.path.expanduser("~/prompts/SEAT-D6-s11.md"), encoding="utf8").read()
items = re.findall(r'\{"id":"(C\d+)","step":"(D6\.M\d)","item":"((?:[^"\\]|\\.)*)"\}', task)
mine = ("sensor.py", "wood_fuel.py", "replay_doc.py", "tariff.py", "snapshots.py")


def state(x):
    if "nb.json#" in x:
        return "not_reached" if x in by and by[x][5] == "unverifiable" else "examined"
    return "examined" if any(x.startswith(C + m + " (") for m in mine) else "not_reached"


red = {s: [{"item": i, "state": state(x)} for i, t, x in items if t == s] for s in ("D6.M1", "D6.M2", "D6.M3")}
absent = [i for i, t, x in items if "nb.json#" in x and x not in by]
U = len(rows)
cov = [
 {"step": "D6.M1", "enumerator": ENUM, "universe": U, "examined": U, "not_reached": [], "redispatched": red["D6.M1"],
  "evidence": f"LEDGER.tsv rows every unit: {n('true')} true, {n('false')} false, {len(open_)} unverifiable, {n('-')} no-claim. Handed-over items in other seats' files are left to those seats."},
 {"step": "D6.M2", "enumerator": ENUM, "universe": U, "examined": U - len(open_), "not_reached": open_, "redispatched": red["D6.M2"],
  "evidence": f"probes.py drives production for every false claim; ledger.py re-executes the anchor of every true one. Not reached: claims no code in the tree decides (reason per row in LEDGER.tsv). Met again: D6-s11-11, D6-s11-12; D6-s11-14 resembles finding 04. The nb.json items {', '.join(absent)} name units the baseline no longer holds."},
 {"step": "D6.M3", "enumerator": ENUM, "universe": U, "examined": U, "not_reached": [], "redispatched": red["D6.M3"], "evidence": "evidence/check.txt: rc 0, unrowed=0, plant_refused=1."}]
why = {}
for r in rows:
    if r[5] == "unverifiable":
        why.setdefault(r[6], []).append(short(r[0]).split("#")[-1])
unf = [{"step": "D6.M2", "what": f"{len(ids)} unit(s) ({', '.join(ids[:6])}): {w}."} for w, ids in why.items()]
unf += [{"step": "D6.M2", "what": "How far the true rows reach: helpers chose the deciding line of most of them and ledger.py confirms that it is there, which is not a run of the behaviour. I re-read 70 drawn at random: none was wrong, and in about 15 the line decides only part of the sentence."},
        {"step": "D6.M1", "what": "Handed-over items outside this seat's cells were not measured: they belong to the seats that hold those files."}]
LE = [{"owner_seat": o, "file": C + f, "symbol": "the sentences of probes.py's nb group except setup_check_reason.duty_not_known", "what": "The sentences finding D6-s11-04 refutes in nb.json stand in this file too; check each against the same probe."}
      for o, f in (("D6-s3", "translations/en.json"), ("D6-s2", "strings.json"), ("D6-s8", "translations/sv.json"), ("D6-s6", "translations/de.json"), ("D6-s9", "translations/da.json"), ("D6-s10", "translations/fi.json"))]
LE.append({"owner_seat": "D6-s3", "file": C + "translations/en.json", "symbol": "options.error.freq_control_needs_modulating", "what": "It sends the user to 'House and heating system', a page name no menu has; the field is on Thermal model (expert) under Heating system & building."})
EXP = "Two sessions; the second took the 43 units the first left open. Read no docs, opened no GitHub page and read no earlier round. The task text listed the known-open findings. Helper agents proposed the deciding line of each claim; every refutation was driven here. General facts were looked up by web search, whose results also listed pull requests of this repository (titles and a search engine's extract, not opened or used); tags v5.1.6 and v5.1.7 were read for one sentence about them."
rep = {"dimension": "D6", "baseline_sha": SHA, "report_path": R + "REPORT.md", "exposure": EXP, "coverage": cov, "unfinished": unf, "findings": F, "non_findings": NF,
       "harnesses": [R + "probes.py", R + "ledger.py", R + "decide.py"], "leads": LE}
props = json.load(open("dev/audit/config/finding.schema.json"))["properties"]
rep = {k: v for k, v in rep.items() if k in props}
json.dump(rep, open(H + "/REPORT.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
md = [f"# D6-s11, audit round 13\n\nBaseline {SHA}. Scope: translations/nb.json and the modules q, r, s, t[a-n], u to z.\n\n## Method\n",
      "- D6.M1: the enumerator prints 4182 units; `LEDGER.tsv` rows each.\n- D6.M2: each nb.json sentence was compared with its English source and with the deciding production code. `probes.py` drives production for each sentence found false; `ledger.py` re-executes every anchor and label check.\n- D6.M3: `text_ledger.py check --plant` exits 0.\n",
      "\n## Findings\n"]
for f in F:
    md.append(f"\n### {f['id']} ({f['severity']}): {f['title']}\n\n{f['claim']}\n\n- Command: `{f['evidence']['command']}`\n- Value: {f['evidence']['value']} {f['evidence']['unit']}; with `--perturb`: 0\n- Fix: {f['proposed_fix_scope']}\n")
    md += [f"- {s}\n" for s in f["reproduction_steps"]]
    for r in (nbf if f["id"].endswith("04") else []):
        md.append(f"- `{short(r[0])}`: \"{text[r[0]][:200]}\" In the code: {r[6]}. Probe: `{r[3]}`\n")
md.append("\n## Non-findings\n\n" + "".join(f"- {x['claim']}. {x['value']}. `{x['command']}`\n" for x in NF))
md.append("\n## Harnesses\n\n- `probes.py` (baseline and `--perturb` output under `evidence/`)\n- `ledger.py` (writes `LEDGER.tsv`)\n- `decide.py` (solves and model steps, `evidence/decide.txt`)\n- `build_report.py` writes this file and REPORT.json\n")
md.append("\n## Not finished\n\n" + "".join(f"- {x['step']}: {x['what']}\n" for x in unf) + f"\n## Exposure\n\n{EXP}\n\n## Leads\n\n" + "".join(f"- {l['owner_seat']}, {l['file']}, {l['symbol']}: {l['what']}\n" for l in LE))
open(H + "/REPORT.md", "w", encoding="utf8").write("".join(md))
print(len(F), "findings", len(NF), "non-findings", "not reached", len(open_), "title lengths", [len(f["title"]) for f in F], {k: sum(i["state"] == "examined" for i in v) for k, v in red.items()})
