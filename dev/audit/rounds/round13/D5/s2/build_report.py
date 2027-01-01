#!/usr/bin/env python3
"""Builds ledger_m4.tsv, ledger_m3.tsv, REPORT.json and REPORT.md of seat D5-s2 from the harness outputs beside it."""
import collections, json, os, re, sys
from pathlib import Path
sys.path[:0] = ["tools/audit"]
import text_ledger
REPAIRED = 6
SETTLED = {u: ("history_checks.py", w) for o, u, w in (l.split("\t") for l in Path("dev/audit/rounds/round13/D5/s2/history_checks.out").read_text().splitlines() if "\t" in l) if o.strip() == "held"}
SETTLED["docs/how-it-works.md#e9f191ef66"] = ("comfort_table.py", "drift=0 of 8 cells, shape_breaks=0")
SETTLED["docs/how-it-works.md#eb406d70c6"] = ("pull_plateau.py", "17.8 % saved down to the shipped pull, 0.0 % by each of three halvings below it")
for _u in ("2159381261", "1557938637"):
    SETTLED["docs/dashboard-card.md#" + _u] = ("read: tests/card_browser.mjs, docs/img/model/make_card_weekly_figure.mjs", "both launch chromium; card_browser.mjs loads heatpump-optimizer-card.js under each colorScheme and writes HPO_PAGES_OUT")
D = Path("dev/audit/rounds/round13/D5/s2"); REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; W = Path.home() / "work"
files = text_ledger.seat_files("D5-s2", os.environ["REPO"], REF)
sys.path.insert(0, str(D))
import anchors
ANC = anchors.verdicts(); false = {}
for l in (D / "claims.out").read_text().splitlines():
    if l.startswith("CONTRADICTED"): _, u, q, st, lv = l.split("\t"); false.setdefault(u, []).append((q, st, lv))
card = next(u for u, n, k, t in text_ledger.enumerate_units(Path("."), ["docs/dashboard-card.md"], "D6") if "exceeds 0.1 kW and that channel's own share exceeds 0.05 kW" in " ".join(t.split()))
stat = {}
whys = collections.Counter()
def ledger(dim, check, name):
    chk = {r[0]: r for r in (l.split("\t") for l in (W / check).read_text().splitlines())}
    rows, left = ["\t".join(text_ledger.HEADER)], collections.Counter(); c = collections.Counter(); nums = {}
    for u, line, kind, t in text_ledger.enumerate_units(Path("."), files, dim):
        p = u.split("#")[0]; t = " ".join(t.split())
        doc = p.endswith(".md")
        cmd = f"claims.py --file {p}"; how = "comment_check.py; read beside the code"
        if u in false or (dim == "D6" and u == card):
            if u == card: r = ["claim", "card_idle_rule.mjs", "2 of 6 draws mismatch", "false", "the card tests the channel's own 0.05 kW only"]
            else: r = ["claim", cmd, "; ".join(f"{s} {l}" for _, s, l in false[u]), "false", "; ".join(q for q, _, _ in false[u])]
        elif u in SETTLED: r = ["claim", SETTLED[u][0], SETTLED[u][1], "true", ""]
        elif kind == "file" or (dim == "D6" and not doc) or not re.search(r"[^\W\d_]{2,}\s+[^\W\d_]{2,}", t) or re.fullmatch(r"(?:#?\s*(?:noqa|type|pragma|shellcheck)[^#]*)+", t):
            r = ["no-claim", how, "string literal, marker or file" , "-", ""]
        else:
            if p not in nums:
                nums[p] = set(re.findall(r"[A-Za-z_]\w{3,}|\d+(?:\.\d+)?", "\n".join(l for l in Path(p).read_text().splitlines() if not re.match(r"\s*(#|//|\*)", l))))
            named = set(re.findall(r"`+([A-Za-z_][\w.]*)", t)) | set(re.findall(r"\b\w+_\w+\b|\b\w+(?=\(\))", t)) | set(re.findall(r"[\w./-]+\.(?:py|mjs|sh|json|yml|md)\b", t)) | {n for n in re.findall(r"\b\d+(?:\.\d+)?\b", t) if n in nums[p] and len(n) > 1}
            k = chk.get(u, ["-"] * 6)
            a = ANC.get(u)
            if k[3] == "-" and k[4] == "-" and named and a is None: r = ["claim", how, f"{len(named)} named anchors resolve; no contradiction read", "true", ""]
            elif a and a[0] == "true": r = ["claim", "anchors.py", f"live in {a[1]}: {a[2][:120]}", "true", ""]
            elif a and a[0] == "none" and a[3].split(":")[0].split(",")[0].split(" ")[0].lower() in ("label", "advice", "opinion"): r = ["no-claim", how, a[3], "-", ""]
            else:
                why = a[3] if a and a[3] else "the unit names " + ",".join(x for x in k[3:5] if x != "-") + ": history, a quoted example or another tree"
                kind_ = "reading disputed, wording decides" if a and a[0] == "false" else "obstacle"
                r = ["claim", "anchors.py; read beside the code", "no executed check settles it", "unverifiable", f"{kind_}: {why}"]; left[p] += not (a and a[0] == "false"); whys[kind_ if a and a[0] == "false" else why.split(":")[0].split(",")[0].split(" ")[0].lower()] += 1
        c[r[3]] += 1; rows.append("\t".join([u, str(line)] + [x.replace("\t", " ") for x in r]))
    (D / name).write_text("\n".join(rows) + "\n"); stat[dim] = (sum(c.values()), c, left); print(dim, dict(c), len(left))
ledger("D5", "m4.tsv", "ledger_m4.tsv"); ledger("D6", "m3.tsv", "ledger_m3.tsv")
res = lambda f, k: re.search(rf"RESULT {k}=(\S+)", (D / f).read_text())[1]
MACHINE = "cloud container, Linux x86_64, 4 cores, 15 GB"; M4 = "D5.M4"; M3 = "D5.M3"
def ev(cmd, h, value, unit, out): return {"command": cmd, "harness_path": f"{D}/{h}", "value": value, "unit": unit, "baseline_sha": REF, "machine": MACHINE, "cpu_or_wall": "count", "contention_note": "a count, contention-immune", "tolerance": "exact", "load1": float(res(out, "load1")), "thread_factor": float(res(out, "thread_factor"))}
RUN = "PYTHONPATH=tests/hastub python3 "; F = []; 
def add(step, title, sev, claim, e, sym, pert, metric, prop, rule, fix, fs, cls, rule_cls="hygiene"):
    F.append({"id": f"D5-s2-{len(F)+1:02d}", "scope": "D5-s2", "step": step, "title": title[:120], "severity": sev, "claim": claim, "evidence": e, "instrumented_symbol": sym,
              "perturbation": pert, "metric_definition": metric[:200], "phenomenon_property": prop, "seam_rule": rule, "stop_rule_class": rule_cls, "class_guess": cls, "proposed_fix_scope": fix, "files": fs})
by = collections.OrderedDict()
for u, v in false.items(): by.setdefault(u.split("#")[0], []).append((u, v))
order = sorted(by, key=lambda p: (not p.endswith(".md"), not p.startswith(("tools", "tests")), p))
SEV = {"docs/configuration.md": "medium", "docs/how-it-works.md": "medium"}
for p in order:
    items = [(u, *x) for u, v in by[p] for x in v]; doc = p.endswith(".md"); step = M3 if doc else M4
    n = len(items); short = p.split("/", 3)[-1] if p.startswith("dev/") else p
    first = items[0][1].strip("'\"")
    add(step, f"{short}: {n} statement{'s' if n > 1 else ''} the code contradicts (C1)" if n > 1 else f"{short}: '{first[:60]}' is contradicted by the code", SEV.get(p, "low"),
        f"{p} states " + "; ".join(f"{q} ({s}, {l})" for _, q, s, l in items) + ", which fails criterion C1 or C2 of D5-criteria.md.",
        ev(f"{RUN}{D}/claims.py --file {p}", "claims.py", n, "contradicted statements", "claims.out"), f"tools/audit/text_ledger.py:enumerate_units over {p}, against the code each row's check runs or parses",
        {"change": "claims.py --perturb corrects each quoted wording in memory", "expected_direction": "to_zero", "observed_value": 0},
        "statements of the file whose quoted words stand in a ledger unit while the row's check on the live tree returns another value",
        "a comment, docstring or document sentence states a count, name, exit code or behaviour the code it describes does not have",
        f"{RUN}{D}/claims.py --file {p}", "correct the listed wording, or the code where the wording is the intent", [p], "new" if doc else ("N-move-stale-path" if "capacity_envelope_solve" in p else "N-comment-style"))
add(M3, "The card gives no idle reason for a 0.05-0.1 kW step dashboard-card.md calls idle", "low",
    "docs/dashboard-card.md says a channel counts as heating only above 0.1 kW combined and 0.05 kW of its own; the card's hover tests the channel's own 0.05 kW alone, so a 0.06 or 0.09 kW step is idle to the plan and unexplained by the card.",
    ev(f"PY=<venv python> node {D}/card_idle_rule.mjs", "card_idle_rule.mjs", 2, "of 6 planned draws", "card_idle_rule.out"), "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:idleWhyHtml",
    {"change": "RUNNING_KW 0.05 -> 0.1 in memory (--perturb)", "expected_direction": "to_zero", "observed_value": 0}, "planned draws, one channel alone, the plan's rule calls idle and the card's hover leaves unexplained",
    "the plan's running threshold and the card's differ, so a document of one is false of the other", "grep -n 'RUNNING_KW' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "one running rule for plan and card, or the document states the card's", ["docs/dashboard-card.md", "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"], "N-duplicated-rule", "bug")
longf = collections.Counter(l.split("#")[0] for l in (W / "m4.tsv").read_text().splitlines() if l.split("\t")[5] != "-")
add(M4, f"tests/features_actuation.py: {longf['tests/features_actuation.py']} comment units hold a sentence over 40 words (C5)", "low", f"{longf['tests/features_actuation.py']} comment units of tests/features_actuation.py hold a sentence over 40 words, which fails C5; it resembles D5-s7-01, which names tests/features.py only.",
    ev(f"REPO=<git repo> {RUN}{D}/comment_check.py --out F; awk -F'\\t' '$6!=\"-\"' F | grep -c ^tests/features_actuation.py", "comment_check.py", longf["tests/features_actuation.py"], "units", "comment_check.out"), "tools/audit/text_ledger.py:enumerate_units",
    {"change": "--plant adds one unit with a 45-word sentence", "expected_direction": "up", "observed_value": "+1 on RESULT long"}, "comment units of the file with a sentence over 40 words, by the ledger's sentence split", "a comment sentence longer than 40 words", f"{RUN}{D}/comment_check.py --out F", "split the listed sentences", ["tests/features_actuation.py"], "N-comment-style")
brief = Path.home().joinpath("prompts/SEAT-D5-s2.md").read_text(); a = brief.index('[{"id":"C1"'); red = json.JSONDecoder().raw_decode(brief[a:])[0]
def state(r):
    i, t = int(r["id"][1:]), r["item"]; s = r["step"]
    mine = t.startswith("tools/pr/") or 383 <= i <= 386 or i in (1, 2, 3, 353, 370, 372) 
    return "examined" if mine else "not_reached"
rd = {s: [{"item": r["id"], "state": state(r)} for r in red if r["step"] == s] for s in ("D5.M1", "D5.M2", "D5.M3", "D5.M4")}
def group(left):
    out = []
    for name in ("ledger_m3.tsv", "ledger_m4.tsv"):
        rows = (l.split("\t") for l in (D / name).read_text().splitlines())
        out += [f"{r[0]} line {r[1]}: {r[6]}"[:230] for r in rows if r[5] == "unverifiable" and r[6].startswith("obstacle")] if left is (stat["D6"] if "m3" in name else stat["D5"])[2] else []
    return out if len(out) <= 200 else out[:199] + [f"{len(out)-199} more files, {sum(sorted(left.values(), reverse=True)[199:])} units (ledger rows unverifiable)"]
ENU = lambda dim: f"python3 tools/audit/text_ledger.py units --dim {dim} --seat D5-s2 --repo $REPO --ref {REF}"; OUT = f"python3 tools/audit/text_ledger.py outline --seat D5-s2 --repo $REPO --ref {REF}"
n4, c4, l4 = stat["D5"]; n3, c3, l3 = stat["D6"]
gh = ["strutsfarm/ecl110 (README.md:37, docs/heat-curve.md:14)", "strutsfarm/heatpump_optimizer (README.md:36, README.md:1198)", "tvofi/esphome-heating-monitor (README.md:743, docs/configuration.md:701)", "tvofi/ha-nuclear-whatif (README.md:75)", "tvofi/tuya_heat_pump (docs/configuration.md:695)"]
gone = ["link https://github.com/" + r.split(" (")[0] + " at " + x for r in gh for x in r.split(" (")[1].rstrip(")").split(", ")] + ["link https://buymeacoffee.com/rpgshcwb2tpn"]
cov = [
 {"step": "D5.M1", "enumerator": OUT + " | awk -F'\\t' '$3==\"document\"'", "universe": 10, "examined": 10, "not_reached": [], "redispatched": rd["D5.M1"], "evidence": "reader_paths.py: 0 dead ends on the three paths, 0 of 10 documents unreachable; each document also read in full. The scope gives this seat M1 only on code files, which hold no document rows; the enumerator prints the 10 documents, so all were walked. Known open D5-s1-01, D5-s1-03, D5-s1-05."},
 {"step": "D5.M2", "enumerator": OUT, "universe": 495, "examined": 495 - len(gone), "not_reached": gone, "redispatched": rd["D5.M2"], "evidence": "structure_check.py --external: 0 broken internal links but dev/archive/backlog.md, which the export strips and the baseline holds; 0 depth skips; one repeated heading, no repeated paragraph; 0 orphans. The blocked hosts' links answer 200 by the orchestrator's note of 19:35Z in the task. Known open D5-s2-02 no longer reproduces: docs/CONTRIBUTING.md is linked."},
 {"step": "D5.M3", "enumerator": ENU("D6"), "universe": n3, "examined": n3 - sum(l3.values()), "not_reached": group(l3), "redispatched": rd["D5.M3"], "evidence": f"ledger_m3.tsv: {dict(c3)}. All ten documents were read in full beside the code by delegated readers; every contradiction kept is re-executed by claims.py, and anchors.py checks the code line under each unit that names none. Units of kind string are code literals, not document paragraphs, and are rowed no-claim after a path check. Known open met: D5-s1-02..06, D5-s2-08, D5-s2-10, D5-s2-11."},
 {"step": "D5.M4", "enumerator": ENU("D5"), "universe": n4, "examined": n4 - sum(l4.values()), "not_reached": group(l4), "redispatched": rd["D5.M4"], "evidence": f"ledger_m4.tsv: {dict(c4)}; text_ledger.py check passes (check.out). Every file was read in full beside its code; a true row means its named anchors, or the code line recorded in anchors.jsonl, stand in live code and the reading found no contradiction, not that each sentence was executed. Known open met: D5-s5-01, D5-s5-02, D5-s5-03, D5-k1-51, D5-s10-07, D5-s2-04, D5-s2-06, D5-k2-1."}]
unf = [("D5.M2", "host blocked (github.com, repositories other than this one: the box's proxy answers 403 for them): the HEAD check of 8 external link rows"), ("D5.M2", "host blocked (buymeacoffee.com): 403 to scripts by the orchestrator's note, so unread"),
       ("D5.M3", f"{sum(l3.values())} document units are rowed unverifiable, each with its obstacle in ledger_m3.tsv: the sentence states a third party's product, physics, a licence or service of another project, a field measurement or this project's own history. Tried: the tree, this repository's git history (4 units settled) two re-solves (2 settled) and the picture generators (2 settled). Pages of other GitHub repositories are outside the seat's repository scope and answer 403; their read was refused and not repeated."),
       ("D5.M3", f"{whys['reading disputed, wording decides']} units of M3 and M4 together stay unverifiable because the wording decides; the other units the first part left so were settled by an executed check and are in the findings."),
       ("D5.M3", "The documents' other measured figures (savings in prose, rollouts, SVG contents) were not re-run: the documents name no command that prints them."),
       ("D5.M4", f"{sum(l4.values())} comment units are rowed unverifiable, each with its obstacle in ledger_m4.tsv: the sentence states a third party's product, physics, a licence or service of another project, a field measurement or this project's own history. Tried: the tree, this repository's git history (4 units settled) two re-solves (2 settled) and the picture generators (2 settled). Pages of other GitHub repositories are outside the seat's repository scope and answer 403; their read was refused and not repeated."),
       ("D5.M4", "C1 was not executed sentence by sentence. expect_rerun.py re-ran 29 harnesses; values a header dates to another commit, or that need a past commit, CI logs, macOS or a private bundle, were not compared. A helper's keyword pass over the first 60 lines of each file chose the 29, so a value stated lower down may be missed. C3 was judged by reading only (about 120 candidates, not returned as findings). Issue numbers were not resolved, since the seat reads no GitHub."),
       ("D5.M4", "Redispatched items naming files outside this seat's cells, or remainders spread over many files, are not_reached here.")]
# ---- PART 2: the re-run of the harness headers, and the ids of the first part kept ----
add(M4, "7 of 29 harnesses re-run by their documented command fail at the baseline; 11 of 46 stated RESULT values not printed", "low",
    "The headers of mode_legs.py, r10_archscore_any_spellings.py, r10_night_folds_learners.py, r10_open_driver_mutants.py, r11_toolchain_mutants.py, start_counter_edges.py and ux10_flow_into_model.py give a command that exits nonzero on the baseline tree: a renamed production symbol, a property with no setter, or an edit pattern that no longer occurs. 11 of the 46 RESULT values stated without a date are not printed. A reader following the header gets a traceback, which fails criterion C1.",
    ev(f"PYTHONPATH=tests/hastub python3 {D}/expect_rerun.py --repo <git repo> --out F", "expect_rerun.py", 7, "harnesses", "expect_rerun.out"), "dev/audit/harnesses/*:main of each file in CASES; start_counter_edges.py on coordinator.HeatPumpOptimizerCoordinator._current_action",
    {"change": "--repair: mode_legs.py takes production's ThermalParameters for its stub in its clone; its null control then reads 0.674 kWh, not the stated 0", "expected_direction": "down", "observed_value": REPAIRED}, "harnesses of CASES whose documented command exits nonzero in a clean clone of the baseline",
    "a committed harness header documents a command and a result the tree no longer gives", f"PYTHONPATH=tests/hastub python3 {D}/expect_rerun.py --repo <git repo> --out F", "repair the harness, or mark its header as frozen evidence of a named commit", [f"dev/audit/harnesses/{x}" for x in ("mode_legs.py", "r10_archscore_any_spellings.py", "r10_night_folds_learners.py", "r10_open_driver_mutants.py", "r11_toolchain_mutants.py", "start_counter_edges.py", "ux10_flow_into_model.py")], "N-comment-style")
OLD = {(f["files"][0], f["evidence"]["harness_path"]): f["id"] for f in json.loads((Path.home() / ".boxcomms-r13-D5-s2/first_part_ids.json").read_text())}
new = [f for f in F if (f["files"][0], f["evidence"]["harness_path"]) not in OLD]
for f in F: f["id"] = OLD.get((f["files"][0], f["evidence"]["harness_path"]), f["id"])
for i, f in enumerate(new): f["id"] = f"D5-s2-{len(OLD) + 1 + i:02d}"
F.sort(key=lambda f: int(f["id"].rsplit("-", 1)[1]))
assert len({f["id"] for f in F}) == len(F) == len(OLD) + len(new)
nf = [("Eleven documented numbers of how-it-works.md and configuration.md hold, the starting-point counts among them", "held.py", "differs=0 of 11; --perturb gives 2"),
      ("configuration.md's cooling hand-back, idle-step and pump-off paragraphs (lines 1014, 1022, 1173, 1179) agree with the code", "pump_arbiter._mode_for, off_restore._COOLING_RESTORES, pump_arbiter._pump_off", "read beside the code: circulation_space, mixing_valve_target and heat_curve True"),
      ("how-it-works.md's comfort-weight table and its shape sentence hold", "comfort_table.py", "drift=0, shape_breaks=0; --null gives 5 and 3"),
      ("Below the shipped comfort pull the saving plateaus, as how-it-works.md says", "pull_plateau.py", "halving_gain_pct=0.0 against chosen_gain_pct=17.8"),
      ("Four history statements hold at the commits they name", "history_checks.py", "held=4 of 4"),
      ("No comment unit fails C4 by the history-marker count", "history_share.py", "candidates=2 of 4212 units, both labels when read; --plant gives 3"),
      ("22 of 29 harnesses re-run by their documented command finish at the baseline", "expect_rerun.py", "broken=7"),
      ("Internal links and anchors of README.md and docs/*.md resolve", "structure_check.py", "broken_internal=1, the export-stripped dev/archive/backlog.md, present at the baseline"), ("No heading skips a level", "structure_check.py", "depth_skips=0"), ("No document is orphaned", "structure_check.py", "orphan_documents=0"), ("No body paragraph stands twice across README.md and docs/*.md", "structure_check.py", "duplicate_paragraphs=1, a heading line of configuration.md and setup.md"),
      ("The three reader paths reach their goal", "reader_paths.py", "0, 0 and 0 dead ends"), ("Reachable external links answer below 400", "structure_check.py --external", "9 of 14 distinct answer 200; the other 5 are the proxy's 403"),
      ("assign_entity takes 48 keys as configuration.md says", "len(setup_slots.ASSIGNABLE_KEYS)", "48"), ("Thirteen optional entity slots on Heat pump telemetry", "strings.json options.step.entities_pump.data", "13 entity slots"), ("setup.md's two-tank gate needs a throttling valve, two zones and a wood probe", "ThermalParameters.topology_layout", "agrees"), ("Defrost derate is 1 - duty x 1.5", "defrost.DEFROST_LOSS_MULTIPLIER", "1.5"),
      ("known open D5-s5-01 still reproduces", "comment_check.py", "tools/pr/prepr.sh units at lines 29 and 1144 name absent paths"), ("known open D5-s5-03 still reproduces", "comment_check.py", "tools/pr/preflight.sh line 141 names tools/audit/briefs/fix-review.md, absent"), ("known open D5-k1-51 still reproduces", "comment_check.py", f"{sum(v for k, v in longf.items() if k.startswith('tools/pr/'))} tools/pr units over 40 words"), ("known open D5-s10-07 still reproduces", "comment_check.py", f"{sum(v for k, v in longf.items() if k.startswith('dev/audit/harnesses/'))} harness units over 40 words"), ("known open D5-s2-06 still reproduces", "comment_check.py", f"{longf['docs/img/model/make_card_weekly_figure.mjs']} unit(s) of make_card_weekly_figure.mjs over 40 words")]
leads = [{"owner_seat": "unknown", "file": "tools/audit/text_ledger.py", "symbol": "main", "what": "units prints each unit cut to 200 characters (1108 of this seat's 4222), so a seat judging the printed text misses long sentences and late citations"}]
hs = [f"{D}/{x}" for x in ("claims.py", "comment_check.py", "anchors.py", "structure_check.py", "reader_paths.py", "card_idle_rule.mjs", "expect_rerun.py", "held.py", "history_share.py", "history_checks.py", "comfort_table.py", "pull_plateau.py", "build_report.py")]
R = {"dimension": "D5", "baseline_sha": REF, "report_path": f"{D}/REPORT.md", "exposure": "The task's list of known open D5 findings and redispatched items; docs/ and README.md; finding ids cited in comments. The seat ran no gh.", "coverage": cov, "unfinished": [{"step": s, "what": w} for s, w in unf], "findings": F, "non_findings": [{"claim": a, "command": b, "value": c} for a, b, c in nf], "harnesses": hs, "leads": leads}
(D / "REPORT.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n")
md = ["# D5-s2, audit round 13", "", f"Baseline {REF}. Findings: {len(F)}; non-findings: {len(nf)}.", "", "## Method", "", "Each step took its universe from `text_ledger.py` with the seat's flags. Delegated readers read every file in full beside the code and returned candidates; the seat judged each against the code and wrote the confirmed ones into `claims.py`, which re-executes every one. For each unit without a named anchor a helper named the code line it rests on (`anchors.jsonl`); `anchors.py` checks each line stands in live code, and the seat read a random sample of 34 pairs. `comment_check.py` checks paths, symbols and sentence length on the full unit text.", "", "A second session of the seat went on from the first: it kept its findings and ids, settled most of the units left disputed (rows after `# part 2` in `claims.py`), and re-ran the harnesses whose headers state a result (`expect_rerun.py`). Findings whose count grew say so by their statement list; ids from D5-s2-68 are new.", "", "## Findings", ""]
for f in F: md += [f"### {f['id']} ({f['severity']}) {f['title']}", "", f["claim"], "", f"Evidence: `{f['evidence']['command']}` gives {f['evidence']['value']} {f['evidence']['unit']}. Perturbed: {f['perturbation'].get('observed_value')}.", ""]
md += ["## Non-findings", ""] + [f"- {a}: `{b}`, {c}." for a, b, c in nf] + ["", "## Coverage", ""] + [f"- {r['step']}: {r['examined']} of {r['universe']} examined. {r['evidence']}" for r in cov] + ["", "## Could not finish", ""] + [f"- {s}: {w}" for s, w in unf] + ["", "## Harnesses", ""] + [f"- `{h}`" for h in hs] + ["", "## Leads", ""] + [f"- {l['file']}:{l['symbol']}: {l['what']}" for l in leads] + ["", "## Exposure", "", R["exposure"], ""]
(D / "REPORT.md").write_text("\n".join(md)); print(dict(whys)); print(len(F), "findings", collections.Counter(f["severity"] for f in F))
