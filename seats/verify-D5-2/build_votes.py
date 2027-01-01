#!/usr/bin/env python3
"""Builds REPORT.json and REPORT.md of verify-D5-2 from FINDINGS.json, the v1_*/v2_* outputs here and the judgements below. Run: python3 <this file>"""
import json, re, collections
from pathlib import Path
V = Path(__file__).resolve().parent; HOME = Path.home()
F = json.load(open(HOME / "FINDINGS.json")); units = json.load(open(HOME / "work/units.json"))
v1 = collections.Counter()
for l in (V / "v1_claims.out").read_text().split("\n"):
    if l.startswith("CONTRADICTED"): v1[l.split("\t")[1].split("#")[0]] += 1
mine = {}; rows = collections.defaultdict(list)
for f in ("v2_docs.out", "v2_card_tools.out", "v2_harness_headers.out"):
    for l in (V / f).read_text().split("\n"):
        m = re.match(r"RESULT D5-s2-(\d+) contradicted=(\d+)", l)
        if m: mine[int(m[1])] = int(m[2])
        p = l.split("\t")
        m = re.match(r"(\d+)[a-z]?$", p[0])
        if m and len(p) >= 4: rows[int(m[1])].append((p[1], p[2], p[3][:160]))
mine.update({67: 0, 71: 7})
# id -> (vote, severity, consequence and attacks)
J = {
 1: ("weaken", "low", "One of the four is wrong: 'Eight more exist' is right. The finder's regex splits the one name 'Slab Temperature, Upper Floor (Estimated)' into 'Slab Temperature' and 'Upper Floor' and so counts 9; the sentence names 8 entities and sensor.py/switch.py create 8 under a condition. The other three hold: the repair-notice entry names a retired issue key (its successor is listed one page up), 'a few writes a day' against a default of 12 and a range to 48, and the price source's own page also has a required field. Nothing in the house goes wrong."),
 2: ("verify", "medium", "All 12 hold. What a household meets: the AI review form submitted unchanged SAVES every proposal (2 of 2 proposals kept in my run) where the page promises nothing is written; switching the optimizer off writes the fallback row once where the page promises no write; the rooms stand in for a missing indoor sensor (house level 16.0, not the held 22.0). Each is a setting or a pump write the user was told would not happen, seen on the one occasion of use; the form shows the values, which is what limits it. Weakest rows, kept: 'Manual Control' for 'Second Heat Source Manual Control', VAT 0 read as 1, the offer switch saved. Leave-one-out 11."),
 3: ("verify", "low", "All 11 hold; two are the same wrong heading twice. The one with money in it: 5 units of wood moved the steady figure from -30.4 to +121.6 where the page says a wood change adds nothing. 'Only Simulate, Save and Apply reach Home Assistant' misses a 400 ms debounced solve on the sliders. Reader confusion only. Leave-one-out 10. Same document as D5-s2-66, other sentence."),
 4: ("weaken", "low", "22 of 24 hold. Two are not contradictions: 'only when a buffer tank temperature sensor is configured' is a necessary condition and no learner folds the rate without one (the throttling valve is an omission); 'ends the window early once a hot top sits over a cold bottom' is the effect of averaging the pair (bulk surplus -4.5 K at 50/15 over a 35 C pump tank ends it, +13 K at 70/30 does not), so it is loose, not false. Two pairs state one fact twice (day-type split; two-column / first-order fit). Severity: a mechanism page that no setting follows from; nothing the house does differs, so low, not medium."),
 5: ("verify", "low", "Third page, not second; both 'continues to the menu' sentences are false on the quick path only, and share one code fact."),
 6: ("verify", "low", "Three of three. The zone cannot rescue 'Minute 17 is 14:17': the clock is _SA_T0 at 06:00 UTC and nothing converts it; the case titles carry the same 14:xx. Test comments only."),
 7: ("verify", "low", "Extracted run() and called it with two arguments: the callee sees 2, so nothing is defaulted. All callers pass the file."),
 8: ("verify", "low", "The stub has a second case, 'auth token'."),
 9: ("verify", "low", "Both hold: 6 drivers, and a third filter GRADER_EXEMPT_PROGS the docstring omits. '2.3 s' is a timing and was not judged."),
 10: ("verify", "low", "Both hold: a lone .py outside the package is skipped though .py is not INERT for python; codeql.yml has one job, analyze. This is the comment of a security scan's skip rule, so a maintainer could believe more is scanned on a pull request than is; the push to main analyses it."),
 11: ("verify", "low", "rc 1 on a malformed --diff; the caller treats any non-zero as advisory."),
 12: ("verify", "low", "The fourth body is a literal in the test, and its text has one home in merge_train.py; a change there would not reach this check."),
 13: ("verify", "low", "The named line occurs 0 times in fix-review.md, so a reader sent there finds nothing."),
 14: ("verify", "low", "Three of three. The first is the one that matters: the comment says the check binds nowhere while pr-contract runs it without `|| true`."),
 15: ("verify", "low", "Four unconditional sweep() calls."),
 16: ("verify", "low", "A mutant red under UTC alone is also KILLED (UTC is in ZONES and run_tree does not exempt it); the module docstring itself says 'at least one zone'. Marginal."),
 17: ("verify", "low", "sys.exit(<str>) is 1."), 18: ("verify", "low", "One strace per step; the file's own later comment says so."), 19: ("verify", "low", "rc 2 with no argument."),
 20: ("verify", "low", "Space kW is redrawn with the hot water. The same file is one of D5-s2-71's broken seven."),
 21: ("verify", "low", "Line 4192 is a path assignment; the sentence is true of take_slot, only the line number is stale."),
 22: ("verify", "low", "The ERRORS line is last. Trivial."),
 23: ("verify", "low", "The code prints the literal key 'live', which is no stage of roster_lib; 'that live owner's stage' sends a reader to a stage key that is not there."),
 24: ("verify", "low", "The payload also carries horizon."), 25: ("verify", "low", "The caller passes five inputs, so the stated premise of the control is gone."), 26: ("verify", "low", "Four plants."), 27: ("verify", "low", "Seven arms run, three are described."), 28: ("verify", "low", "Three, both in the docstring's own numbering and in main."),
 29: ("verify", "low", "Ran --identity: equiv_cells=40 and equiv_ties=7 are not 0. A reader applying the sentence would reject a good run."),
 30: ("verify", "low", "10 minutes at the 5-minute sample."), 31: ("verify", "low", "WRITTEN_C is floored whatever STEP_SUPPORTED reads: 55 is judged, not 58."), 32: ("verify", "low", "It prints both labels, FALSE and TRUE-RED."),
 33: ("weaken", "low", "One of two. '-> n-1 (when >= 0)' has n-1 as its subject, and the code emits n-1 exactly when n-1 >= 0 (n = 0..3 all agree), so that sentence is true. The other holds: a Python-target mutant runs py_selftest, not app_approve.sh."),
 34: ("verify", "low", "Seven such operands in the function; the rest moved to helpers."), 35: ("verify", "low", "RECORD_ISSUE is 3394. Same renamed fact as D5-s2-40's first row."),
 36: ("refute", "low", "'and every one for M0' is true. For M0 the driver runs plan_page.py, replan.py and state_docs.py. The fourth file, plan_phases.py, has no --self-test: run with the flag it prints 0 lines, and its docstring says plan_page.py's self-test runs its arms. So 0 files with a self-test are left out. The finder's check only asks whether the name PHASES stands in the tuple."),
 37: ("verify", "low", "Ran the function: rc 1."), 38: ("verify", "low", "Three builds."), 39: ("verify", "low", "Two retired."),
 40: ("verify", "low", "Two of two: the record issue is 3394; both mutant anchors occur 0 times in ruleset_cutover.py, so -1 and -2 skip nothing and the driver cannot apply them."),
 41: ("verify", "low", "Five lines of four kinds; the parenthesis lists the OWED and the POSTED as one."), 42: ("verify", "low", "S1 and S2 run the replay's self-test alone."),
 43: ("verify", "low", "Ran it: three two_zone_* lines are not 0 on a tree where the plan arm reads 0, so the stated rule can never be met."),
 44: ("weaken", "low", "The sentence has two readings. Read of `side`, it is false: the default is 1. Read of the 'bare' Cusum it describes (no reference), it is true: reference_hours defaults to None and the COP-health watch uses that. The parenthesis fits only the second reading, since that watch passes side=1. An ambiguous line, not a plain contradiction."),
 45: ("verify", "low", "The selector calls the shared cyclic_span, so the census's premise of two spellings is gone."), 46: ("verify", "low", "The ends are asked at 09:00 of each loop day and averaged; the module docstring says so."), 47: ("verify", "low", "Three-tuples; the docstring goes on to explain the absent field."), 48: ("verify", "low", "Six lanes; the code multiplies by len(LANES)."), 49: ("verify", "low", "D10 has two met plants; the other three files have one and one."),
 50: ("verify", "low", "Bias is against the true scale, so a right answer at 1.30 reads 0.00, and the code voids a run that does NOT read 0. The header states the opposite sign of a good run."),
 51: ("verify", "low", "No flat drive anywhere in the code."), 52: ("verify", "low", "Four arms, and the docstring itself lists four bullets."), 53: ("verify", "low", "The header's command names a file that is not in the tree, so copied as written it cannot start."), 54: ("verify", "low", "`return out >= 0`: not below freezing."), 55: ("verify", "low", "No statement reads `unread` to refuse; it is stored in the row."), 56: ("verify", "low", "The product has no emitter_evidence module; the harness imports its own copy, so its figures are not the product's. The most consequential of the harness rows for a developer."),
 57: ("verify", "low", "The whole row is returned; the caller reads indices 1 and 3."), 58: ("verify", "low", "15 passes; 10 satisfies the lower bound and fails the multiple."), 59: ("verify", "low", "The House plant takes its hot-water draw hours from ThermalModel.dhw_draw_rates (scaled and jittered); two further ThermalModel uses stand in the same source. An independence claim that is not met."), 60: ("verify", "low", "Two of the three two-zone figures; the seeded one is not."), 61: ("verify", "low", "C reads 4.4 K over its target, B 0.4 K."), 62: ("verify", "low", "Non-zero when pointed at a directory that is no such tree; 0 on a proper run."), 63: ("verify", "low", "Two of two. The same file is one of D5-s2-71's broken seven."), 64: ("verify", "low", "A letter's case. Trivial."),
 65: ("verify", "low", "The file is listed in closures.json under inert_reads, because tests/class_ratchet.py reads it; 'nothing under tests/ reads it' is false. It is still true that changing it selects no gate script."),
 66: ("verify", "low", "Independent grid of 0.01 kW: 5 of 21 draws (0.06 to 0.10 kW) are idle to the plan and unexplained by the card. Reachable but rare: 36 of 8688 planned space steps in the golden plans lie in that band (0.4 %). The user sees no explanation on such a step; nothing is heated wrongly."),
 67: ("refute", "low", "The 16 are an artefact of counting comment markers. The finder's splitter takes the joined text with its `#` line markers and `noqa: E402` tags: each `#` counts as a word, and a `#` after a full stop hides the sentence break. With the markers out, the same splitter and limit leave 1 unit of 476, and that one (line 8664) is a five-row table, not a sentence. The perturbation moves the count but cannot show this. Control: a planted 45-word comment still counts."),
 68: ("verify", "low", "Open-Meteo and Tibber are reached by HTTP, one request site each; 'never imported' holds."),
 69: ("verify", "low", "14 sweep arms follow the comment and none names a mutant."),
 70: ("verify", "low", "SVG elements are left out as well, so a layout change inside an inline SVG is not seen by that check."),
 71: ("verify", "low", "Seven of seven fail when run with each header's own PYTHONPATH and arguments; a healthy harness beside them exits 0. Four give a traceback, three a clean refusal, so 'gets a traceback' overstates. Repair arm: broken 7 to 6, and the null control then reads 0.674 as stated. The list is not complete: r10_duty_switch_section.py (NameError) and r10_plan_issues_chart_mutants.py (abort, 0 occurrences) also fail as documented (leads below)."),
}
out = []
for f in F:
    n = int(f["id"][-2:]); vote, sev, note = J[n]; p = f["files"][0]; total = f["evidence"]["value"]
    isdoc = p.endswith(".md"); val = mine[n]
    if n == 66: val, rep = 5, "2 draws of 6 (0.06, 0.09 kW); with --perturb 0"
    elif n == 67: rep = "16 units; with --plant long rises 569 to 570"
    elif n == 71: rep = "broken=7 stated=46 stale=11; --repair broken=6; --perturb stale=42"
    else: rep = f"{v1[p]} contradicted statements; with --perturb 0"; assert v1[p] == total, (n, v1[p], total)
    md = {66: "draws on a 0.01 kW grid from 0 to 0.20 that channel_heating_steps calls idle and the card's RUNNING_KW test does not", 67: "units holding a sentence over 40 words once comment markers and noqa tags are removed", 71: "of the seven named harnesses, those whose header command, with the header's PYTHONPATH, exits nonzero in a clean clone"}.get(n, "statements of the finding that my own check contradicts when the whole sentence is read")
    script = {66: "v2_card_tools.py", 67: "v2_long_sentences.py", 71: "v2_broken_harnesses.py"}.get(n) or next(s for s in ("v2_docs", "v2_card_tools", "v2_harness_headers") if f"RESULT D5-s2-{n:02d} " in (V / (s + ".out")).read_text()) + ".py"
    atk = note
    if n not in (66, 67, 71):
        atk += " Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that."
    atk += " Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0)."
    reach = ("Yes: " + ("a reader document" if isdoc and n != 66 else "the card and the plan in a real install") + "; no stub symbol decides it, the production code is read or called directly.") if isdoc else "Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it."
    cls = {66: "P2 (one fact, two predicates that disagree); the finder's N-duplicated-rule needs copies that agree", 67: "none: the finding does not stand (N-comment-style is the class it would have had)", 36: "none: the statement is true (I5 is the class it would have had)", 71: "I5 (headers stale against the code)", 53: "I5; N-move-stale-path is near, but no executable consumer holds the path, only the header"}.get(n, "I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words" if not isdoc else "I5 (docs or comments stale against the code), not a new class")
    seam = {66: "true: the grep lists every use of the card's threshold", 67: "false: it lists unit rows by raw word count, 16 rows of which 0 are long sentences", 71: "false: it runs 29 chosen harnesses, and two harnesses outside that list also fail as documented"}.get(n, f"false: it re-evaluates {total} hand-picked quote(s) of the file's {units[p]} text units, so it finds no further false sentence")
    out.append({"id": f["id"], "vote": vote, "severity": sev, "value": val, "metric_definition": md, "method": f"{script} (own check beside the finder's {Path(f['evidence']['harness_path']).name}); whole paragraph and code read", "attacks": atk, "reproduced": rep, "independent_value": f"{val} of {21 if n == 66 else 476 if n == 67 else total}", "reachable": reach, "class": cls, "seam_rule_enumerates": seam})
json.dump({"unit": "verify-D5-2", "votes": out}, open(V / "REPORT.json", "w"), indent=1, ensure_ascii=False)
c = collections.Counter(v["vote"] for v in out)
md = ["# verify-D5-2: votes on the 71 findings of seat D5-s2, round 13", "", f"verify {c['verify']}, weaken {c['weaken']}, refute {c['refute']}, unresolved {c['unresolved']}.", "",
 "The finder's harnesses reproduce exactly: claims.py 126 of 126 rows, 0 under --perturb; comment_check.py 4222 units, 569 long; card_idle_rule.mjs 2, then 0; expect_rerun.py 7 broken, 11 of 46 stale. Of the 126 statements my own checks confirm " + str(sum(v["value"] for v in out if int(v["id"][-2:]) not in (66, 67, 71))) + ".", "",
 "Code excerpts were partly located by read-only helpers; every check, number and judgement is this seat's. Harnesses: v2_docs.py, v2_card_tools.py, v2_harness_headers.py, v2_long_sentences.py, v2_broken_harnesses.py (run lines in each header); outputs beside them.", "", "No finding here shares its fault with another seat's in this unit. Within the unit: -35 and -40 share the record-issue number; -20 and -63 name files that -71 reports as not running; -03 and -66 are the same page.", ""]
for v in out:
    n = int(v["id"][-2:]); f = F[n - 1]
    md += [f"## {v['id']}: {v['vote']}, {v['severity']}", f"{f['title']}", "", f"- number: {v['independent_value']} (finder {f['evidence']['value']}; reproduced {v['reproduced']})", f"- metric: {v['metric_definition']}", f"- method: {v['method']}", f"- attacks: {v['attacks']}", f"- reachable: {v['reachable']}", f"- class: {v['class']}", f"- seam rule enumerates: {v['seam_rule_enumerates']}"]
    if rows[n]: md += ["- rows:"] + [f"  - {a}: {b} -> `{c_}`" for a, b, c_ in rows[n]]
    md.append("")
md += ["## Ledger sample (30 rows a ledger, seed 13, verdict `true`)", "",
 "ledger_sample.py draws the rows and prints each sentence; ledger_checks.sh holds the executed checks, the rest were read beside the code.", "",
 "| ledger | drawn | false | unsupported | miss rate |", "|---|---|---|---|---|", "| ledger_m3.tsv (documents) | 30 | 0 | 2 | 2/30 (7 %), none false |", "| ledger_m4.tsv (comments) | 30 | 2 | 1 | 3/30 (10 %), two false |", "| seat D5-s2 | 60 | 2 | 3 | 5/60 (8 %) |", "",
 "- m4-26 `dev/audit/harnesses/r10_duty_switch_section.py#52aeaf5072`: false. 'Gives it the names the script had bound by then, and runs it': the header command ends in `NameError: name '_PaCoord' is not defined`, rc 1. Lead.",
 "- m4-7 `dev/audit/harnesses/r10_plan_issues_chart_mutants.py#4f280a3fa9`: false. 'Each behaviour ... dies alone': the header command aborts at mutant not-first, whose text occurs 0 times, rc 2, so the later ones never run. Lead.",
 "- m4-5 `tools/pr/prepr.sh#18d456726a`: unsupported. 'Failed once in five serial runs ... did not reproduce in 18 more' is history no check in the tree settles, yet the row says true.",
 "- m3-20 `README.md#16ef0ca10b`: unsupported. 'Needs ...' omits a condition the code adds: flow_setpoint_driven also requires that the plan writes no compressor power.",
 "- m3-27 `docs/configuration.md#e2cfd86c3c`: unsupported. 'About a week of daily firings settles it' is a figure the row's anchor does not carry; no check of it was found.", "",
 "Confirmed by execution among the rest: m3-22 (experiment_interval: 60 to 30, 20 and 25 to 15, 10 to 10), m3-29 (power floor 0.8, 1.5 and 0.2 kW), m3-11 (range 0.02 to 5.0), m4-9 and m4-11 (self-test and run rc 0), m4-17 (RESULT, PRS and CLAUSE lines printed).", ""]
(V / "REPORT.md").write_text("\n".join(md), encoding="utf-8"); print(c, sum(v["value"] for v in out if int(v["id"][-2:]) not in (66, 67, 71)))
