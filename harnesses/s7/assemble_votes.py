#!/usr/bin/env python3
"""Build rows.tsv and votes.json from the four tsvs beside this file."""
import json, re, os
from collections import defaultdict
from pathlib import Path
H = Path(__file__).parent
def load(n): return [l.rstrip("\n").split("\t") for l in (H/n).read_text().splitlines()]
rows = []
nb, nm = load("nonplan_base.tsv"), load("nonplan_main.tsv")
for b, m in zip(nb, nm):
    fid, f, quote, v, ev = b
    rows.append((f"D6-s7-{fid}", f, v, quote, ev, "yes" if m[3] == "HOLDS" else "no"))
pb, pm = load("plan_base.tsv"), load("plan_main.tsv")
for b, m in zip(pb, pm):
    fid, where, v, ev = b
    rows.append(("D6-s7-24", "dev/programme/plan-2026-09-open-issues.md " + where, v, where.split(" ", 3)[-1], ev, "yes" if m[2] == "HOLDS" else "no"))
(H/"rows.tsv").write_text("".join("\t".join([i, (w if i == "D6-s7-24" else f"{w} :: {q}"), v, e.replace("\t"," "), a]) + "\n" for i, w, v, q, e, a in rows))
by = defaultdict(list)
for r in rows: by[r[0]].append(r)
NOTE = {
 "D6-s7-02": "Titled claim fails: d1-parsers prints inputs.parse_bool, which InputReader.read_bool feeds pump_signals.py flags through, plus Tibber/Open-Meteo/PV-forecast parsers. Only the ledger's other row (census is of loop-side builders, not the solve thread) holds.",
 "D6-s7-03": "Sits under 'What has fooled people before' with its issue number; enumerateMerges without API still reads the subject suffix (executed). True in that mode, and the advice to compare against the API stands.",
 "D6-s7-07": "An instruction to re-run two monitors against the latch; it asserts no wiring between Cusum and the latch.",
 "D6-s7-09": "The adoption gate is a 95 % profile-likelihood half-width bar, i.e. a confidence-interval gate; 'the confidence gate' is a fair name. The harness only tests for the identifier 'confidence'.",
 "D6-s7-14": "write-once row fails: tests/entities.py itself pins 'the five write-once hubs'. 'Three presets' exist as tests/stress.py BUILDINGS; that row holds only on 'first-order (production)', which the finder's probe does not test.",
 "D6-s7-16": "All four hold; the M1 row is the weakest (M1 could be read as step D9.M1) and the zero-range row is a stale name more than a wrong instruction.",
 "D6-s7-21": "coordinator_attrs row fails: the sentence limits itself to rows measured on the named class; mutants adding a CoordinatorContext method moved neither seam_cut_total nor max_class_loc (executed on a temp copy).",
 "D6-s7-22": "All hold; 'others refused with numbers' (DEFER/LOG omitted) is the weakest.",
 "D6-s7-24": "The 12 probe sentences all hold. The ledger's 213 rows do not: 86 hold (false when written, or a standing rule/pointer false now), 127 are dated record entries (PR rows, dated dispositions, CLOSED entries, progress notes). For those 127 the basis is classification plus blame date; truth-at-writing was executed only for backticked paths (25 rows) and a few figures.",
}
VOTE = {"D6-s7-02":"weaken","D6-s7-03":"refute","D6-s7-07":"refute","D6-s7-09":"refute","D6-s7-14":"weaken","D6-s7-21":"weaken","D6-s7-24":"weaken"}
pert = {l.split()[0]: l.strip() for l in (H/"perturb.log").read_text().splitlines()}
votes = []
for fid in sorted(by):
    rs = by[fid]; hold = sum(r[2] == "HOLDS" for r in rs); am = sum(r[5] == "yes" for r in rs)
    v = VOTE.get(fid, "verify")
    fin = re.search(r" base (\d+) ", pert[fid]).group(1)
    votes.append(dict(
      id=fid, seat="s7", vote=v, severity="low", finder_number=int(fin), my_number=hold,
      metric_definition="ledger false/stale sentences for the file that are present verbatim and whose falsity my own check executes (dated records that were true when dated count as not holding)",
      method="v_nonplan.py (54 rows, one executed check each), v_plan.py (213 plan rows), v_structure.py (mutants on a temp copy); HPO_GIT=<checkout>",
      rerun=dict(command=f"PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s7/false_claims.py --file <doc>", result=f"{fin} (base); 62 total, control_false 0, load1 3.44, thread_factor 1.000", perturbation_result=pert[fid]),
      attacks=[dict(attack="contention", outcome="counts, immune"),
               dict(attack="null control", outcome="control_false=0; plant_each 36 closed / 36 open with --drop"),
               dict(attack="reachable in real Home Assistant", outcome="not a runtime path: text read by audit/fix seats and contributors"),
               dict(attack="dated or historical statement / fair reading", outcome=NOTE.get(fid, "present-tense instruction or rule; attack fails")),
               dict(attack="severity", outcome="low: documentation hygiene, no user money or comfort consequence")],
      sentences_total=len(rs), sentences_hold=hold,
      sentences_not_hold=[dict(where=r[1], quote=r[3], why=r[4]) for r in rs if r[2] != "HOLDS"],
      sentences_not_checked=[],
      still_at_main=("no" if hold == 0 else "yes" if am == hold else "partly"),
      still_at_main_detail=f"{am} of {hold} holding sentences still hold at d61fb33c (fixer.md and orchestrator.md changed there; the quoted words did not)",
      kind="text", behaviour_rows=[], owner_module=""))
(H/"votes.json").write_text(json.dumps(votes, indent=1))
for x in votes: print(x["id"], x["vote"], x["finder_number"], f'{x["my_number"]}/{x["sentences_total"]}', x["still_at_main"])
