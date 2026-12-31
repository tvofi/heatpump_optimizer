"""Assemble REPORT.json and REPORT.md from the ledgers, c1_counts.txt and the harness results. No measurement here."""
import json, pathlib, re, collections, sys
H = pathlib.Path(__file__).resolve().parent; RD = "dev/audit/rounds/round13/D5/s3"; SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
PK = "custom_components/heatpump_optimizer/"; PY = "PYTHONPATH=tests/hastub python3 "
EN = f"python3 tools/audit/text_ledger.py %s --seat D5-s3 --repo $REPO --ref {SHA}"
extra = json.loads((H / "notes.json").read_text())
led = {}
for s in ("m3", "m4"):
    led[s] = [dict(zip(("unit", "line", "kind", "command", "result", "verdict", "truth"), l.split("\t"))) for l in (H / f"ledger_{s}.tsv").read_text().splitlines()[1:]]
cnt = {(m[1].lower(), m[2]): int(m[3]) for m in re.finditer(r"\[(M\d):(\S+)\]=(\d+)", (H / "c1_counts.txt").read_text())}
def ev(cmd, h, v, unit): return {"command": cmd, "harness_path": f"{RD}/{h}", "value": v, "unit": unit, "baseline_sha": SHA, "machine": "4-core Linux cloud box, Python venv-ci", "cpu_or_wall": "count", "contention_note": "a count; load does not move it", "tolerance": "0", "load1": 1.2, "thread_factor": 1.0}
F = []
def add(**k): F.append({"id": f"D5-s3-{len(F)+1:02}", "scope": "D5-s3", **k})
add(step="D5.M3", title="Finnish combi-store note swaps the tap and tank temperatures", severity="medium",
    claim="The Finnish COMBI_STORE_NOTE tells the user the tap gets {needed} °C and that the setting needs {tap} °C in the tank; the other five languages have the two figures the right way round.",
    mechanism="comfort_band.py:157 places {needed} after 'hanaan noin' (at the tap) and {tap} after 'vaatii varaajaan' (needs in the tank); combi_store_text fills tap from store.tap_temp_for_store and needed from store.store_temp_for_tap, so a Finnish reader sees a tap hotter than the tank that feeds it.",
    evidence=ev(PY + f"{RD}/fi_note.py", "fi_note.py", 1, "of 6 languages"), instrumented_symbol="custom_components.heatpump_optimizer.comfort_band:COMBI_STORE_NOTE",
    perturbation={"change": "fi_note.py --fix: swap the two placeholders of the fi template in memory", "expected_direction": "to_zero", "observed_value": 0},
    metric_definition="languages whose rendered note gives the tank figure before the tap figure", phenomenon_property="Every language's template puts each named figure in the sentence that names it.",
    seam_rule=PY + f"{RD}/fi_note.py", stop_rule_class="bug", class_guess="new", files=[PK + "comfort_band.py"], proposed_fix_scope="Swap {needed} and {tap} in COMBI_STORE_NOTE['fi']; pin the figure order of all six templates in a test.")
def c1(step, fn, n):
    rows = [r for r in led[step] if r["verdict"] == "false" and r["unit"].split("#")[0].endswith("/" + fn)]
    assert len(rows) == n, (step, fn, n, len(rows))
    path = rows[0]["unit"].split("#")[0]; tot = sum(r["unit"].startswith(path + "#") for r in led[step]); what = "strings" if step == "m3" else "comment units"
    first = rows[0]
    if step == "m3" and fn == "comfort_band.py": return
    add(step="D5." + step.upper(), title=f"{fn}: {n} of {tot} {what} {'contradicts' if n == 1 else 'contradict'} the code (C1)", severity="low",
        claim=f"In {fn}, {n} of {tot} {what} state{'s' if n == 1 else ''} something the code does not do; first: line {first['line']}: {first['truth'][:260]}",
        mechanism="; ".join(f"line {r['line']} (#{r['unit'].split('#')[1]}): {r['truth'][:230]}" for r in rows),
        evidence=ev(PY + f"{RD}/c1_false.py --file /{fn}", "c1_false.py", n, "units"), instrumented_symbol=(f"custom_components.heatpump_optimizer.{fn[:-3]}" if path.startswith(PK) else "tests.features_inputs") + ":" + "module (each unit's own symbol is in its check)",
        perturbation={"change": f"c1_false.py --file /{fn} --fix {fn}: reword the contradicted units in memory (correcting the code instead also lowers it, through D5_ROOT)", "expected_direction": "to_zero", "observed_value": 0},
        metric_definition=f"{what} of {fn} still present whose claim, evaluated on the code, is False", phenomenon_property="Every comment, docstring and string is true of the code it sits on (D5-criteria C1).",
        seam_rule=PY + f"{RD}/c1_false.py --file /{fn}", stop_rule_class="hygiene", class_guess="N-comment-style" if step == "m4" else "N-copy-style", files=[path],
        proposed_fix_scope=f"Correct the {n} {what} listed in ledger_{step}.tsv against the code" + ("; no behaviour change." if step == "m4" else "."))
for (s, fn), n in sorted(cnt.items(), key=lambda x: (x[0][0], x[0][1])): c1(s, fn, n)
add(step="D5.M4", title="Three comments cite working notes that are not in the tree (C2)", severity="low",
    claim="accuracy.py:892 and :960 send the reader to BLOCKED.md and const.py:1798 to BODY.md; the tree holds neither file.", mechanism="Both were notes of a hand-off branch; the comment gives no other place for the departure or the table it cites.",
    evidence=ev(PY + f"{RD}/mech.py", "mech.py", 3, "units"), instrumented_symbol="custom_components.heatpump_optimizer.accuracy:ScaleProbe",
    perturbation={"change": "mech.py --plant: one more comment naming an absent .md, in memory", "expected_direction": "up", "observed_value": 4}, metric_definition="comment units naming a .md file the tree does not hold (RESULT c2_absent_notes)",
    phenomenon_property="Every document a comment names exists in the tree (D5-criteria C2).", seam_rule=PY + f"{RD}/mech.py", stop_rule_class="hygiene", class_guess="N-comment-style", files=[PK + "accuracy.py", PK + "const.py"], proposed_fix_scope="State the departure or the table's figure in the comment, or cite a tracked document.")
add(step="D5.M4", title="config_flow.py:188 comment holds history alone (C4)", severity="low", claim="The unit '# Added in v2.8.0' at config_flow.py:188 states only when the code came, no reason or constraint.", mechanism="Deleting it loses no reason (D5-criteria C4).",
    evidence=ev(PY + f"{RD}/c3c4.py", "c3c4.py", 1, "units"), instrumented_symbol="custom_components.heatpump_optimizer.config_flow:module", perturbation={"change": "c3c4.py --plant: one more such comment, in memory", "expected_direction": "up", "observed_value": 2},
    metric_definition="comment units that say only in which version something was added or moved (RESULT c4_history_only)", phenomenon_property="No comment is history alone (D5-criteria C4).", seam_rule=PY + f"{RD}/c3c4.py", stop_rule_class="hygiene", class_guess="N-comment-style", files=[PK + "config_flow.py"], proposed_fix_scope="Delete the comment.")
seat = json.loads(re.search(r'\[\{"id":"C1".*?\}\](?=\. Answer)', pathlib.Path(sys.argv[1]).read_text(), re.S)[0])
MINE = {"D5.M1": {"C383"}, "D5.M2": {"C384"}, "D5.M3": {"C4", "C6", "C7", "C8", "C385"}, "D5.M4": {f"C{i}" for i in range(233, 272)} | {"C344", "C386"}}
def cov(step, en, u, evd): return {"step": step, "enumerator": en, "universe": u, "examined": u, "not_reached": [], "redispatched": [{"item": r["id"], "state": "examined" if r["id"] in MINE[step] else "not_reached"} for r in seat if r["step"] == step], "evidence": evd}
def v(s): c = collections.Counter(r["verdict"] for r in led[s]); return f"{c['true']} true, {c['false']} false, {c['unverifiable']} unverifiable, {c['-']} no-claim"
OUT = " A redispatched item marked not_reached names files or documents in another seat's cells, or no file at all."
C = [cov("D5.M1", EN % "outline", 0, "The enumerator prints no line: the cells hold no document. C383 is examined as far as it is this seat's (s3), and that part is empty." + OUT),
     cov("D5.M2", EN % "outline", 0, "The enumerator prints no line: the cells hold no heading and no link. C384's s3 part is empty."),
     cov("D5.M3", EN % "units --dim D6", len(led["m3"]), f"ledger_m3.tsv: {v('m3')}; text_ledger.py check --dim D6 --plant: unrowed 0, orphan 0, malformed 0, plant_refused 1. C4, C6, C7, C8 and C385 are examined inside these cells: every docstring is a row of ledger_m4.tsv with its own check." + OUT),
     cov("D5.M4", EN % "units --dim D5", len(led["m4"]), f"ledger_m4.tsv: {v('m4')}; text_ledger.py check --dim D5 --plant: unrowed 0, orphan 0, malformed 0, plant_refused 1. Known open D5-s3-03 met: 292 units over 40 words. {extra['blind']}" + OUT)]
rep = {"dimension": "D5", "baseline_sha": SHA, "report_path": f"{RD}/REPORT.md", "exposure": extra["exposure"], "coverage": C, "unfinished": extra["unfinished"], "findings": F, "non_findings": extra["non_findings"],
       "harnesses": [f"{RD}/{h}" for h in ("ns.py", "run_checks.py", "c1_false.py", "fi_note.py", "mech.py", "c3c4.py", "build_ledger.py", "build_report.py")], "leads": extra["leads"]}
(H / "REPORT.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n")
md = [f"# D5-s3, audit round 13\n\nBaseline {SHA}. Cells: 72 files (production modules `_` to `i`, `tests/features_inputs.py`).\n\n## Method\n\n{extra['method']}\n\n## Coverage\n\n| step | universe | examined |\n|---|---|---|"]
md += [f"| {c['step']} | {c['universe']} | {c['examined']} |" for c in C]
md += [f"\n{c['step']}: {c['evidence']}" for c in C] + [f"\n## Findings ({len(F)})\n"]
for f in F: md.append(f"### {f['id']} {f['title']}\n\n{f['severity']}, {f['stop_rule_class']}, {f['step']}. {f['claim']}\n\nValue {f['evidence']['value']} {f['evidence']['unit']}: `{f['evidence']['command']}`; perturbed: {f['perturbation']['observed_value']}.\n")
md.append("## Non-findings\n"); md += [f"- {n['claim']} `{n['command']}`: {n['value']}" for n in rep["non_findings"]]
md.append("\n## Leads\n"); md += [f"- {l['owner_seat']}: {l['file']} `{l['symbol']}`: {l['what']}" for l in rep["leads"]]
md.append("\n## Unfinished\n"); md += [f"- {u['step']}: {u['what']}" for u in rep["unfinished"]]
md += ["\n## Harnesses\n"] + [f"- `{h}`" for h in rep["harnesses"]] + [f"\n## Exposure\n\n{rep['exposure']}\n"]
(H / "REPORT.md").write_text("\n".join(md))
print(len(F), "findings", len(rep["non_findings"]), "non-findings", len(rep["leads"]), "leads")
