#!/usr/bin/env python3
"""Build REPORT.json and REPORT.md of seat D6-s5 from LEDGER.tsv, the checks and the harness outputs.

metric: none of its own; it copies the counts run_checks.py and the probes print
command: python3 dev/audit/rounds/round13/D6/s5/build_report.py REDISPATCH.json
expected: REPORT.json validating against dev/audit/config/finding.schema.json
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, linux x86_64"""
import collections, json, os, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; RD = "dev/audit/rounds/round13/D6/s5/"
CC = "custom_components/heatpump_optimizer/"; INS = "tools/audit/seat/instruments/"
led = [l.split("\t") for l in (HERE / "LEDGER.tsv").read_text(encoding="utf-8").split("\n")[1:] if l]
text = {p[0]: p for p in (l.split("\t", 3) for l in (HERE / "units.tsv").read_text(encoding="utf-8").split("\n") if l)}
bad, unv, tot = collections.OrderedDict(), collections.OrderedDict(), collections.Counter()
for r in led:
    f = r[0].split("#")[0]; tot[r[5] if r[2] == "claim" else "no-claim"] += 1
    if r[5] in ("false", "stale"): bad.setdefault(f, []).append(r)
    if r[5] == "unverifiable": unv.setdefault(f, []).append(r)
# Open at the baseline: file -> (ids, sentences those entries count)
KNOWN = {"dev/governance/rules/gate-scoping.md": ("D6-s5-02, D6-s5-10", 3), "dev/governance/rules/defect-root-cause.md": ("D6-s5-09", 2),
  "dev/programme/HANDOVER.md": ("D6-s5-07, D6-s5-12", 55), "dev/programme/RULINGS.md": ("D6-s5-13", 1),
  "tests/README.md": ("D6-s5-05, D6-s5-14, D6-s5-81", 25), "tools/audit/archscore/ABOUT.md": ("D6-s5-08, D6-s5-15", 10),
  "tools/audit/seat/INSTRUMENTS.md": ("D6-s5-06, D6-s5-16", 6), INS + "app_push.sh.md": ("D6-s5-17", 1), INS + "beat_jobs.py.md": ("D6-s5-18", 2),
  INS + "body_push.sh.md": ("D6-s5-19", 2), INS + "bus.sh.md": ("D6-s5-20", 4), INS + "ci_probe.py.md": ("D6-s5-21", 1),
  INS + "cloud_dispatch.py.md": ("D6-s5-22", 2), INS + "delivery_row.sh.md": ("D6-s5-24", 1), INS + "merge_train.py.md": ("D6-s5-27", 9),
  INS + "mutant_run.py.md": ("D6-s5-28", 1), INS + "scorecard.py.md": ("D6-s5-37", 1), "tools/audit/seat/sweep_template.md": ("D6-s5-39", 6)}
NAMED = {"dev/audit/README.md": "D6-s5-01", "dev/governance/rules/brief-citations.md": "D6-s5-03", "dev/governance/rules/writing-for-agents.md": "D6-s5-04"}
probe = lambda n: (HERE / n).read_text()
res = lambda n, k: re.search(rf"^RESULT {re.escape(k)}=(\S+)", probe(n), re.M)[1]
load = float(res("RESULTS.txt", "load1"))
def ev(cmd, path, val, unit, tf=1.0):
    return {"command": cmd, "harness_path": RD + path, "value": val, "unit": unit, "baseline_sha": SHA, "machine": "cloud container, 4 cores, linux x86_64",
            "cpu_or_wall": "count", "contention_note": "a count; load does not move it", "tolerance": "exact", "load1": load, "thread_factor": tf}
F, NF = [], []
def add(**k):
    k = {"id": f"D6-s5-{len(F) + 1:02d}", "scope": "D6-s5", "severity": "low", **k}; assert len(k["title"]) <= 120, k["title"]; F.append(k)
short = lambda s, n: s if len(s) <= n else s[:n - 1].rstrip() + "…"
PY = "PYTHONPATH=tests/hastub python3 " + RD
if len(bad.get(CC + "inputs.py", [])):
    add(step="D6.M2", title="Every flow meter logs that no reader converts its unit, while the same read converts it to kg/s",
        claim="inputs.InputReader.read_flow_kg_s logs 'reports unit %r, which no reader converts; adopting the raw state value' for all 8 flow units it converts to kg/s in the same call.",
        mechanism="read() runs _value_in_model_units first; its log tests only temperature, energy and POWER_UNIT_TO_KW, and read_flow_kg_s converts the kept raw value right after with FLOW_UNIT_TO_KG_S. At DEBUG a correct flow meter reads as one with a wrong unit. Resembles open D6-s6-14 (log strings of coordinator.py); other file, other mechanism.",
        evidence=ev(PY + "message_probes.py", "message_probes.py", int(res("PROBES.txt", "flow_units_denied")), "flow units"),
        instrumented_symbol="inputs:InputReader.read_flow_kg_s", perturbation={"change": "message_probes.py --perturb: the log's unit test also knows FLOW_UNIT_TO_KG_S", "expected_direction": "to_zero", "observed_value": 0},
        metric_definition="flow units for which the 'no reader converts' line is logged and the same call returns the value converted to kg/s",
        phenomenon_property="A log line names a cause or outcome the code path after it contradicts.", seam_rule="grep -n 'self.read(key)' " + CC + "inputs.py",
        null_control={"command": PY + "message_probes.py", "value": 0, "note": "a °C reading logs no such line"},
        files=[CC + "inputs.py"], proposed_fix_scope="_value_in_model_units: do not log a unit a caller's own table converts (pass the table, or log in the caller once the conversion failed).", stop_rule_class="bug", class_guess="I5")
if bad.get(CC + "heat_curve.py"):
    add(step="D6.M2", title="Heat-curve log says the day's write limit was reached when one write is still held back",
        claim="heat_curve._write_persistent_target logs 'N writes a day reached, refused until tomorrow' when the day's record holds N-1 writes, at each budget tried (4, 8, 12).",
        mechanism="The refusal is writes_today + 2 > budget: one write is kept for the restore. The line prints the configured budget as reached. Resembles open D6-s6-14; other file, other mechanism.",
        evidence=ev(PY + "message_probes.py", "message_probes.py", int(res("PROBES.txt", "budget_overstatement[8]")), "writes overstated"),
        instrumented_symbol="heat_curve:_write_persistent_target", perturbation={"change": "message_probes.py --perturb: '+ 2 > budget' becomes '+ 1 > budget'", "expected_direction": "to_zero", "observed_value": 0},
        metric_definition="writes the refusal line says were reached less the writes the day's record holds when it first refuses",
        phenomenon_property="A refusal line states a count other than the one the refusal tested.", seam_rule="grep -n 'writes_today(state, now) + 2' " + CC + "heat_curve.py",
        files=[CC + "heat_curve.py"], proposed_fix_scope="Say that the last write is kept for the restore, or print the writes made.", stop_rule_class="bug", class_guess="I5")
if bad.get(CC + "entry_config.py"):
    add(step="D6.M2", title="Two factory-reset reasons in entry_config.py state an effect the shipped default does not have",
        claim="entry_config._WIRING says a default main fuse arms the fuse guard and the default solar source leaves an assigned radiation sensor unread; EntryConfig.fuse_kw is None at the default and the coordinator reads the sensor whatever the source is.",
        mechanism="const.DEFAULT_MAIN_FUSE_A is 0, which fuse_kw maps to None; coordinator.py:4310 reads CONF_SOLAR_RADIATION_ENTITY every cycle. Both strings are the recorded reason a reset keeps the key.",
        evidence=ev(PY + "fuse_default.py", "fuse_default.py", int(res("PROBES.txt", "fuse_guards_armed_by_default")), "fuse guards armed by the default"),
        instrumented_symbol="entry_config:EntryConfig.fuse_kw", perturbation={"change": "fuse_default.py --perturb: const.DEFAULT_MAIN_FUSE_A 0 -> 16", "expected_direction": "up", "observed_value": 1},
        metric_definition="fuse guards EntryConfig.fuse_kw arms at the shipped default main fuse (the text says one)",
        phenomenon_property="A recorded reason for keeping a setting states a consequence of its default that the default does not have.", seam_rule="sed -n '569,612p' " + CC + "entry_config.py",
        null_control={"command": PY + "fuse_default.py", "value": "11.04 kW", "note": "a 16 A fuse does arm the guard"},
        files=[CC + "entry_config.py"], proposed_fix_scope="Reword both reasons, or drop them if the reset need not keep the keys.", stop_rule_class="hygiene", class_guess="I5")
add(step="D6.M2", title="The documented lease command answers wrongly for more than half of the gate scripts",
    claim="`python3 tests/gate_lock.py needs-lease <script>`, the command dev/README.md gives for finding a script's lease, answers other than the gate's own call for 25 of the 47 gate scripts.",
    mechanism="The argument is run.sh's SCOPE_RUN file, a list of script names; given a script, the command reads that script's own words as names, so an unknown word joins the slots and tests/entities.py answers 'lease'. It never errors. gate-scoping.md names the command without its argument.",
    evidence=ev(PY + "needs_lease_arg.py", "needs_lease_arg.py", int(res("PROBES.txt", "wrong_answers")), "scripts"),
    instrumented_symbol="tests/gate_lock.py:needs_lease", perturbation={"change": "needs_lease_arg.py --perturb: needs_lease takes the script's name itself", "expected_direction": "to_zero", "observed_value": 0},
    metric_definition="gate scripts for which needs-lease <script> differs from needs-lease on a file listing that script",
    phenomenon_property="A document gives a command with an argument the program reads as something else, and it still answers.", seam_rule="grep -rn 'needs-lease' dev/README.md dev/governance tests/gate_lock.py",
    files=["dev/README.md", "dev/governance/rules/gate-scoping.md", "tests/gate_lock.py"], proposed_fix_scope="Let needs-lease accept a script path, or document the file argument.", stop_rule_class="bug", class_guess="I4")
LEASE = "dev/README.md#3a655cc683"  # finding 04's own sentence, not counted twice
for f, rows in bad.items():
    if f.startswith(CC): continue
    rows = [r for r in rows if r[0] != LEASE]
    ids, k = KNOWN.get(f, ("", 0))
    cmd = PY + "run_checks.py --file " + f
    listing = " ".join(f"({i}) {text[r[0]][1]}: {short(r[6], 330)}." for i, r in enumerate(rows, 1))
    if k and len(rows) <= k:
        NF.append({"claim": f"known open {ids.replace(', ', ' and ')} still reproduces: {f} holds contradicted sentences (the entries name {k} in all and not which, so none here is claimed as new)",
                   "command": cmd, "value": f"{len(rows)} contradicted units: " + ", ".join(r[0].split('#')[1] for r in rows)}); continue
    name = f.replace(INS, "instruments/").replace("dev/governance/rules/", "rules/")
    n = len(rows); m = re.search(r"([\w./-]+\.(?:py|mjs|sh|yml|json|js))(?::(\d+))?", " ".join(r[6] + " " + r[3] for r in rows))
    beyond = f" The open entries {ids} count {k} sentences in this file without naming them, so at least {n - k} of the {n} are new." if k else (f" Open {NAMED[f]} names other sentences of this file." if f in NAMED else "")
    if f == "dev/README.md": beyond += " The command prints one more, the lease sentence of finding D6-s5-04."
    add(step="D6.M2", title=short(f"{name}: {n} statement{'s' * (n > 1)} the tree contradicts", 120),
        claim=f"{f} states {n} fact{'s' * (n > 1)} that the deciding code, configuration or file contradicts.",
        mechanism=short("Line: what the tree says instead. " + listing, 9000) + beyond,
        evidence=ev(cmd, "run_checks.py", n + (f == "dev/README.md"), "contradicted units", 1.5), instrumented_symbol=(m[1] + (":" + m[2] if m and m[2] else "")) if m else "tools/audit/text_ledger.py:units_of",
        perturbation={"change": cmd + " --perturb: the contradicted sentences are dropped from the document in memory; changing the deciding line instead moves it too", "expected_direction": "to_zero", "observed_value": 0},
        metric_definition="units text_ledger.units_of yields from the document whose command still prints the contradicting line of the deciding code",
        phenomenon_property="A sentence of the document states a fact the file that decides it contradicts.", seam_rule=cmd + " --mismatch; grep $'\\tfalse\\t\\|\\tstale\\t' " + RD + "LEDGER.tsv",
        files=[f], proposed_fix_scope="Correct or cut the listed sentences; no code change.", stop_rule_class="hygiene", class_guess="I5")
NF += [
 {"claim": "every unit of the seat's cells is rowed, and a planted sentence is refused", "command": "python3 tools/audit/text_ledger.py check --dim D6 " + RD + "LEDGER.tsv --plant --seat D6-s5 --repo $REPO --ref " + SHA, "value": probe("LEDGERCHECK.txt").strip().replace("\n", "; ")[:600]},
 {"claim": "claims that held: each row's command prints the deciding line", "command": PY + "run_checks.py", "value": f"{tot['true']} true units, 0 undecided checks"},
 {"claim": "relative links and #anchors of the seat's documents resolve", "command": "python3 " + RD + "links.py", "value": f"{res('PROBES.txt', 'dead_relative')} dead of {res('PROBES.txt', 'relative_links')}"},
 {"claim": "install-dependent setup.md claims hold on the deciding levels of --population that the code branches on (two_zone_mode, mixing_valve_mode, tank sizes)", "command": "python3 tools/audit/check_scopes.py --repo $REPO --ref " + SHA + " --population", "value": "read from the deciding branches, not run on every level"},
]
NF += [{"claim": "archscore's recorded calibration verdicts, which ABOUT.md reports, all reproduce at the baseline", "command": "python3 tools/audit/archscore/calibrate.py --jobs 3 (in a clone with history)", "value": "rc 0, 'calibration pinned'; 108/137 labelled cases, red team 114/114 (pins/calibrate.log)"},
 {"claim": "owner quotes of RULINGS.md stand in a second record of the tree or main's commit messages", "command": "HPO_GIT=<clone> python3 " + RD + "quotes.py", "value": f"{res('QUOTES.txt', 'second_record')} of {res('QUOTES.txt', 'units')} units; no contradicting copy was met"}]
P2 = lambda n: [l.split("\t") for l in probe(n).splitlines()]  # part 2
sw = P2("SELFTESTS.tsv"); net = [r[0] for r in sw if re.search(r"(?:network|remote_git)=[1-9]", r[3])]
hub = [json.loads(l) for l in probe("HUB_NOFILTER.jsonl").splitlines()]
NF += [{"claim": "documented instruments whose --self-test makes no network or remote-git call; the exceptions are " + (", ".join(net) or "none"), "command": "python3 " + RD + "selftests_offline.py --out <tsv>", "value": f"{len(sw) - len(net)} of {len(sw)} files"},
 {"claim": "host-tool facts of HANDOVER.md hold: a stash, a config key and a branch made in one worktree show in another; a pgrep loop matches itself", "command": "python3 " + RD + "part2_probes.py", "value": "; ".join(l[7:] for l in probe("PART2.txt").splitlines() if "bool" in l)},
 {"claim": "Home Assistant facts of HANDOVER.md and setup.md hold in the published packages: the _2 suffix, a section field's only label path, a new state stamped now", "command": "python3 " + RD + "ha_facts.py --ha <wheel> --fe <wheel>", "value": "; ".join(l[7:] for l in probe("HA_FACTS.txt").splitlines() if l.startswith("RESULT"))},
 {"claim": "ABOUT.md line 239: hub_solve_writes with Engine._fits as shipped and keeping every value (seconds provisional)", "command": "python3 " + RD + "hub_nofilter.py --out <jsonl> --tree <baseline without ._*.py>", "value": "; ".join(f"{h['arm']}: reading {h['reading'].get('hub_solve_writes')}, {h['seconds']} s" for h in hub)}]
NF += [{"claim": "the gh commands, flags and JSON fields web-fragments.md maps to are registered in gh 2.98's source", "command": "python3 " + RD + "gh_flags.py --src <module zip>", "value": f"{probe('GH_FLAGS.txt').count('=1 bool')} of {probe('GH_FLAGS.txt').count(' bool')} groups"},
 {"claim": "the plan page's layout change dropped only the external font link", "command": "python3 dev/audit/harnesses/r11_plan_page_inventory.py before.html after.html (PLANPAGE.txt says how each is rendered)", "value": "missing=1, the font link"}]
ALL = [l.split("#")[0] for l in text]; U = len(text)
own = set(ALL)
red = json.load(open(sys.argv[1])); by = collections.defaultdict(list); never = collections.Counter()
EXTRA = {"C200", "C882", "C886", "C887"}  # the previous round's remainder of this same seat's own files
for c in red:
    it = c["item"]; f = re.split(r"[#: (]", it)[0]
    st = "examined" if (it.startswith(tuple(own)) and f in own) or c["id"] in EXTRA else "not_reached"
    by[c["step"]].append({"item": c["id"], "state": st})
nu = sum(map(len, unv.values()))
grp = collections.OrderedDict()
for f, r in unv.items():
    for c in r: grp.setdefault((f, c[6]), []).append(c[0].split("#")[1])
nr = [f"{f}: {len(u)} unit{'s' * (len(u) > 1)} ({', '.join(u)}); obstacle: {w}" for (f, w), u in grp.items()]
assert len(nr) <= 200, len(nr)
EN = f"python3 tools/audit/text_ledger.py units --dim D6 --seat D6-s5 --repo $REPO --ref {SHA}"
cov = [
 {"step": "D6.M1", "enumerator": EN, "universe": U, "examined": U, "not_reached": [], "redispatched": by["D6.M1"], "evidence": f"LEDGER.tsv rows every unit ({tot['no-claim']} no-claim, {U - tot['no-claim']} claims). Redispatched items on files outside this seat's cells are not_reached."},
 {"step": "D6.M2", "enumerator": EN, "universe": U, "examined": U - nu, "not_reached": nr, "redispatched": by["D6.M2"], "evidence": f"run_checks.py: {tot['true']} true, {tot['false']} false, {tot['stale']} stale, {nu} unverifiable (owner quotes, GitHub state, past events, hosts). Known open met: " + ", ".join(sorted({i for f in bad if f in KNOWN for i in KNOWN[f][0].split(", ")})) + "."},
 {"step": "D6.M3", "enumerator": EN, "universe": U, "examined": U, "not_reached": [], "redispatched": by["D6.M3"], "evidence": "text_ledger.py check --plant exits 0 (LEDGERCHECK.txt)."}]
unf = [{"step": "D6.M2", "what": f"{nu} claims stay undecided after a concrete attempt. Owner quotes: quotes.py searched every tracked file and every commit message of main for a second copy and found none; the source is an issue comment or a session, which this dimension may not read. The others were tried against main's full git history and need GitHub's state, a person's act, a third-party product or a host that is not here. Each is named in not_reached with its reason in LEDGER.tsv."},
 {"step": "D6.M2", "what": "host blocked (developer.tibber.com): the HEAD check of each external link to these hosts; the orchestrator's note says the lead's request answered 200"},
 {"step": "D6.M2", "what": "host blocked (github.com): SECURITY.md's advisory form answers 403 without a login, so that one link is unread"},
 {"step": "D6.M2", "what": "How far a true row reaches: most rest on a grep of the deciding line, not on running it. Helpers proposed the commands. The seat read every contradiction with its deciding line. Of the true rows it read all in the product modules, steward, web-fragments, most rule files and the first part of setup.md, and about a third in the handover, the rulings, dev/README.md and about forty instrument pages; the true rows of the other instrument pages, tests/README.md, INSTRUMENTS.md, sweep_template.md and archscore's ABOUT.md rest on their executed command and a helper's reading."},
 {"step": "D6.M2", "what": "No claim was checked in a live Home Assistant or a browser, and install-dependent claims were read on the deciding branches rather than run on every level of --population."},
 {"step": "D6.M2", "what": "host blocked (docs.github.com): the names do not resolve under this box's network policy, so the claims on GitHub's behaviour have no published text to be read against"},
 {"step": "D6.M2", "what": "Objects named only on origin (11 round-13 branch heads, 757e164, study branch 624787ea) are absent from the local clone; fetching them is reading GitHub, which COMMON.md bars for D6. The orchestrator was asked and had not answered when this was written."},
 {"step": "D6.M2", "what": "Four instrument sentences carry no verdict here: part of each falls under COMMON.md's owner-only rule (LEDGER.tsv names them)."},
 {"step": "D6.M2", "what": "The export holds 5 macOS sidecar files (custom_components/heatpump_optimizer/._*.py) that the baseline commit does not; tools that parse every .py stop on them, so the archscore run read a copy without them."},
 {"step": "D6.M1", "what": "Redispatched items on en.json, the other translations, the card, the plan record and other modules lie outside this seat's cells and were not measured."}]
rep = {"dimension": "D6", "baseline_sha": SHA, "report_path": RD + "REPORT.md",
 "exposure": "The task's list of known open D6 findings; dev/programme/HANDOVER.md, RULINGS.md and the other documents in the cells, which cite issues and earlier findings. No earlier round's report was opened, and GitHub was not read beyond one HEAD request.",
 "coverage": cov, "unfinished": unf, "findings": F, "non_findings": NF, "harnesses": [RD + n for n in ("run_checks.py", "message_probes.py", "fuse_default.py", "needs_lease_arg.py", "links.py", "quotes.py", "part2_probes.py", "selftests_offline.py", "ha_facts.py", "hub_nofilter.py", "nocopies_time.py", "gh_flags.py", "build_report.py")], "leads": json.load(open(HERE / "leads.json"))}
schema = {k for k in json.load(open(HERE.parents[5] / "dev/audit/config/finding.schema.json"))["properties"]}
rep = {k: v for k, v in rep.items() if k in schema or k == "report_path" and "report_path" in schema}
(HERE / "REPORT.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n")
M = [f"# D6-s5, round 13: documentation claims of the governance, instrument and development documents\n", f"Baseline `{SHA}`. Counts only; no timing is claimed.\n",
 "## Result\n", f"{U} units in {len(own)} files: {tot['true']} true, {tot['false']} false, {tot['stale']} stale, {nu} unverifiable, {tot['no-claim']} without a claim. {len(F)} findings, {len(NF)} non-findings.\n",
 "## Method\n", "`units.tsv` is the enumerator's output for the seat. `checks/*.jsonl` holds one read-only command per claim and the pattern its output must show; `run_checks.py` runs them all and writes `LEDGER.tsv`. A command that does not show its pattern is rowed unverifiable, never decided. Helpers proposed the commands. The seat read every contradiction with its deciding line. Of the true rows it read all in the product modules, steward, web-fragments, most rule files and the first part of setup.md, and about a third in the handover, the rulings, dev/README.md and about forty instrument pages; the true rows of the other instrument pages, tests/README.md, INSTRUMENTS.md, sweep_template.md and archscore's ABOUT.md rest on their executed command and a helper's reading. It overruled contradictions that were only strict readings (`checks/zz_judge.jsonl`). The product modules' messages were judged by the seat alone.\n",
 "Part 2 took up the claims part 1 left undecided: it read Claude Code's published documentation (`DOCS.txt`) and Home Assistant's published packages (`HA_FACTS.txt`) and gh 2.98's source (`GH_FLAGS.txt`), tried the host-tool facts, ran every documented self-test under the repository's offline spy (`SELFTESTS.tsv`) and ran the archscore case part 1 stopped until it ran out of memory, twice (`HUB_NOFILTER.jsonl`). Findings 01 to 77 keep their ids.\n",
 "## Findings\n"]
for x in F:
    M += [f"### {x['id']} — {x['title']}\n", f"{x['claim']}\n", f"- severity {x['severity']}, {x['stop_rule_class']}, class guess {x['class_guess']}\n- value: {x['evidence']['value']} {x['evidence']['unit']}\n- command: `{x['evidence']['command']}`\n- perturbation: {x['perturbation']['change']} → {x['perturbation'].get('observed_value')}\n- fix: {x['proposed_fix_scope']}\n"]
    if x["files"][0] in bad and x["instrumented_symbol"] and not x["files"][0].startswith(CC) and "statement" in x["title"]:
        M += [f"- line {text[r[0]][1]} (`{r[0].split('#')[1]}`, {r[5]}): {r[6]}" for r in bad[x["files"][0]]] + [""]
        if "open entries" in x["mechanism"] or "Open D6" in x["mechanism"]: M += [x["mechanism"][x["mechanism"].rfind(" The open entries") if "open entries" in x["mechanism"] else x["mechanism"].rfind(" Open D6"):].strip() + "\n"]
    else: M += [x["mechanism"] + "\n"]
M += ["## Non-findings\n"] + [f"- {n['claim']}: `{n['command']}` → {n['value']}" for n in NF]
M += ["\n## Not finished\n"] + [f"- {u['step']}: {u['what']}" for u in unf] + ["\n## Exposure\n", rep["exposure"], "\n## Harnesses\n"] + [f"- `{h}`" for h in rep["harnesses"]]
(HERE / "REPORT.md").write_text("\n".join(M) + "\n")
print(len(F), "findings", len(NF), "non-findings", nu, "unverifiable"); print(dict(tot))
for x in F: print(x["id"], x["evidence"]["value"], x["title"])
