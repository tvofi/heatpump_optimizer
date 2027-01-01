#!/usr/bin/env python3
"""D11-s5: write REPORT.json and REPORT.md from the harnesses' result files. Run: python3 report.py REPO"""
import json, os, re, subprocess, sys
H = "dev/audit/rounds/round13/D11/s5/"; SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; S = "tools/audit/seat/"
P = "PYTHONPATH=tests/hastub python3 " + H
c = dict(re.findall(r"RESULT (\w+)=(\d+)", subprocess.run([sys.executable, H + "classes.py"], capture_output=True, text=True, check=True).stdout))
X = {(r[0], r[1]): r[2] for t in ("cross", "cross2") for l in open(H + t + ".tsv") for r in [l.rstrip("\n").split("\t")] if r[1] != "CONTROL"}
rows = [l.rstrip("\n").split("\t") for t in ("mutants", "mutants_pr", "mutants_np") for l in open(H + t + ".tsv")]
sites = {(r[0], r[1]) for r in rows if r[1] != "CONTROL"}
listed = subprocess.run([sys.executable, H + "refusal_mutants.py", "--list"], capture_output=True, text=True, check=True).stdout.split()
have = {f"{f}:{s.rsplit(':', 1)[0]}" for f, s in sites}; missing = sorted(x for x in set(listed) - have if "verify_eight.py" not in x)  # no control to drive: uncontrolled.py drives it
def ev(cmd, val, unit, tol="0"):
    return dict(command=cmd, harness_path=H + re.search(r"s5/(\w+\.py)", cmd).group(1), value=val, unit=unit, baseline_sha=SHA,
                machine="4-core Linux container, 15 GB", cpu_or_wall="count", contention_note="a count; not timing dependent", tolerance=tol, load1=round(os.getloadavg()[0], 2), thread_factor=1.0)
def F(n, sev, cls, title, claim, e, sym, change, direction, obs, metric, prop, rule, files, fix, kind="bug", **k):
    return dict(id=f"D11-s5-{n:02d}", scope="D11-s5", step="D11.M4", title=title, severity=sev, claim=claim, evidence=e, instrumented_symbol=sym,
                perturbation=dict(change=change, expected_direction=direction, observed_value=obs), metric_definition=metric, phenomenon_property=prop,
                seam_rule=rule, stop_rule_class=kind, class_guess=cls, files=files, proposed_fix_scope=fix, **k)
ex, exn, rd, rdn = (int(c[k]) for k in ("exit_survivors", "exit_sites", "read_survivors", "read_sites"))
f = [
 F(1, "medium", "I1", "An instrument's exit status can be neutered and its own control stays green",
   f"{ex} of {exn} exit-status sites in the p*-z* seat instruments can be made to return 0 with the instrument's own control green; for review_packet.py's refusal exit its four callers' controls stay green too, and bus.sh's branch then dispatches 2 of 2 refused heads.",
   ev(P + "classes.py -v", ex, "sites"), "tools/audit/seat/review_packet.py:main",
   "add the missing assertion on main()'s status as a control (pins.py packet; CMAP=perturb_map.json refusal_mutants.py)", "down", f"review_packet.py line 2342 survives -> killed; one site fewer, {ex} -> {ex - 1}",
   "status-returning sites of main/run whose neutering leaves the instrument's own control green",
   "every non-zero exit an instrument documents is asserted by a control on the process or on main(), not only on the inner function",
   "python3 " + H + "classes.py -v  (lines starting 'exit')", [S + x for x in ("review_packet.py", "plan_audit.py", "plan_phases.py", "queue_pre_flight.py", "proof_watch.py", "prune_refs.py", "selftest_mutants.py", "r10_ledger_mutants.py")],
   "Assert the status of main() in each self-test (a shared helper over a table of argv and expected status); review_packet.py's refusal exit first.",
   null_control=dict(command=P + "packet_exit.py", value="0 of 2", note="refused heads dispatched with the unedited script"),
   leave_one_out=dict(cells=int(c["exit_instruments_with_survivor"]), min=1, max=ex - int(c["exit_survivors_worst_instrument_dropped"]), drop_most_favourable=int(c["exit_survivors_worst_instrument_dropped"])),
   reproduction_steps=[P + "refusal_mutants.py $TMPDIR/m.tsv " + S + "review_packet.py", P + "packet_exit.py"]),
 F(2, "medium", "I1", "Refusals on a failed read are deleted with every self-test green",
   f"{rd} of {rdn} `raise` sites that stop an instrument when a command it reads fails can be deleted with the instrument's own control green (roster_sync.py, review_packet.py and proof_watch.py hold the most).",
   ev(P + "classes.py -v", rd, "sites"), "tools/audit/seat/roster_sync.py:run",
   "add a control that makes the read fail (pins.py read; CMAP=perturb_map.json refusal_mutants.py)", "down", f"roster_sync.py lines 152 and 174 survive -> killed; two sites fewer, {rd} -> {rd - 2}",
   "raise sites guarded by a return code or an except clause whose deletion leaves the instrument's controls green",
   "every fail-closed read has one control in which the read fails and the instrument refuses",
   "python3 " + H + "classes.py -v  (lines starting 'read')", [S + x for x in ("roster_sync.py", "review_packet.py", "proof_watch.py", "roster_queue.py", "state_docs.py", "plan_audit.py", "roster_lib.py", "toolchain.py")],
   "One failing-command fixture per instrument's reader function; a shared 'reader refuses rc != 0' check covers most sites.",
   leave_one_out=dict(cells=int(c["read_instruments_with_survivor"]), min=1, max=rd - int(c["read_survivors_worst_instrument_dropped"]), drop_most_favourable=int(c["read_survivors_worst_instrument_dropped"])),
   reproduction_steps=[P + "refusal_mutants.py $TMPDIR/m.tsv " + S + "roster_sync.py"]),
 F(3, "medium", "new", "Three seat instruments have no control, nothing refuses that, and two no longer work",
   "r9_rc_bus_fetchhead.sh, row_position.py and verify_eight.py have no self-test and no caller, selftest_wiring.py names none of them, and without network 4 of 5 r9_rc modes stop before their verdict while 9 of 9 verify_eight default targets are gone.",
   ev("PYTHONPATH=tests/hastub unshare -n python3 " + H + "nocontrol.py", 3, "files"), "tools/audit/seat/selftest_wiring.py:check_controls",
   "load row_position.py from another tool's code, in memory (nocontrol.py --plant)", "down", "3 -> 2 files; and with --repair (the r9_rc checkout is given the repository's tools/) its modes reaching a verdict go 1 -> 2 of 5",
   "instruments p*-z* with no --self-test, no run line and no tool that loads them",
   "every executable under tools/audit/seat/ has a control that runs, or selftest_wiring.py --check refuses it",
   "PYTHONPATH=tests/hastub python3 " + H + "nocontrol.py  (RESULT uncontrolled)", [S + "r9_rc_bus_fetchhead.sh", S + "row_position.py", S + "verify_eight.py", S + "selftest_wiring.py"],
   "Delete the three one-shot tools (no code starts them), and make selftest_wiring.py --check refuse a seat executable with no control.", "hygiene"),
 F(4, "low", "I1", "verify_eight.py counts a mutant whose test run timed out as killed",
   "When tests/features.py times out under a mutant, verify_eight.main records RUNERROR in the kill set, prints 'killed 1 survivors 0' and exits 0; a run that crashes without a FAIL line is counted a survivor.",
   ev(P + "uncontrolled.py verify", 0, "exit"), "tools/audit/seat/verify_eight.py:main",
   "let the features.py run answer cleanly instead of timing out", "up", "exit 1, 'killed 0 survivors 1'",
   "exit status of verify_eight.main for one site when the features.py run raises TimeoutExpired",
   "a mutation driver reports a run that produced no result as inconclusive, never as a kill", "git grep -n 'RUNERROR' tools/audit/seat", [S + "verify_eight.py"],
   "Falls away if the tool is deleted (D11-s5-03); else keep run errors in their own class and exit non-zero."),
 F(5, "low", "N-silent-zero", "row_position.py grades a failed read as a fact about the pull request",
   "A failed comment read is counted no-merge-verdict and a verdict SHA absent from the clone is counted row-AFTER-verdict, the friction the census measures: 2 of 2 failed reads.",
   ev(P + "uncontrolled.py row", 2, "arms"), "tools/audit/seat/row_position.py:classify",
   "let the same two reads answer (arms answered_before, answered_after)", "down", "both arms take the class their answer states",
   "failed-read arms that classify() returns a content class for", "a census keeps an unreadable input in a class of its own",
   "git grep -n 'capture_output=True, text=True).stdout' tools/audit/seat/row_position.py", [S + "row_position.py"], "Falls away if the tool is deleted (D11-s5-03); else check both return codes."),
 F(6, "low", "N-swallowed-failure", "An unreadable check never escalates when its count cannot be saved",
   "unread.tally swallows a failed state write, so five consecutive unread results count 1,1,1,1,1 and the promised third-time refusal never fires.",
   ev(P + "uncontrolled.py unread", 0, "escalations of 5"), "tools/audit/seat/unread.py:tally", "make the state directory writable", "up", "3 of 5",
   "escalated() results over five consecutive unread tallies on one key", "a count that decides a fail-closed escalation refuses when it cannot be stored",
   "git grep -n 'unread.tally' tools tests", [S + "unread.py", S + "review_packet.py"], "Return the escalating count (or raise) when the state write fails."),
 F(7, "medium", "I1", "train.sh's self-test never reaches the one-train-per-state-dir guard it claims to show",
   "The arm launches with --queue /dev/null, so the script stops at 'queue file not found' before it reads the pidfile; with the guard deleted a second train starts under a live pid and the self-test still prints ok. merge_train.py's repository lock, which the script's header names, still stands behind it.",
   ev("PYTHONPATH=tests/hastub unshare -n python3 " + H + "train_guard.py", 0, "exit"), "tools/audit/seat/train.sh:live-pidfile refusal (line 511) and self-test arm 2 (line 184)",
   "give the arm a real queue file instead of /dev/null, guard still deleted", "up", "self-test exit 0 -> 2, 'a live pidfile did not refuse'",
   "exit status of train.sh --self-test on a copy whose live-pidfile guard is deleted",
   "a refusal arm asserts which refusal it met, not only that the exit was non-zero",
   "git grep -nE 'if \"\\$0\" .*>/dev/null 2>&1; then' tools/audit/seat", [S + "train.sh"],
   "Use a real queue file and match the refusal's text in arms 1 to 3 of train.sh's self-test.",
   null_control=dict(command="unshare -n python3 " + H + "train_guard.py", value="0 children", note="the unedited script starts no child under a live pid; with the guard deleted it starts 1")),
]
nf = [
 ("Every self-testing p*-z* instrument is green at the baseline (55 direct; helpers run through their parents)", P + "controls.py $TMPDIR/c.tsv", "no direct --self-test red; the 9 non-zero rows are files with no such flag"),
 ("review_carry.py's exits are pinned by its callers, not by its own self-test: a disproved lead", "CMAP=cross_map.json NOPID=1 " + P + "refusal_mutants.py $TMPDIR/x.tsv " + S + "review_carry.py", "line 348 killed by bus.sh's self-test and by 3 of 5 arms of tests/entities.py (entities_slice.py); line 812 by merge_train.py's, red 2 of 2 edited and 0 of 2 unedited"),
 ("sweep_render.py refuses every dropped placeholder row of sweep_template.md", "in a clone: python3 template.py", "33 of 33"),
 ("seat_gen.py's self-test does not flake under load", P + "flake.py", "0 red of 40 at 8 in parallel; the red seen first was the harness's PID namespace"),
 ("The harness's own artefact: pr_args.sh, update_pr.sh, seat_gen.py and merge_train.py self-tests go red in a PID namespace; they were driven without one", "NOPID=1 " + P + "refusal_mutants.py", "controls green"),
 ("M5: the seven mutant drivers and probe_bridge, replay_draws, run_twins are started by a CI run line for their self-test; no mechanisation is proposed beyond D11-s5-01..03, whose cost is one shared helper and one wiring rule", P + "m5_started.py", "12 of 70 files have no caller beyond that; 11 under --plant"),
]
scope = subprocess.run([sys.executable, sys.argv[1] + "/tools/audit/check_scopes.py", "--repo", sys.argv[1], "--ref", SHA, "--seat", "D11-s5"], capture_output=True, text=True, check=True).stdout.splitlines()
enum = f"python3 $REPO/tools/audit/check_scopes.py --repo $REPO --ref {SHA} --seat D11-s5"
mine = {"C14", "C15", "C16", "C17", "C18", "C19"}; owner = "in another seat's cells"
red = [dict(item=f"C{i}", state="examined" if f"C{i}" in mine else "not_reached") for i in range(1, 92)]
cov = [dict(step="D11.M4", enumerator=enum, universe=len(scope), examined=len(scope), not_reached=[], redispatched=red,
            evidence=f"{len(sites)} refusal sites neutered one at a time (refusal_mutants.py --list prints {len(listed)}; not driven: {len(missing)}); no-site files by ALLIF=1 and template.py. C14-C19 are this seat's; the other items are {owner}: C1-C5, C20-C88 wholly, and C6-C13 (a*-o* files, D11-s4); C89-C91 span seats, and their p*-z* part is examined here (all of roster_edit.py's and pr_args.sh's sites), the rest is not_reached here."),
       dict(step="D11.M5", enumerator=enum, universe=len(scope), examined=len(scope), not_reached=[], redispatched=[], evidence="m5_started.py: one row per file, its run lines, callers, beat jobs and wave scripts")]
unf = [dict(step="D11.M4", what="not driven: " + ", ".join(missing))] if missing else []
hs = sorted(H + x for x in os.listdir(H) if x.endswith(".py") and x != "report.py")
rep = dict(dimension="D11", baseline_sha=SHA, report_path=H + "REPORT.md", exposure="No GitHub record and no history was read: M4 and M5 needed the tree only. dev/governance/decisions/0018, the audit README and the release notes' lines naming verify_eight.py were seen.",
           coverage=cov, unfinished=unf, findings=f, non_findings=[dict(claim=a, command=b, value=v) for a, b, v in nf], harnesses=hs, leads=[])
json.dump(rep, open(H + "REPORT.json", "w"), indent=1)
res = {(r[0], r[1]): r[2] for r in rows if r[1] != "CONTROL"}; kill = sum(v == "killed" for v in res.values()); surv = len(res) - kill
md = ["# D11-s5: seat instruments p*-z*, steps M4 and M5", "", "## Method", "",
 f"Each refusal site of each instrument was neutered alone in a private clone, without network or credentials, and its control run: {len(sites)} sites, {kill} killed, {surv} survived. "
 f"{len(X)} survivors whose status or refusal a caller reads were run again under the callers' own controls, which killed {sum(v == 'killed' for v in X.values())} of them (cross*.tsv); the counts below are after both passes. The other survivors were run under their own control only, so a caller's control may pin some of them. A site is by syntax, so some survivors are argument checks; the property, not the count, is what a fix is held to.", "", "## Findings", ""]
for x in f:
    md += [f"### {x['id']} ({x['severity']}, {x['stop_rule_class']}): {x['title']}", "", x["claim"], "", f"- Command: `{x['evidence']['command']}` gives {x['evidence']['value']} {x['evidence']['unit']}.",
           f"- Perturbation: {x['perturbation']['change']}: {x['perturbation']['observed_value']}.", f"- Property: {x['phenomenon_property']}.", f"- Fix: {x['proposed_fix_scope']}", ""]
md += ["## Mechanisation proposals (M5)", "", "1. A shared exit-status table helper for the self-tests (D11-s5-01, -02).", "2. A rule in selftest_wiring.py --check for a seat executable with no control (D11-s5-03).", "",
       "## Non-findings", ""] + [f"- {a}: {v} (`{b}`)" for a, b, v in nf]
md += ["", "## Not finished", "", ("; ".join(u["what"] for u in unf) or "Nothing in this seat's cells."), "",
       "Items C1-C13 and C20-C88 lie in other seats' cells; C89-C91 were answered for the p*-z* files only.", "", "## Harnesses", ""] + [f"- `{x}`" for x in hs] + ["", "## Exposure", "", rep["exposure"], ""]
open(H + "REPORT.md", "w").write("\n".join(md)); print(len(f), "findings", len(nf), "non-findings", len(missing), "missing", missing[:5], "titles>120:", [x["id"] for x in f if len(x["title"]) > 120], "metric>200:", [x["id"] for x in f if len(x["metric_definition"]) > 200])
