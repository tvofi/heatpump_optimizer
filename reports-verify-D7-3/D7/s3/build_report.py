#!/usr/bin/env python3
"""Builds REPORT.json and REPORT.md of seat D7-s3 from the harnesses' committed outputs (out/*.txt, m5_*.json*).

COMMAND  python3 dev/audit/rounds/round13/D7/s3/build_report.py     (measures nothing)
"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = "dev/audit/rounds/round13/D7/s3/"; SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
PYC = "PYTHONPATH=tests/hastub python3 " + R
OUT = {}
for f in os.listdir(H + "/out"):
    for l in open(H + "/out/" + f):
        m = re.match(r"RESULT (\w+)=(.*)", l)
        if m: OUT[(f[:-4], m[1])] = m[2].strip()
v = lambda f, k: OUT[(f, k)]
num = lambda s: float(re.match(r"-?[\d.]+", s)[0])
EXPORT = "Measured on the round's export, whose %s differs from the pinned commit."


def finding(n, step, title, sev, claim, mech, harness, args, key, unit, sym, change, direction, observed, metric, prop, seam, cls, guess, files, fix, null=None, tol="exact", kind="count", steps=None):
    f = {"id": "D7-s3-%02d" % n, "scope": "D7-s3", "step": "D7." + step, "title": title, "severity": sev, "claim": claim, "mechanism": mech,
         "evidence": {"command": ("node " + R if harness.endswith("mjs") else PYC) + harness + args, "harness_path": R + harness, "value": v(*key), "unit": unit, "baseline_sha": SHA,
                      "machine": "linux x86_64, 4 cores, CPython 3.14.7", "cpu_or_wall": kind, "contention_note": "shared box, other seat runs going; a count, not a timing", "tolerance": tol,
                      "load1": num(v(key[0], "load1")), "thread_factor": num(v(key[0], "thread_factor"))},
         "instrumented_symbol": sym, "perturbation": {"change": change, "expected_direction": direction, "observed_value": observed}, "metric_definition": metric[:200],
         "phenomenon_property": prop, "seam_rule": seam, "stop_rule_class": cls, "class_guess": guess, "files": files, "proposed_fix_scope": fix}
    if null: f["null_control"] = null
    f["reproduction_steps"] = ["from the tree root run the evidence command", "run it again with --perturb"]
    return f


P = "custom_components/heatpump_optimizer/"; ENUM = "python3 " + R + "m8_enumerate.py"
exec(open(H + "/report_data.py", encoding="utf-8").read())
rep = {"dimension": "D7", "baseline_sha": SHA, "report_path": R + "REPORT.md", "exposure": EXPOSURE, "coverage": COVERAGE, "unfinished": UNFINISHED,
       "findings": FINDINGS, "non_findings": NON, "harnesses": sorted(R + f for f in os.listdir(H) if re.match(r"(m\d|build)", f) and f.endswith((".py", ".mjs"))), "leads": LEADS}
json.dump(rep, open(H + "/REPORT.json", "w"), indent=1, ensure_ascii=False)
o = ["# D7-s3, audit round 13: modules, dead code, duplicated rules, special cases", "", "Baseline " + SHA + ". " + METHOD, "", "## Exposure", "", EXPOSURE, "", "## Coverage", "",
     "| step | universe | examined | not reached | redispatched |", "|---|---|---|---|---|"]
o += ["| %s | %d | %d | %d | %s |" % (c["step"], c["universe"], c["examined"], len(c["not_reached"]), ", ".join(x["item"] + " " + x["state"] for x in c["redispatched"])) for c in COVERAGE]
o += [""] + ["- **%s**: `%s`. %s" % (c["step"], c["enumerator"], c["evidence"]) for c in COVERAGE] + ["", "## Findings", ""]
for f in FINDINGS:
    o += ["### %s (%s, %s, %s) %s" % (f["id"], f["step"], f["severity"], f["stop_rule_class"], f["title"]), "", f["claim"], "", f["mechanism"], "",
          "- number: %s (%s), `%s`" % (f["evidence"]["value"], f["evidence"]["unit"], f["evidence"]["command"]), "- hooks: `%s`" % f["instrumented_symbol"],
          "- perturbation: %s; observed %s" % (f["perturbation"]["change"], f["perturbation"]["observed_value"]), "- property: %s" % f["phenomenon_property"], "- seams: `%s`" % f["seam_rule"], "- fix: %s" % f["proposed_fix_scope"], ""]
o += ["## Non-findings", ""] + ["- %s: %s (`%s`)" % (n["claim"], n["value"], n["command"]) for n in NON] + ["", "## Tables", "", TABLES, "", "## Harnesses", ""] + ["- `%s`" % h for h in rep["harnesses"]]
o += ["", "## Unfinished", ""] + (["- %s: %s" % (u["step"], u["what"]) for u in UNFINISHED] or ["None."]) + ["", "## Leads", ""] + (["- %s `%s` `%s`: %s" % (l["owner_seat"], l["file"], l["symbol"], l["what"]) for l in LEADS] or ["None."])
open(H + "/REPORT.md", "w").write("\n".join(o) + "\n"); print("findings %d non_findings %d" % (len(FINDINGS), len(NON)))
